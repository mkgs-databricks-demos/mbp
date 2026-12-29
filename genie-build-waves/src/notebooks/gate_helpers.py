"""Pure helpers for wave_gate_check and build_verdict, shared with the unit tests.

* Gate result files and the run-level verdict. A failed wave gate does not raise: raising would
  mark the next wave UPSTREAM_FAILED, and its `run_if: ALL_DONE` integrator and gate would then
  run anyway (Jobs treats Upstream failed as failed, and ALL_DONE runs regardless). The gate
  writes `wave_<wave>_gate_result.json` and sets `gate_passed`, so later waves are Excluded
  (zero compute). The final `build_verdict` task reads every gate's task state and result file
  and raises, so the run ends FAILED.
* Wave `required_checks` against the integrator's gate file.
* Genie space content matching for the runtime freshness check: a no-op deploy leaves the
  space's `update_time` before the run start, but the space still matches its bundle source.

Plain Python (no Spark / dbutils / SDK imports). PyYAML is imported only when a bundle's
resource YAML must be read.
"""

import copy
import glob
import json
import os

from protection import is_blackout

# --- Gate result files ------------------------------------------------------------


def gate_result_path(status_dir: str, wave) -> str:
    """The gate notebook's own result for one wave (the integrator writes wave_<wave>_gate.json)."""
    return os.path.join(status_dir, f"wave_{wave}_gate_result.json")


def utc_now_iso(now=None) -> str:
    """``YYYY-MM-DDTHH:MM:SSZ`` for ``now`` (epoch seconds; default: the current time).

    The gate writes it as ``checked_at`` in ``wave_<wave>_gate_result.json``. The build ledger orders a
    wave's gate results by it (latest wins), because a file's mtime changes when a status folder is
    copied or restored.
    """
    from datetime import datetime, timezone
    ts = datetime.now(timezone.utc).timestamp() if now is None else float(now)
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def gate_failure_message(wave, problems, limit: int = 20) -> str:
    """Printed by the gate when it fails; the fixed GATE_FAILED tag tells a rejected wave apart
    from a gate notebook that crashed."""
    problems = list(problems or [])
    lines = [f"GATE_FAILED: wave {wave}: {len(problems)} problem(s)"]
    lines += [f"  - {p}" for p in problems[:limit]]
    if len(problems) > limit:
        lines.append(f"  ... and {len(problems) - limit} more (see wave_{wave}_gate_result.json)")
    return "\n".join(lines)


# --- Run-level verdict ------------------------------------------------------------

VERDICT_TASK_KEY = "build_verdict"

# Gate task result states that mean "this wave did not run in this run", not "its gate failed":
# EXCLUDED (an earlier gate_check was false) and DISABLED (the task is disabled in the job, e.g.
# waves already done in an earlier run). Both are ignored by the verdict.
SKIPPED_GATE_STATES = {"EXCLUDED": "excluded", "DISABLED": "disabled"}


def latest_task_states(run_tasks) -> dict:
    """{task_key: result_state} from jobs/runs/get `tasks`, keeping the latest attempt of each task.

    A repaired run lists every attempt of a task (attempt_number 0, 1, ...).
    """
    best = {}
    for t in run_tasks or []:
        key = t.get("task_key")
        if not key:
            continue
        rank = (int(t.get("attempt_number") or 0), int(t.get("start_time") or 0))
        if key not in best or rank >= best[key][0]:
            best[key] = (rank, (t.get("state") or {}).get("result_state"))
    return {k: v[1] for k, v in best.items()}


def _sync_problem(wid: str, task_states, sync) -> str | None:
    """Why wave wid's branch sync (w<wid>_sync, git/hybrid workflows) fails the run, or None.

    A failed sync sets synced=false, so the wave's gate is Excluded and would be ignored; the
    sync result has to fail the run itself. Not in the run, Excluded or Disabled: no problem.
    """
    key = f"w{wid}_sync"
    if task_states is None:
        if sync is not None and not sync.get("ok"):
            return f"branch sync failed: {sync.get('error')}"
        return None
    state = task_states.get(key)
    if state is None or state in SKIPPED_GATE_STATES:
        return None
    if state != "SUCCESS":
        return f"branch sync task {key} ended {state} (the sync notebook did not finish)"
    if sync is not None and not sync.get("ok"):
        return f"branch sync failed: {sync.get('error')}"
    if sync is None and task_states.get(f"w{wid}_gate") in (None, "EXCLUDED"):
        return f"branch sync task {key} wrote no wave_{wid}_sync.json and the wave did not run"
    return None


