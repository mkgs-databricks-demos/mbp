"""Build ledger: one derived view of a build across all of its runs (backlog items 12, 26, 31 and P5).

The ledger is recomputed from scratch from the files under ``<build_root>/<status_dir>/<run_id>/`` of
every run, plus run data from the Jobs API. It never patches an earlier ledger, so a cancelled run or a
manifest change cannot leave it wrong: the next computation picks everything up again.

This module has two parts:

* ``read_status_root`` and ``read_monitor_journal``: read build artifacts from the file system.
* ``compute_ledger`` and helpers: pure functions (data in, dict out), unit-tested in
  ``tests/test_build_ledger.py``.

``write_ledger`` writes ``build_ledger.json``; ``build_verdict`` and each ``w<wave>_gate`` (notebook
``wave_gate_check``) call it
(phase 3 of ``docs/plans/2026-12-19_build-ledger-handoff-plan.md``).

Rules (plan section D3):

* The build is the manifest's runnable (not archived) waves. A run belongs to the build when its status
  folder holds a gate result or sync result for one of those waves. The earliest is ``first``; later
  runs are ``fresh``.
* Latest wins per wave: the newest gate result (``checked_at`` when present, else file mtime) decides.
* A wave whose latest gate result lists other sessions than the manifest wave is ``stale``, never pass.
* ``BUILD_COMPLETE`` when every runnable wave's latest status is ``pass``, else ``BUILD_INCOMPLETE``.
* Budget: fresh runs (runs after the first) plus repairs (``REPAIR`` entries of each run's
  ``repair_history``), whoever started them.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone

from protection import blackout_repairs
from waves_manifest import runnable_waves

SCHEMA_VERSION = 1
LEDGER_FILE = "build_ledger.json"
FRAMEWORK_COMPONENTS = ("planner", "runner", "integrator", "monitor", "gate", "setup", "docs")

_WAVE_FILE = re.compile(r"^wave_(.+?)_(gate_result|gate|sync|blackouts|preconditions)\.json$")
_PROBLEMS_PER_WAVE = 5


# --------------------------------------------------------------------------- paths and small helpers

def ledger_path(build_root: str, status_dir: str) -> str:
    """``<build_root>/<status_dir>/build_ledger.json`` (next to the per-run folders)."""
    return os.path.join(build_root, status_dir, LEDGER_FILE)


def iso_utc(value) -> str | None:
    """Epoch seconds, epoch milliseconds or an ISO string -> ``YYYY-MM-DDTHH:MM:SSZ`` (None stays None).

    0 also becomes None: the Jobs API reports ``end_time: 0`` while a run is still going.
    """
    if value is None or value == "":
        return None
    if isinstance(value, str):
        return value
    ts = float(value)
    if ts <= 0:
        return None
    if ts > 1e11:  # milliseconds
        ts /= 1000.0
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _order_key(entry: dict) -> str:
    """Sort key for gate results: ``checked_at`` when the gate wrote it, else the file mtime."""
    data = entry.get("data") or {}
    return data.get("checked_at") or iso_utc(entry.get("mtime")) or ""


def build_label(manifest: dict):
    """The runnable waves' shared ``build`` label, or None when they have none or differ."""
    labels = {str(w["build"]) for w in runnable_waves(manifest) if "build" in w}
    return labels.pop() if len(labels) == 1 else None


def wave_sessions(manifest: dict) -> dict:
    """``{wave_id: sorted session ids}`` for the runnable waves, in manifest order."""
    return {str(w["wave_id"]): sorted(str(s["session_id"]) for s in w.get("sessions", []))
            for w in runnable_waves(manifest)}


def gate_session_ids(gate_result: dict) -> list[str]:
    """Session ids a gate result covers. ``sessions`` is a dict keyed by id (current) or a list."""
    sessions = gate_result.get("sessions") or {}
    if isinstance(sessions, dict):
        return sorted(str(k) for k in sessions)
    ids = []
    for s in sessions:
        ids.append(str(s.get("session_id")) if isinstance(s, dict) else str(s))
    return sorted(ids)


