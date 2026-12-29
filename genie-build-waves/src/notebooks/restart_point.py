"""Restart point after a fix (backlog item 40, design L300-03).

choose_restart_point: the earliest wave whose inputs a fix changed, from the manifest and the changed
paths (git diff --name-only <failed run's synced head>..<fix head>), or "unknown" when a change
cannot be mapped to sessions (the decision then escalates).

restart_plan: how to restart from that wave, given what this run's sessions did. A repair re-runs
only failed for_each iterations, so it is enough only when every session that must run again failed
its iteration in the first pass of its wave. Otherwise (a passed session is affected by the fix, or
the failure came from a continuation pass, spike S1) the plan is a fresh run of the affected waves
that reuses the unaffected passed sessions (skip_passed_from_run) and forces the affected ones to
run again (rerun_sessions).

Plain Python (no Spark or dbutils), so the tests can import it.
"""

import re

from session_status import is_owned, norm_path
from waves_manifest import (is_archived, manifest_test_roots, runnable_waves, subject_of_test,
                            sync_enabled, _under_roots)

# Manifest diff (L300-03 section 4).
SESSION_FIELDS = ("scope", "owned_paths", "exclude_paths", "mode", "authorizations", "runtime_targets",
                  "context_notes", "plan_file", "timeout_minutes", "title")
WAVE_FIELDS = ("gate", "runtime_gate", "required_checks", "validate_bundles", "manual_prereqs",
               "preconditions", "concurrency", "continuation_passes")
GLOBAL_EVERY_SESSION = ("defaults", "protected_resources", "blackout_windows", "context_files")
GLOBAL_UNKNOWN = ("workflow", "status_dir", "plans_dir", "sessions_dir", "branch", "repo_root",
                  "bundle_root", "test_roots")
GLOBAL_IGNORED = ("description", "build", "name", "version")


def _sessions(m):
    """[(wave_index, wave_id, session)] for runnable waves, in manifest order."""
    return [(i, str(wv.get("wave_id")), s) for i, wv in enumerate(runnable_waves(m))
            for s in wv.get("sessions") or []]


def _archived_sessions(m):
    return [s for wv in m.get("waves") or [] if is_archived(wv) for s in wv.get("sessions") or []]


def _under(path, folder):
    folder = norm_path(folder or "").rstrip("/")
    return bool(folder) and (path == folder or path.startswith(folder + "/"))


def manifest_diff_hits(before: dict, after: dict) -> dict:
    """{"sessions": {sid: [reason]}, "every": [reason], "unknown": [reason]} for a manifest change."""
    hits = {"sessions": {}, "every": [], "unknown": []}

    def add(sid, why):
        hits["sessions"].setdefault(str(sid), []).append(why)

    bw = [(str(w.get("wave_id")), [str(s.get("session_id")) for s in w.get("sessions") or []], is_archived(w))
          for w in before.get("waves") or []]
    aw = [(str(w.get("wave_id")), [str(s.get("session_id")) for s in w.get("sessions") or []], is_archived(w))
          for w in after.get("waves") or []]
    if [(w, s) for w, s, a in bw if not a] != [(w, s) for w, s, a in aw if not a]:
        hits["unknown"].append("manifest: waves or sessions added, removed, reordered or archived")
        return hits
    for key in set(before) | set(after):
        if key == "waves" or before.get(key) == after.get(key) or key in GLOBAL_IGNORED:
            continue
        if key in GLOBAL_EVERY_SESSION:
            hits["every"].append(f"manifest: {key} changed")
        elif key == "runtime_targets":
            bt, at = before.get(key) or {}, after.get(key) or {}
            for name in set(bt) | set(at):
                if bt.get(name) != at.get(name):
                    users = [str(s.get("session_id")) for _, _, s in _sessions(after)
                             if name in (s.get("runtime_targets") or [])]
                    if not users:
                        hits["unknown"].append(f"manifest: runtime target {name} changed and no session lists it")
                    for sid in users:
                        add(sid, f"manifest: runtime target {name} changed")
        else:
            hits["unknown"].append(f"manifest: {key} changed")
    bwaves = {str(w.get("wave_id")): w for w in before.get("waves") or []}
    for w in after.get("waves") or []:
        if is_archived(w):
            continue
        old = bwaves.get(str(w.get("wave_id"))) or {}
        if any(old.get(f) != w.get(f) for f in WAVE_FIELDS):
            first = next(iter(w.get("sessions") or []), None)
            if first is None:
                hits["unknown"].append(f"manifest: wave {w.get('wave_id')} gate changed and it has no sessions")
            else:
                add(first.get("session_id"), f"manifest: wave {w.get('wave_id')} gate fields changed")
        olds = {str(s.get("session_id")): s for s in old.get("sessions") or []}
        for s in w.get("sessions") or []:
            o = olds.get(str(s.get("session_id"))) or {}
            changed = [f for f in SESSION_FIELDS if o.get(f) != s.get(f)]
            if o.get("depends_on") != s.get("depends_on"):
                changed.append("depends_on")
            if changed:
                add(s.get("session_id"), f"manifest: session fields changed: {', '.join(changed)}")
    return hits