def _precondition_problems(wid: str, task_states, pre) -> list:
    """Why wave wid's preconditions (w<wid>_preconditions, item 11 / W2) fail the run, or [].

    A failed precondition sets passed=false, so the wave's sessions, integrator and gate are
    Excluded; the result file has to fail the run itself. Not in the run, Excluded, Disabled or
    no preconditions: no problem.
    """
    from preconditions import precondition_problems
    key = f"w{wid}_preconditions"
    state = None if task_states is None else task_states.get(key)
    if task_states is not None and (state is None or state in SKIPPED_GATE_STATES):
        return []
    if state is not None and state != "SUCCESS":
        return [f"preconditions task {key} ended {state} (the notebook did not finish)"]
    if pre is not None and not pre.get("passed"):
        return precondition_problems(pre) or [f"preconditions failed: {pre.get('failed')}"]
    if pre is None and state == "SUCCESS" and task_states.get(f"w{wid}_gate") in (None, "EXCLUDED"):
        return [f"preconditions task {key} wrote no wave_{wid}_preconditions.json and the wave did not run"]
    return []


# Inline runner (no session jobs): a session that wrote one of these still ends its for_each
# iteration SUCCESS, and a repair keeps SUCCESS iterations, so a repair does not run the session
# again (backlog item 7). The verdict then advises a fresh run instead of a repair.
FRESH_RUN_STATUSES = ("blocked", "fail")
# Session jobs (item 7): status_check fails the iteration for these (session_status.iteration_verdict),
# so a repair re-runs the session. The verdict then advises a repair.
REPAIR_RERUN_STATUSES = ("blocked", "fail", "error")


def uses_session_jobs(run) -> bool:
    """True when this run's for_each sessions tasks start a session job (a Run Job inner task).

    run: runs/get of the build run, or None (API not readable): False, the conservative advice.
    """
    for t in (run or {}).get("tasks") or []:
        if ((t.get("for_each_task") or {}).get("task") or {}).get("run_job_task"):
            return True
    return False