def normalise_request(req, where: str):
    """Return ``(request_dict, problem_or_None)``.

    Requests are objects (``from``, ``to``, ``path``, ``change``, ``why``, ``priority``; ``component`` when
    ``to`` is ``framework``). A plain string is kept as an owner request and reported as a problem.
    A framework request without a known ``component`` keeps ``component: null`` and is reported.
    """
    if isinstance(req, str):
        return ({"to": "owner", "change": req}, f"{where}: request is a plain string, not an object")
    if not isinstance(req, dict):
        return (None, f"{where}: request is a {type(req).__name__}, not an object")
    if str(req.get("to", "")).strip().lower() == "framework":
        out = dict(req, to="framework")
        comp = str(req.get("component") or "").strip().lower()
        if comp not in FRAMEWORK_COMPONENTS:
            out["component"] = None
            return (out, f"{where}: framework request without a known component "
                         f"(got {req.get('component')!r}; one of {', '.join(FRAMEWORK_COMPONENTS)})")
        out["component"] = comp
        return (out, None)
    return (dict(req), None)


def _path_of(item) -> str | None:
    if isinstance(item, str):
        return item
    if isinstance(item, dict):
        return item.get("path")
    return None


# --------------------------------------------------------------------------- reading (file system)

def _load(path: str):
    try:
        with open(path) as f:
            return json.load(f), None
    except (OSError, ValueError) as e:
        return None, f"{path}: unreadable ({type(e).__name__})"


def read_monitor_journal(build_root: str, manifest: dict) -> tuple[list[dict], list[str]]:
    """Read the checkout's optional append-only journal as data, never as approvals."""
    name = "monitor.journal.json"
    plans = manifest.get("plans_dir") or "docs/plans"
    if not isinstance(plans, str) or os.path.isabs(plans) or ".." in plans.split("/"):
        return [], [f"{name}: plans_dir must be relative to build_root"]
    root = os.path.realpath(build_root)
    path = os.path.realpath(os.path.join(root, plans, name))
    if os.path.commonpath([root, path]) != root:
        return [], [f"{name}: path outside build_root"]
    try:
        with open(path, encoding="utf-8") as f:
            payload = json.load(f)
    except FileNotFoundError:
        return [], []
    except (OSError, ValueError) as e:
        return [], [f"{name}: unreadable ({type(e).__name__})"]
    if not isinstance(payload, list):
        return [], [f"{name}: expected a JSON array"]
    fields = ("at", "monitor_session", "run_id", "kind", "text")
    entries, problems = [], []
    for index, entry in enumerate(payload, start=1):
        if (not isinstance(entry, dict)
                or not all(isinstance(entry.get(key), str) and entry[key].strip() for key in fields)
                or entry["kind"] not in ("lesson", "action")):
            problems.append(f"{name}: invalid entry {index}")
            continue
        entries.append({key: entry[key] for key in fields})
    return entries, problems


def read_status_root(status_root: str, manifest: dict) -> dict:
    """Read every run folder under ``status_root``. Never writes.

    Returns ``{run_id: {"gate_results": {wave: entry}, "gates": {wave: entry}, "syncs": {wave: entry},
    "sessions": {session_id: entry}, "problems": [...]}}`` where ``entry = {"data": dict, "mtime": float}``.
    Only files for the manifest's runnable waves and their sessions are read.
    """
    waves = wave_sessions(manifest)
    session_ids = {s for ids in waves.values() for s in ids}
    out: dict = {}
    if not os.path.isdir(status_root):
        return out
    for run_id in sorted(os.listdir(status_root)):
        run_dir = os.path.join(status_root, run_id)
        if not os.path.isdir(run_dir):
            continue
        rec = {"gate_results": {}, "gates": {}, "syncs": {}, "sessions": {}, "blackouts": {}, "preconditions": {},
               "problems": []}
        for name in sorted(os.listdir(run_dir)):
            path = os.path.join(run_dir, name)
            m = _WAVE_FILE.match(name)
            if m and m.group(1) in waves:
                bucket = {"gate_result": "gate_results", "gate": "gates", "sync": "syncs",
                          "blackouts": "blackouts", "preconditions": "preconditions"}[m.group(2)]
            elif name.endswith(".json") and name[:-5] in session_ids:
                bucket = "sessions"
            else:
                continue
            data, err = _load(path)
            if err:
                rec["problems"].append(err)
                continue
            key = m.group(1) if bucket != "sessions" else name[:-5]
            rec[bucket][key] = {"data": data, "mtime": os.path.getmtime(path)}
        if any(rec[b] for b in ("gate_results", "gates", "syncs", "sessions", "preconditions")) or rec["problems"]:
            out[run_id] = rec
    return out