def choose_restart_point(manifest: dict, changed_paths, failed_wave, manifest_path: str | None = None,
                         manifest_before: dict | None = None) -> dict:
    """Earliest wave whose inputs the fix changed (L300-03 sections 3 and 5).

    manifest: the manifest after the fix. changed_paths: build_root-relative paths changed by the
    fix. failed_wave: the earliest wave that failed in the run being repaired. manifest_path: the
    manifest's build_root-relative path (R6); manifest_before: its content before the fix (needed when
    the manifest changed; without it the change is unknown).
    Returns {"status": "ok", "wave", "wave_index", "affected": [{session, wave, rules}],
    "skipped_waves", "failed_wave"} or {"status": "unknown", "unknown": [reasons], "failed_wave"}.
    """
    waves = runnable_waves(manifest)
    order = [str(w.get("wave_id")) for w in waves]
    failed = str(failed_wave)
    if failed not in order:
        return {"status": "unknown", "unknown": [f"failed wave {failed} is not a runnable wave"], "failed_wave": failed}
    sessions = _sessions(manifest)
    by_sid = {str(s.get("session_id")): (i, wid, s) for i, wid, s in sessions}
    archived = _archived_sessions(manifest)
    status_dir = manifest.get("status_dir") or ".build-status"
    sessions_dir = manifest.get("sessions_dir") or "docs/sessions"
    plans_dir = manifest.get("plans_dir") or "docs/plans"
    context = {norm_path(p) for p in manifest.get("context_files") or []}
    roots = manifest_test_roots(manifest)
    targets = manifest.get("runtime_targets") or {}
    mpath = norm_path(manifest_path) if manifest_path else None

    rules, unknown = {}, []

    def hit(sid, rule):
        rules.setdefault(str(sid), []).append(rule)

    for raw in changed_paths or []:
        p = norm_path(raw)
        if not p:
            continue
        if _under(p, status_dir) or _under(p, sessions_dir):
            continue  # R1
        if mpath and p == mpath:  # R6
            if manifest_before is None:
                unknown.append(f"{p}: manifest changed but its earlier content was not given")
                continue
            d = manifest_diff_hits(manifest_before, manifest)
            unknown += d["unknown"]
            for why in d["every"]:
                for sid in by_sid:
                    hit(sid, f"R6 {why}")
            for sid, whys in d["sessions"].items():
                for why in whys:
                    hit(sid, f"R6 {why}")
            continue
        matched = False
        if p in context:  # R5
            for sid in by_sid:
                hit(sid, f"R5 context file {p}")
            matched = True
        for i, wid, s in sessions:
            sid = str(s.get("session_id"))
            if is_owned(p, s):
                hit(sid, f"R2 owns {p}")
                matched = True
            if s.get("plan_file") and p == norm_path(f"{plans_dir}/{s['plan_file']}"):
                hit(sid, f"R3 plan file {p}")
                matched = True
        if not matched and _under_roots(p, roots):  # R4
            subj = subject_of_test(p)
            if subj:
                for i, wid, s in sessions:
                    for own in s.get("owned_paths") or []:
                        base = norm_path(own).rsplit("/", 1)[-1].split(".")[0].lower()
                        if base == subj:
                            hit(str(s.get("session_id")), f"R4 test {p} of {own}")
                            matched = True
        for name, t in targets.items():  # R7
            src = t.get("source_file")
            if src and (p == norm_path(src) or p.endswith("/" + norm_path(src))):
                for i, wid, s in sessions:
                    if name in (s.get("runtime_targets") or []):
                        hit(str(s.get("session_id")), f"R7 source of runtime target {name}")
                        matched = True
        if not matched and any(is_owned(p, s) for s in archived):  # R8
            unknown.append(f"{p}: owned by a session of an archived wave (cannot be re-run)")
            continue
        if not matched:  # R9
            unknown.append(f"{p}: no session owns it and it is not a plan, test, context or target file")

    if unknown:
        return {"status": "unknown", "unknown": unknown, "failed_wave": failed}

    affected = set(rules)
    grew = True
    while grew:  # transitive depends_on
        grew = False
        for i, wid, s in sessions:
            sid = str(s.get("session_id"))
            if sid not in affected and any(str(d) in affected for d in s.get("depends_on") or []):
                affected.add(sid)
                rules.setdefault(sid, []).append("depends_on an affected session")
                grew = True
    failed_index = order.index(failed)
    w_index = min([by_sid[sid][0] for sid in affected] + [failed_index])
    wave = order[w_index]
    return {
        "status": "ok",
        "wave": wave,
        "wave_index": w_index,
        "affected": [{"session": sid, "wave": by_sid[sid][1], "rules": rules[sid]}
                     for sid in sorted(affected, key=lambda x: (by_sid[x][0], x))],
        "skipped_waves": order[:w_index],
        "failed_wave": failed,
    }