def build_verdict(wave_ids, task_states, results, sync_results=None, session_statuses=None,
                  session_jobs=False, platform_waves=None, precondition_results=None) -> dict:
    """Run verdict from every runnable wave's gate.

    wave_ids: runnable wave ids in manifest order.
    task_states: {task_key: result_state} for this run (latest attempts), or None when the Jobs
        API could not be read; then only the result files decide.
    results: {wave_id: gate result dict (wave_<w>_gate_result.json) or None}.
    sync_results: {wave_id: branch sync result (wave_<w>_sync.json) or None}; a failed sync
        fails its wave even though the wave's gate was Excluded (see _sync_problem).
    session_statuses: {wave_id: {session_id: status value or None}} from this run's status files.
        A failed wave lists its blocked / fail sessions as rerun_sessions [[session_id, status]],
        which verdict_message turns into fresh-run advice (a repair would not re-run them).
    session_jobs: the run's sessions run as session jobs (uses_session_jobs). Then blocked / fail /
        error sessions are listed and rerun_by is "repair" (their iterations failed); otherwise
        blocked / fail sessions are listed and rerun_by is "fresh_run".

    precondition_results: {wave_id: wave_<w>_preconditions.json or None} (item 11 / W2); a failed
        precondition fails its wave (its gate was Excluded) with PRECONDITION_FAILED problems and
        the advice to repair from w<w>_preconditions after the fix.
    platform_waves: {wave_id: [session ids or task keys]} whose Genie Code attempts all had the
        platform start-failure signature (platform_failures, item 49). A failed wave with entries is
        marked platform; when every failed wave is, the verdict is paused_platform
        (BUILD_PAUSED_PLATFORM): nothing the sessions did caused it, so no repair now.

    Per wave: gate task not in this run (`only` subset) -> not_in_run; EXCLUDED (an earlier wave
    failed) -> excluded; DISABLED (task disabled in the job) -> disabled; SUCCESS -> the result
    file decides (missing file = fail); any other state (FAILED, TIMEDOUT, UPSTREAM_FAILED,
    CANCELED, ...) -> fail. Excluded and disabled waves are ignored, even if an older result file
    exists, because their gate did not run in this run.
    """
    waves, failed = [], []
    for wid in wave_ids:
        wid = str(wid)
        key = f"w{wid}_gate"
        res = results.get(wid)
        entry = {"wave": wid, "gate_task": key}
        if task_states is not None and f"w{wid}_sync" in task_states:
            entry["sync_task_state"] = task_states[f"w{wid}_sync"]
        sync_problem = _sync_problem(wid, task_states, (sync_results or {}).get(wid))
        # A preconditions result means the sync succeeded (the task runs after it), so it wins over a
        # missing sync file.
        pre_problems = _precondition_problems(wid, task_states, (precondition_results or {}).get(wid))
        if pre_problems:
            if task_states is not None:
                entry["task_state"] = task_states.get(key)
            entry.update(result="fail", problems=pre_problems, precondition_failed=True)
        elif sync_problem:
            if task_states is not None:
                entry["task_state"] = task_states.get(key)
            entry.update(result="fail", problems=[sync_problem], sync_failed=True)
        elif task_states is not None:
            state = task_states.get(key)
            entry["task_state"] = state
            if state is None:
                entry["result"] = "not_in_run"
            elif state in SKIPPED_GATE_STATES:
                entry["result"] = SKIPPED_GATE_STATES[state]
            elif state != "SUCCESS":
                entry.update(result="fail", problems=[f"gate task ended {state} (the gate notebook did not finish)"])
            elif res is None:
                entry.update(result="fail", problems=["gate task succeeded but wrote no result file"])
            else:
                entry.update(result="pass" if res.get("status") == "pass" else "fail",
                             problems=list(res.get("problems") or []))
        elif res is None:
            entry["result"] = "no_result"
        else:
            entry.update(result="pass" if res.get("status") == "pass" else "fail",
                         problems=list(res.get("problems") or []))
        if entry["result"] == "fail":
            statuses = REPAIR_RERUN_STATUSES if session_jobs else FRESH_RUN_STATUSES
            rerun = [[str(sid), st] for sid, st in ((session_statuses or {}).get(wid) or {}).items()
                     if st in statuses]
            if rerun:
                entry["rerun_sessions"] = rerun
                entry["rerun_by"] = "repair" if session_jobs else "fresh_run"
            # P6 blackout: nothing ran; repair from w<w>_sync after the window (not a session re-run).
            if entry.get("sync_failed") and is_blackout(((sync_results or {}).get(wid) or {}).get("error")):
                entry.pop("rerun_sessions", None)
                entry.update(blackout=True, rerun_by="repair")
            plat = [str(x) for x in ((platform_waves or {}).get(wid) or [])]
            if plat:
                entry["platform"] = plat
            failed.append(entry)
        waves.append(entry)
    checked = [e for e in waves if e["result"] in ("pass", "fail")]
    # Nothing checked (every wave disabled, excluded or not in the run) is not a real pass:
    # the run still succeeds, but the verdict is a warning so it is not mistaken for a build.
    return {"passed": not failed, "waves": waves, "failed": [e["wave"] for e in failed],
            "checked": len(checked), "api_used": task_states is not None,
            "disabled": [e["wave"] for e in waves if e["result"] == "disabled"],
            "warning": not failed and not checked,
            "paused_platform": bool(failed) and all(e.get("platform") for e in failed)}


def owner_decision_note(results) -> str | None:
    """' | OWNER_DECISIONS: ...' summary of deferred sessions and waived checks in the gate results
    (item 10 / W1), or None. A build that passed with them must say so."""
    deferred, waived = [], []
    for wid, res in sorted((results or {}).items(), key=lambda kv: str(kv[0])):
        od = (res or {}).get("owner_decisions") or {}
        deferred += [f"w{wid} {sid} ({did})" for sid, did in (od.get("deferred") or {}).items()]
        waived += [f"w{wid} {name!r} ({did})" for name, did in (od.get("waived") or {}).items()]
    if not deferred and not waived:
        return None
    parts = ([f"{len(deferred)} deferred: {', '.join(deferred)}"] if deferred else []) + \
        ([f"{len(waived)} waived: {', '.join(waived)}"] if waived else [])
    return " | OWNER_DECISIONS: " + "; ".join(parts)