def runs_from_api(run_payloads) -> dict:
    """Jobs API ``runs/get`` payloads (dicts, with ``include_history``) -> ``{run_id: run info}``."""
    runs = {}
    for r in run_payloads:
        state = r.get("state") or {}
        repairs = []
        for h in r.get("repair_history") or []:
            if h.get("type") != "REPAIR":
                continue
            repairs.append({"repair_id": str(h.get("id")), "start_time": h.get("start_time"),
                            "end_time": h.get("end_time"),
                            "result": (h.get("state") or {}).get("result_state")})
        runs[str(r["run_id"])] = {"start_time": r.get("start_time"), "end_time": r.get("end_time"),
                                  "result": state.get("result_state"),
                                  "life_cycle_state": state.get("life_cycle_state"), "repairs": repairs}
    return runs


# --------------------------------------------------------------------------- computing (pure)

def compute_ledger(manifest: dict, run_files: dict, runs: dict | None = None, *,
                   generated_by_run=None, generated_by_task=None, repair_id=None,
                   monitor_journal=None, manifest_sha256=None, now=None) -> dict:
    """Compute the build ledger (plan sections D2 and D3). Pure: no I/O.

    ``run_files`` comes from ``read_status_root``; ``runs`` from ``runs_from_api`` (may be empty when the
    Jobs API cannot be read: runs are then ordered by their earliest file and have no repairs).
    """
    runs = runs or {}
    waves = wave_sessions(manifest)
    wave_ids = list(waves)
    session_wave = {s: w for w, ids in waves.items() for s in ids}
    problems: list[str] = []

    # Which runs belong to the build, in start order.
    def earliest_file(rid):
        rec = run_files[rid]
        times = [e["mtime"] for b in ("gate_results", "syncs", "gates", "sessions", "preconditions")
                 for e in rec.get(b, {}).values()]
        return min(times) if times else 0.0

    members = [rid for rid, rec in run_files.items()
               if rec["gate_results"] or rec["syncs"] or rec.get("preconditions")]
    members.sort(key=lambda rid: ((runs.get(rid) or {}).get("start_time") or earliest_file(rid) * 1000, rid))
    for rid in run_files:
        problems.extend(run_files[rid]["problems"])

    # Per wave: every gate result across the build's runs, latest wins.
    ledger_waves, not_passed = [], []
    latest_by_wave: dict = {}
    for w in wave_ids:
        tries = sorted(((rid, run_files[rid]["gate_results"][w]) for rid in members
                        if w in run_files[rid]["gate_results"]), key=lambda t: _order_key(t[1]))
        # Item 11 / W2: a failed precondition newer than the wave's latest gate result means the wave
        # was stopped before its sessions, not "never run".
        pre = sorted(((rid, run_files[rid].get("preconditions", {})[w]) for rid in members
                      if w in run_files[rid].get("preconditions", {})), key=lambda t: _order_key(t[1]))
        if pre and not (pre[-1][1]["data"] or {}).get("passed") and (
                not tries or _order_key(pre[-1][1]) >= _order_key(tries[-1][1])):
            prid, pentry = pre[-1]
            pdata = pentry["data"] or {}
            pprobs = [f"precondition {r.get('name')}: {r.get('hint')} ({r.get('detail')})"
                      for r in pdata.get("results") or [] if r.get("result") != "pass"][:_PROBLEMS_PER_WAVE]
            ledger_waves.append({"wave": w, "status": "precondition_failed", "run_id": prid,
                                 "checked_at": _order_key(pentry) or None, "commit_sha": None,
                                 "problems": pprobs, "tried_in_runs": [t[0] for t in tries],
                                 "history": [str((t[1]["data"] or {}).get("status")) for t in tries]})
            latest_by_wave[w] = (prid, "precondition_failed")
            not_passed.append((w, "precondition_failed", prid))
            continue
        if not tries:
            ledger_waves.append({"wave": w, "status": "not_run", "run_id": None, "checked_at": None,
                                 "commit_sha": None, "problems": [], "tried_in_runs": [], "history": []})
            not_passed.append((w, "not_run", None))
            continue
        rid, entry = tries[-1]
        g = entry["data"] or {}
        status = str(g.get("status") or "unknown")
        gate_ids = gate_session_ids(g)
        wave_problems = list(g.get("problems") or [])[:_PROBLEMS_PER_WAVE]
        if gate_ids and gate_ids != waves[w]:
            wave_problems.insert(0, f"stale: latest gate result covers sessions {gate_ids}, "
                                    f"the manifest wave has {waves[w]}")
            status = "stale"
        latest_by_wave[w] = (rid, status)
        ledger_waves.append({
            "wave": w, "status": status, "run_id": rid, "checked_at": _order_key(entry) or None,
            "commit_sha": g.get("commit_sha") or None, "problems": wave_problems,
            "tried_in_runs": [t[0] for t in tries],
            "history": [str((t[1]["data"] or {}).get("status")) for t in tries],
        })
        pr = g.get("protected_resources") if isinstance(g.get("protected_resources"), dict) else {}
        if pr.get("hits"):  # P6: a reported change to a protected resource (the gate failed the wave)
            ledger_waves[-1]["protected_hits"] = [
                {k: h.get(k) for k in ("session", "field", "name", "type", "name_pattern", "reason")}
                for h in pr["hits"] if isinstance(h, dict)]
        if status != "pass":
            not_passed.append((w, status, rid))

    # Runs and budget.
    runs_out = []
    for i, rid in enumerate(members):
        info = runs.get(rid) or {}
        runs_out.append({
            "run_id": rid, "kind": "first" if i == 0 else "fresh",
            "start_time": iso_utc(info.get("start_time")), "end_time": iso_utc(info.get("end_time")),
            "result": info.get("result"),
            "waves": [w for w in wave_ids if w in run_files[rid]["gate_results"]],
            "repairs": [{"repair_id": h.get("repair_id"), "start_time": iso_utc(h.get("start_time")),
                         "end_time": iso_utc(h.get("end_time")), "result": h.get("result")}
                        for h in info.get("repairs") or []],
        })
    budget = {"fresh_runs": max(len(members) - 1, 0), "repairs": sum(len(r["repairs"]) for r in runs_out)}
    # P6 (Q4): a repair that follows a blackout (wave_<w>_blackouts.json events) is not counted.
    excused = 0
    for rid in members:
        events = [e for entry in (run_files[rid].get("blackouts") or {}).values()
                  for e in (entry["data"] if isinstance(entry["data"], list) else [])]
        if events:
            excused += blackout_repairs(events, [h.get("start_time") for h in (runs.get(rid) or {}).get("repairs") or []])
    budget["total"] = budget["fresh_runs"] + budget["repairs"] - excused
    if excused:
        budget["blackout_repairs"] = excused

    # Sessions: latest status file per session (by mtime) across the build's runs.
    latest_session: dict = {}
    for rid in members:
        for sid, entry in run_files[rid]["sessions"].items():
            if sid not in latest_session or entry["mtime"] >= latest_session[sid][1]["mtime"]:
                latest_session[sid] = (rid, entry)
    wave_status = {lw["wave"]: lw["status"] for lw in ledger_waves}
    sessions_out, uncommitted, open_requests = [], [], []
    for sid in sorted(latest_session, key=lambda s: (wave_ids.index(session_wave[s]), s)):
        rid, entry = latest_session[sid]
        st = entry["data"] or {}
        w = session_wave[sid]
        progress = st.get("progress") if isinstance(st.get("progress"), dict) else {}
        sessions_out.append({
            "session_id": sid, "wave": w, "run_id": rid, "status": st.get("status"),
            "blocking": st.get("blocking") or "", "blocked_on": st.get("blocked_on"),
            "progress_next": progress.get("next") or "", "wait_id": progress.get("wait_id") or "",
        })
        if wave_status.get(w) == "pass":
            continue
        if st.get("status") != "pass":
            for p in st.get("files_changed") or []:
                uncommitted.append({"path": p, "session_id": sid, "kind": "session_code", "run_id": rid})
        for i, req in enumerate(st.get("requests") or []):
            norm, problem = normalise_request(req, f"run {rid} session {sid} request {i + 1}")
            if problem and problem not in problems:
                problems.append(problem)
            if norm and norm.get("to") != "framework":
                open_requests.append(dict(norm, session_id=sid, run_id=rid))

    # Integrator carryover and stray files of the latest try of each wave not passed.
    for w, status, rid in not_passed:
        if rid is None:
            continue
        gate = (run_files[rid]["gates"].get(w) or {}).get("data") or {}
        for kind, key in (("carryover", "carryover_files"), ("stray", "stray_files")):
            for item in gate.get(key) or []:
                p = _path_of(item)
                if p:
                    uncommitted.append({"path": p, "session_id": (item.get("session_id") if isinstance(item, dict) else None),
                                        "kind": kind, "run_id": rid})

    # Framework requests: every run, every session and gate file, deduplicated by (component, change).
    # count = number of runs that raised it (a gate file repeats its sessions' requests in the same run).
    # Malformed requests (plain strings, framework without a component) are reported for every run,
    # also in waves that passed, so the skills can be corrected.
    framework: dict = {}
    seen_in_runs: dict = {}
    for rid in members:
        sources = [(f"run {rid} session {sid}", e["data"]) for sid, e in sorted(run_files[rid]["sessions"].items())]
        sources += [(f"run {rid} wave {w} gate", e["data"]) for w, e in sorted(run_files[rid]["gates"].items())]
        for where, data in sources:
            for i, req in enumerate((data or {}).get("requests") or []):
                norm, problem = normalise_request(req, f"{where} request {i + 1}")
                if problem and problem not in problems:
                    problems.append(problem)
                if not norm or norm.get("to") != "framework":
                    continue
                key = (norm.get("component"), str(norm.get("change") or "").strip())
                if key not in framework:
                    framework[key] = dict(norm, first_run=rid, count=0)
                    seen_in_runs[key] = set()
                if rid not in seen_in_runs[key]:
                    seen_in_runs[key].add(rid)
                    framework[key]["count"] += 1

    # Branch: newest sync result and newest wave commit.
    syncs = [(e["mtime"], (e["data"] or {}).get("after")) for rid in members for e in run_files[rid]["syncs"].values()]
    syncs = [s for s in syncs if s[1]]
    commits = [(lw["checked_at"] or "", lw["commit_sha"]) for lw in ledger_waves if lw["commit_sha"]]
    branch = {"name": manifest.get("branch"),
              "last_synced_commit": max(syncs)[1] if syncs else None,
              "last_wave_commit": max(commits)[1] if commits else None}

    ledger = {
        "schema_version": SCHEMA_VERSION,
        "build": build_label(manifest),
        "generated_at": iso_utc(now if now is not None else datetime.now(timezone.utc).timestamp()),
        "generated_by_run": str(generated_by_run) if generated_by_run else None,
        "generated_by_task": generated_by_task,
        "repair_id": str(repair_id) if repair_id else None,
        "manifest": {"sha256": manifest_sha256, "runnable_waves": wave_ids},
        "branch": branch,
        "verdict": "BUILD_COMPLETE" if not not_passed else "BUILD_INCOMPLETE",
        "not_passed": [{"wave": w, "status": s, "last_run": r} for w, s, r in not_passed],
        "waves": ledger_waves,
        "runs": runs_out,
        "budget": budget,
        "sessions": sessions_out,
        "uncommitted": uncommitted,
        "requests": {"open": open_requests, "framework": list(framework.values())},
        "monitor_journal": list(monitor_journal or []),
        "problems": problems,
    }
    return ledger