_WAVE_STEPS = ("sync", "synced", "preconditions", "preconditions_ok", "sessions", "find_incomplete",
               "has_incomplete", "continue", "integrate", "gate", "gate_check")
_STEP_RE = re.compile(r"^w(.+?)_(sync|synced|preconditions_ok|preconditions|sessions|find_incomplete|"
                      r"has_incomplete|continue|integrate|gate_check|gate)(\d*)$")


def _task_rank(key: str):
    """Sort key: each wave's tasks in task-graph order (continuation passes by number), then others."""
    m = _STEP_RE.match(key)
    if not m:
        return (1, key, 0, 0)
    step, n = m.group(2), int(m.group(3) or 1)
    i = _WAVE_STEPS.index(step)
    if step in ("find_incomplete", "has_incomplete", "continue"):
        return (0, m.group(1), 10 * n + i, 0)   # pass n: find, has, continue
    return (0, m.group(1), i if i < 5 else 10_000 + i, 0)


def _wave_tasks(wave_id: str, task_keys) -> list[str]:
    prefix = f"w{wave_id}_"
    return [k for k in task_keys if k.startswith(prefix)]


def restart_plan(manifest: dict, point: dict, session_runs: dict, build_run_id, task_keys=None,
                 session_jobs: bool = True) -> dict:
    """How to restart from point["wave"].

    session_runs: {session_id: {"status": final status or None, "iteration_failed": bool,
    "pass": "first" | "continuation"}} for this run (the gate's session outcomes plus the iteration
    results). task_keys: the build run's task keys (for a fresh run's `only`).
    Returns one of:
      {"mode": "escalate", "reason"}  when point is unknown;
      {"mode": "repair", "task_key", "rerun_dependent_tasks": True, "rerun_sessions": [...]}
      {"mode": "fresh_run", "only": [...], "job_parameters": {"skip_passed_from_run", "rerun_sessions"},
       "rerun_sessions": [...], "reason"}
    rerun_sessions: sessions that must run again: the affected ones plus every session of the restart
    wave or later whose status is not pass.
    """
    if point.get("status") != "ok":
        return {"mode": "escalate", "reason": "; ".join(point.get("unknown") or ["restart point unknown"])}
    waves = runnable_waves(manifest)
    order = [str(w.get("wave_id")) for w in waves]
    w_index = point["wave_index"]
    later = {str(s.get("session_id")) for w in waves[w_index:] for s in w.get("sessions") or []}
    must = {a["session"] for a in point["affected"]}
    must |= {sid for sid in later if (session_runs.get(sid) or {}).get("status") != "pass"}
    position = {str(s.get("session_id")): n for n, s in
                enumerate(s for w in waves for s in w.get("sessions") or [])}
    rerun = sorted(must, key=lambda sid: position.get(sid, len(position)))  # manifest order
    failed_index = order.index(str(point["failed_wave"]))
    wave_of = {str(s.get("session_id")): i for i, w in enumerate(waves) for s in w.get("sessions") or []}

    def repair_reruns(sid):
        r = session_runs.get(sid) or {}
        if r.get("iteration_failed") and r.get("pass") == "first":
            return True  # its failed iteration is re-run by the repair
        # A wave after the failure never ran (its tasks were Excluded): the repair runs it in full.
        return wave_of.get(sid, -1) > failed_index and r.get("status") is None and not r.get("iteration_failed")

    repairable = session_jobs and all(repair_reruns(sid) for sid in must)
    wave = point["wave"]
    if repairable:
        key = f"w{wave}_sync" if sync_enabled(manifest) else f"w{wave}_sessions"
        return {"mode": "repair", "task_key": key, "rerun_dependent_tasks": True, "rerun_sessions": rerun,
                "reason": "every session to re-run failed its iteration in the first pass"}
    keys = sorted(task_keys or [], key=_task_rank)  # task-graph order, whatever order the run lists them in
    only = [k for wid in order[w_index:] for k in _wave_tasks(wid, keys)] + (
        ["build_verdict"] if "build_verdict" in keys or not keys else [])
    passed_affected = [sid for sid in rerun if (session_runs.get(sid) or {}).get("status") == "pass"]
    from_cont = [sid for sid in rerun if (session_runs.get(sid) or {}).get("pass") == "continuation"]
    why = []
    if passed_affected:
        why.append(f"passed session(s) affected by the fix: {', '.join(passed_affected)} (a repair re-runs only failed iterations)")
    if from_cont:
        why.append(f"status from a continuation pass: {', '.join(from_cont)} (a repair from w{wave}_sync does not re-run them)")
    if not session_jobs:
        why.append("inline runner: a blocked or failed session's iteration ended SUCCESS")
    if not why:
        why.append("a session to re-run did not fail its iteration")
    return {"mode": "fresh_run", "only": only,
            "job_parameters": {"skip_passed_from_run": str(build_run_id), "rerun_sessions": ",".join(rerun)},
            "rerun_sessions": rerun, "reason": "; ".join(why)}