def platform_waves_from(results, run_tasks=None) -> dict:
    """{wave_id: [session ids / task keys]} with the platform start-failure signature (item 49).

    results: {wave_id: gate result dict}; sessions whose outcome is platform_unavailable count.
    run_tasks: the build run's runs/get tasks (every attempt); a w<w>_integrate task whose attempts
    all had the signature counts too (its gate then ends UPSTREAM_FAILED without a result file).
    """
    from platform_failures import attempts_summary
    out = {}
    for wid, res in (results or {}).items():
        for sid, s in ((res or {}).get("sessions") or {}).items():
            if (s or {}).get("outcome") == "platform_unavailable":
                out.setdefault(str(wid), []).append(str(sid))
    by_key = {}
    for t in run_tasks or []:
        k = t.get("task_key") or ""
        if k.startswith("w") and k.endswith("_integrate"):
            by_key.setdefault(k, []).append(t)
    for k, attempts in by_key.items():
        attempts.sort(key=lambda x: (int(x.get("attempt_number") or 0), int(x.get("start_time") or 0)))
        if attempts_summary([(a, None) for a in attempts])["all_platform"]:
            out.setdefault(k[1:-len("_integrate")], []).append(k)
    return out


def verdict_message(verdict: dict, per_wave: int = 5) -> str:
    """BUILD_FAILED / BUILD_WARNING / BUILD_PASSED summary with the first problems of each failed wave
    and the repair step. BUILD_WARNING: no wave gate was checked (nothing failed, nothing passed)."""
    disabled = verdict.get("disabled") or []
    skipped = f" ({len(disabled)} disabled wave(s) skipped: {', '.join(disabled)})" if disabled else ""
    if verdict.get("warning"):
        counts = {}
        for e in verdict["waves"]:
            if e["result"] != "disabled":
                counts[e["result"]] = counts.get(e["result"], 0) + 1
        parts = ([f"{len(disabled)} disabled: {', '.join(disabled)}"] if disabled else []) + \
            [f"{n} {r.replace('_', ' ')}" for r, n in counts.items()]
        detail = f" ({'; '.join(parts)})" if parts else ""
        return f"BUILD_WARNING: no wave gate was checked in this run{detail}"
    if verdict["passed"]:
        return f"BUILD_PASSED: {verdict['checked']} wave gate(s) passed{skipped}"
    if verdict.get("paused_platform"):
        first = verdict["failed"][0]
        items = "; ".join(f"wave {e['wave']}: {', '.join(e.get('platform') or [])}"
                          for e in verdict["waves"] if e["result"] == "fail")
        return (f"BUILD_PAUSED_PLATFORM: Genie Code tasks could not start ({items}); every attempt ended "
                f"INTERNAL_ERROR in about a minute with no conversation. Not caused by the build's work. "
                f"Run one smoke run; when it passes, repair from w{first}_sync with rerun_dependent_tasks "
                f"(does not count against max_repairs). If the chain was started from a Databricks Sandbox, "
                f"start it from the UI, a schedule or a service principal instead")
    lines = [f"BUILD_FAILED: {len(verdict['failed'])} wave gate(s) failed: {', '.join(verdict['failed'])}{skipped}"]
    for e in verdict["waves"]:
        if e["result"] != "fail":
            continue
        probs = e.get("problems") or ["(no problems recorded)"]
        lines.append(f"wave {e['wave']}:")
        lines += [f"  - {p}" for p in probs[:per_wave]]
        if len(probs) > per_wave:
            lines.append(f"  ... and {len(probs) - per_wave} more (see wave_{e['wave']}_gate_result.json)")
    first = verdict["failed"][0]
    first_entry = next(e for e in verdict["waves"] if e["wave"] == first)
    if first_entry.get("precondition_failed"):
        lines.append(f"No session ran. Fix what the hint says, then repair from w{first}_preconditions with "
                     f"rerun_dependent_tasks (w{first}_sync if the fix was pushed to the branch); see "
                     f"docs/prompts/repair-failed-wave.md")
    elif first_entry.get("blackout"):
        lines.append(f"Blackout window: start nothing until it is clear (see wave_{first}_sync.json). Then repair "
                     f"from w{first}_sync with rerun_dependent_tasks; that repair does not count against "
                     f"max_repairs; see docs/prompts/repair-failed-wave.md")
    elif first_entry.get("sync_failed"):
        lines.append(f"Fix the cause (see wave_{first}_sync.json), then repair from w{first}_sync "
                     f"with rerun_dependent_tasks; see docs/prompts/repair-failed-wave.md")
    elif first_entry.get("rerun_sessions") and first_entry.get("rerun_by") == "repair":
        names = ", ".join(f"{sid} ({st})" for sid, st in first_entry["rerun_sessions"])
        where = (f"w{first}_sync (a fix pushed to the branch) or w{first}_sessions"
                 if "sync_task_state" in first_entry else f"w{first}_sessions")  # no sync task: workspace mode
        lines.append(f"Session(s) {names} must run again; their iterations failed, so a repair re-runs them. "
                     f"Fix the cause, then repair from {where} with rerun_dependent_tasks; "
                     f"see docs/prompts/repair-failed-wave.md")
    elif first_entry.get("rerun_sessions"):
        names = ", ".join(f"{sid} ({st})" for sid, st in first_entry["rerun_sessions"])
        lines.append(f"Session(s) {names} must run again, and a repair would not re-run them (their "
                     f"iterations ended SUCCESS). Fix the cause, then start a fresh run with `only` = "
                     f"wave {first}'s tasks, every later wave's tasks and build_verdict, or keep this run "
                     f"if it holds fresh evidence; see docs/prompts/repair-failed-wave.md")
    elif "sync_task_state" in first_entry:
        lines.append(f"Fix the cause, then repair from w{first}_integrate (or w{first}_sessions / w{first}_gate; "
                     f"w{first}_sync if a fix was pushed to the branch) with rerun_dependent_tasks; "
                     f"see docs/prompts/repair-failed-wave.md")
    else:
        lines.append(f"Fix the cause, then repair from w{first}_integrate (or w{first}_sessions / w{first}_gate) "
                     f"with rerun_dependent_tasks; see docs/prompts/repair-failed-wave.md")
    return "\n".join(lines)