def ledger_verdict_line(ledger: dict) -> str:
    """The build-level line ``build_verdict`` prints after the run verdict."""
    runs = len(ledger.get("runs") or [])
    waves = len(ledger.get("waves") or [])
    if ledger.get("verdict") == "BUILD_COMPLETE":
        return f"BUILD_COMPLETE: {waves} wave(s) passed across {runs} run(s)"
    parts = []
    for np in ledger.get("not_passed") or []:
        if np["status"] == "not_run":
            parts.append(f"{np['wave']}: never run")
        else:
            parts.append(f"{np['wave']}: {np['status']}, last tried in run {np['last_run']}")
    ids = ", ".join(np["wave"] for np in ledger.get("not_passed") or [])
    return f"BUILD_INCOMPLETE: waves {ids} not passed ({'; '.join(parts)})"


def framework_requests_line(ledger: dict) -> str:
    return f"FRAMEWORK_REQUESTS: {len((ledger.get('requests') or {}).get('framework') or [])}"


def write_ledger(path: str, ledger: dict) -> None:
    """Write the ledger atomically (temp file, then rename)."""
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(ledger, f, indent=2, sort_keys=False, default=str)
    os.replace(tmp, path)


def api_runs(api, run_id, run_ids) -> tuple[dict, list[str], str | None]:
    """Run data for the ledger from the Jobs API: ``(runs, problems, repair_id)``.

    Reads the current run (``runs/get`` with ``include_history``) for its ``job_id``, lists that job's
    runs (``jobs_api.list_runs``, paged), and reads each listed run in ``run_ids`` with its repair
    history. Status folders of runs that are not the job's are reported as a problem (they still count
    when they hold wave results). ``repair_id`` is the current run's latest repair, if any.
    """
    from jobs_api import get_run, list_runs

    run_id = str(run_id)
    current = get_run(api, run_id, include_history=True)
    listed = {str(r.get("run_id")) for r in list_runs(api, current.get("job_id"))}
    listed.add(run_id)
    payloads = [current] + [get_run(api, rid, include_history=True)
                            for rid in sorted(run_ids) if rid != run_id and rid in listed]
    runs = runs_from_api(payloads)
    problems = []
    foreign = sorted(rid for rid in run_ids if rid not in listed)
    if foreign:
        problems.append(f"status folders not from job {current.get('job_id')}: {', '.join(foreign)} "
                        f"(no run data; ordered by file time, repairs not counted)")
    repairs = (runs.get(run_id) or {}).get("repairs") or []
    return runs, problems, (repairs[-1]["repair_id"] if repairs else None)