# --- Freshness baseline (backlog items 1 and 14, W4) ----------------------------------
# A runtime target's freshness is measured from `fresh_since`: run_start (default: the build run's
# start), wave_start (the first sync, preconditions or sessions task of this wave in this run, so a
# fresh run started with `only` still counts the earlier waves' deployments as fresh only if they
# happened in this run's wave) or an ISO 8601 timestamp (an owner-approved fixed point).

FRESH_SINCE_KEYWORDS = ("run_start", "wave_start")


def parse_iso(value):
    """datetime (UTC) for an ISO 8601 string ('Z' accepted), else None."""
    from datetime import datetime, timezone
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def fresh_since_problem(value):
    """Validation message for a fresh_since value, or None when it is valid (or absent)."""
    if value is None or value in FRESH_SINCE_KEYWORDS or parse_iso(value) is not None:
        return None
    return f"fresh_since must be one of {list(FRESH_SINCE_KEYWORDS)} or an ISO 8601 timestamp, not {value!r}"


def wave_start_ms(run_tasks, wave):
    """Earliest start_time (ms) of this wave's w<w>_sync, w<w>_preconditions or w<w>_sessions task
    attempts in the run, or None. run_tasks: runs/get tasks (dicts or SDK objects).

    Earliest, not latest, on purpose (owner decision 2026-12-28, L5P T2): a repair re-runs only failed
    iterations, so a target deployed by a session the repair kept was deployed before the repair's
    start; measuring from the repair would fail it although it is this run's evidence."""
    keys = {f"w{wave}_sync", f"w{wave}_preconditions", f"w{wave}_sessions"}
    starts = []
    for t in run_tasks or []:
        key = t.get("task_key") if isinstance(t, dict) else getattr(t, "task_key", None)
        st = t.get("start_time") if isinstance(t, dict) else getattr(t, "start_time", None)
        if key in keys and st:
            starts.append(int(st))
    return min(starts) if starts else None


def freshness_baseline(tgt: dict, run_start, wave_start):
    """(baseline datetime or None, basis text) for one runtime target.

    run_start / wave_start: datetimes or None. wave_start falls back to run_start (said in the
    basis) when the wave's start is unknown; an invalid value falls back to run_start too (the
    manifest validator reports it before a run).
    """
    v = (tgt or {}).get("fresh_since", "run_start")
    if v == "wave_start":
        if wave_start is not None:
            return wave_start, "wave_start"
        return run_start, "run_start (wave start unknown)"
    if v == "run_start":
        return run_start, "run_start"
    ts = parse_iso(v)
    if ts is not None:
        return ts, f"fixed {v}"
    return run_start, f"run_start (invalid fresh_since {v!r})"


# --- Required gate checks -----------------------------------------------------------


def required_check_problems(wave_cfg: dict, gate, waived=None) -> list:
    """Every name in the wave's required_checks must be in the gate file's checks with result pass.

    A missing gate file is reported elsewhere, so nothing is added for it here. waived: check names
    an owner decision waived (owner_decisions.py, item 10); a reported, failing waived check is not a
    problem (the gate records it as waived). A waived check that was not reported is still a problem.
    """
    required = wave_cfg.get("required_checks") or []
    if not required or gate is None:
        return []
    checks = {c.get("name"): c for c in (gate.get("checks") or []) if isinstance(c, dict)}
    probs = []
    for name in required:
        c = checks.get(name)
        if c is None:
            probs.append(f"required check {name!r} not reported in the gate file's checks")
        elif c.get("result") != "pass" and name in (waived or ()):
            continue
        elif c.get("result") != "pass":
            detail = f": {c.get('detail')}" if c.get("detail") else ""
            probs.append(f"required check {name!r} result={c.get('result')!r}{detail}")
    return probs


# --- Genie space content matching ----------------------------------------------------

# Lists of objects are compared as sets, ordered by the first key every element has.
_SORT_KEYS = ("id", "identifier", "column_name", "name")


def _norm(v):
    if isinstance(v, dict):
        return {k: _norm(x) for k, x in v.items()}
    if isinstance(v, list):
        if v and all(isinstance(x, str) for x in v):
            return "".join(v)  # the server splits text into one list element per line
        items = [_norm(x) for x in v]
        if items and all(isinstance(x, dict) for x in items):
            key = next((k for k in _SORT_KEYS if all(k in x for x in items)), None)
            if key:
                items = sorted(items, key=lambda x: str(x[key]))
        return items
    return v


def normalise_genie_space(space: dict) -> dict:
    """Normalise a serialized Genie space (deployed or bundle source) for comparison.

    1. data_sources.metric_views is merged into data_sources.tables (the server lists both together).
    2. Lists of strings are joined (the server splits text into line arrays).
    3. Lists of objects are sorted by id / identifier / column_name / name.
    Confirmed on a real deployed Genie space against its bundle source (*.geniespace.json).
    """
    s = copy.deepcopy(space or {})
    ds = s.get("data_sources")
    if isinstance(ds, dict) and ds.get("metric_views"):
        ds["tables"] = list(ds.get("tables") or []) + list(ds.pop("metric_views"))
    elif isinstance(ds, dict):
        ds.pop("metric_views", None)
    return _norm(s)


def content_diff(source, deployed, limit: int = 10, path: str = "") -> list:
    """Paths where two normalised documents differ (at most `limit`)."""
    out = []

    def walk(a, b, p):
        if len(out) >= limit:
            return
        if isinstance(a, dict) and isinstance(b, dict):
            for k in sorted(set(a) | set(b)):
                q = f"{p}.{k}" if p else str(k)
                if k not in b:
                    out.append(f"{q}: only in source")
                elif k not in a:
                    out.append(f"{q}: only in deployed")
                else:
                    walk(a[k], b[k], q)
                if len(out) >= limit:
                    return
        elif isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                out.append(f"{p or '<root>'}: {len(a)} items in source, {len(b)} deployed")
                return
            for i, (x, y) in enumerate(zip(a, b)):
                walk(x, y, f"{p}[{i}]")
        elif a != b:
            out.append(f"{p or '<root>'}: differs")

    walk(source, deployed, path)
    return out