def refresh_ledger(api, manifest: dict, build_root: str, *, run_id, task: str,
                   manifest_path: str | None = None, now=None) -> dict:
    """Recompute ``build_ledger.json`` from every run folder and the Jobs API, write it, return it.

    Called by ``build_verdict`` and each ``w<wave>_gate`` (notebook ``wave_gate_check``, phase 3). When the Jobs API cannot be
    read (``api`` None or an error), the ledger is still written from the files alone and says so in
    ``problems``. Callers treat any exception as a warning: the ledger never changes a gate or verdict.
    """
    import hashlib

    status_root = os.path.join(build_root, manifest["status_dir"])
    run_files = read_status_root(status_root, manifest)
    runs, extra, repair_id = {}, [], None
    if api is None:
        extra.append("Jobs API not used: runs ordered by file time, repairs not counted")
    else:
        try:
            runs, extra, repair_id = api_runs(api, run_id, list(run_files))
        except Exception as e:
            extra = [f"Jobs API not readable ({type(e).__name__}: {str(e)[:200]}): "
                     f"runs ordered by file time, repairs not counted"]
    sha = None
    if manifest_path:
        try:
            with open(manifest_path, "rb") as f:
                sha = hashlib.sha256(f.read()).hexdigest()
        except OSError as e:
            extra.append(f"manifest not hashed ({type(e).__name__})")
    journal, journal_problems = read_monitor_journal(build_root, manifest)
    ledger = compute_ledger(manifest, run_files, runs, generated_by_run=run_id, generated_by_task=task,
                            repair_id=repair_id, monitor_journal=journal, manifest_sha256=sha, now=now)
    ledger["problems"].extend(extra + journal_problems)
    os.makedirs(status_root, exist_ok=True)
    write_ledger(ledger_path(build_root, manifest["status_dir"]), ledger)
    return ledger