def _load_yaml(path):
    import yaml  # PyYAML ships with Databricks runtimes / serverless

    with open(path) as f:
        return yaml.safe_load(f)


def bundle_yaml_files(bundle_root: str) -> list:
    """databricks.yml plus every file its `include` globs match (relative to bundle_root)."""
    root = next((os.path.join(bundle_root, n) for n in ("databricks.yml", "databricks.yaml")
                 if os.path.isfile(os.path.join(bundle_root, n))), None)
    if root is None:
        return []
    files = [root]
    try:
        includes = (_load_yaml(root) or {}).get("include") or []
    except Exception:
        includes = []
    for pat in includes:
        for f in sorted(glob.glob(os.path.join(bundle_root, str(pat)), recursive=True)):
            if os.path.isfile(f) and f not in files:
                files.append(f)
    return files


def find_bundle_source(bundle_root: str, resource_type: str, resource_key: str):
    """(absolute path | None, basis) of resources.<resource_type>.<resource_key>.file_path.

    file_path is relative to the YAML file that declares it. Target-level overrides
    (targets.<t>.resources...) are not read.
    """
    files = bundle_yaml_files(bundle_root)
    if not files:
        return None, f"no databricks.yml in {bundle_root}"
    for f in files:
        try:
            doc = _load_yaml(f) or {}
        except Exception:
            continue
        res = ((doc.get("resources") or {}).get(resource_type) or {}).get(resource_key)
        if isinstance(res, dict) and res.get("file_path"):
            p = os.path.normpath(os.path.join(os.path.dirname(f), str(res["file_path"])))
            return p, f"{os.path.relpath(f, bundle_root)}: resources.{resource_type}.{resource_key}.file_path"
    return None, f"resources.{resource_type}.{resource_key}.file_path not found in the bundle's YAML"


def locate_genie_source(tgt: dict, build_root: str):
    """(path | None, basis) of a genie_space target's bundle source file.

    source_file (relative to the target's bundle_root) wins; else resource_key is looked up in
    the bundle's resource YAML. bundle_root defaults to build_root (relative = under build_root).
    """
    broot = tgt.get("bundle_root") or build_root
    if not os.path.isabs(broot):
        broot = os.path.join(build_root, broot)
    if tgt.get("source_file"):
        p = os.path.normpath(os.path.join(broot, tgt["source_file"]))
        basis = "source_file"
    elif tgt.get("resource_key"):
        p, basis = find_bundle_source(broot, "genie_spaces", tgt["resource_key"])
        if p is None:
            return None, basis
    else:
        return None, "no source_file or resource_key on the runtime target"
    if not os.path.isfile(p):
        return None, f"source file {p} not found ({basis})"
    return p, basis


def genie_freshness(updated_after_start, source, source_basis: str, deployed: dict, limit: int = 10) -> dict:
    """Freshness entry for a Genie space.

    updated_after_start: True / False, or None when the space has no update_time.
    source: parsed bundle source (dict) or None (source_basis says why).
    fresh = updated after the run started; current = deployed content equals the source after
    normalisation; otherwise stale (differences listed) or timestamp only (no source to compare).
    """
    if updated_after_start:
        return {"result": "pass", "basis": "fresh: updated after run start"}
    when = "has no update_time" if updated_after_start is None else "was last updated before this build run"
    if source is None:
        return {"result": "fail", "basis": f"timestamp only: {source_basis}",
                "detail": f"space {when} and there is no bundle source to compare"}
    diffs = content_diff(normalise_genie_space(source), normalise_genie_space(deployed), limit=limit)
    if not diffs:
        return {"result": "pass", "basis": "current: content matches source", "source": source_basis}
    return {"result": "fail", "basis": f"stale: content differs ({len(diffs)}{'+' if len(diffs) >= limit else ''} paths)",
            "source": source_basis, "differences": diffs,
            "detail": f"space {when} and its content differs from the bundle source"}
