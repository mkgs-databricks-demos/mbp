"""Session status-file consistency rules, shared by wave_gate_check and the unit tests.

Inherited files. When a wave's gate fails, the integrator leaves the failing session's code
uncommitted. The usual recovery is a new build run from that wave, so the rerun session starts
with the earlier run's changes already in its owned_paths. It keeps them and lists them in its
top-level files_changed, but none of this run's attempts touched them.

The gate infers those files instead of trusting the runner to declare them: a file in
files_changed that no attempt lists is *inherited* when a status file of the same session from
another run (status_dir/<other_run_id>/<session_id>.json) lists it. For a converge session:

    files_changed == inherited files  UNION  every attempt's files_changed

An inherited file must still match the session's owned_paths and not its exclude_paths.
A file no attempt and no earlier run explains is still inconsistent.

Session outcome. A Genie Code session that stops at the step limit still ends its for_each
iteration SUCCESS. session_outcome combines the iteration's agent response (jobs/runs/get-output)
with the status file, so the gate can name the session, its conversation and the next step.

Continuation passes. incomplete_sessions lists the sessions of a wave with no final status
(FINAL_STATUSES): status file missing, unreadable (bad JSON or not an object) or any other
status. The build job re-runs them (runner continuation=k) before the integrator. The gate
uses the same session_outcome, so the find task and the gate cannot disagree. map_iterations
matches a for_each task's iterations to sessions and drops iterations kept from an earlier
attempt (repair), whose index no longer matches the current input list.

Plain Python (no Spark / dbutils imports), so the tests can import it directly.
"""

import json
import os
import re


def norm_path(p: str) -> str:
    """Normalise a build_root-relative path: forward slashes, no leading './'."""
    p = os.path.normpath(str(p).strip()).replace(os.sep, "/")
    return p[2:] if p.startswith("./") else p


def _glob_regex(pattern: str) -> re.Pattern:
    """Glob -> regex: '**/' any dirs (or none), '**' anything, '*' / '?' within one segment.

    A pattern ending in '/' matches everything below that directory.
    """
    pat = str(pattern).strip()
    if pat.startswith("./"):
        pat = pat[2:]
    if pat.endswith("/"):
        pat += "**"
    out, i = [], 0
    while i < len(pat):
        if pat.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pat.startswith("**", i):
            out.append(".*")
            i += 2
        elif pat[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pat[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pat[i]))
            i += 1
    return re.compile("^" + "".join(out) + "$")


def matches_any(path: str, patterns) -> bool:
    p = norm_path(path)
    return any(_glob_regex(g).match(p) for g in (patterns or []))


def is_owned(path: str, session: dict) -> bool:
    """True when path matches the session's owned_paths and none of its exclude_paths."""
    return matches_any(path, session.get("owned_paths")) and not matches_any(path, session.get("exclude_paths"))


def attempt_files(status: dict) -> set:
    """Union of every attempt's files_changed."""
    return {norm_path(f) for a in (status.get("attempts") or []) for f in (a.get("files_changed") or [])}


def prior_run_files(status_root: str, run_id: str, session_id: str) -> dict:
    """Files the same session listed in other runs' status files: {path: run_id}.

    Reads status_root/<other_run_id>/<session_id>.json (top-level files_changed and every
    attempt's files_changed). The newest status file wins when several runs list a path.
    Unreadable or malformed files are skipped.
    """
    found = []
    if not status_root or not os.path.isdir(status_root):
        return {}
    for other in os.listdir(status_root):
        if other == str(run_id):
            continue
        p = os.path.join(status_root, other, f"{session_id}.json")
        if not os.path.isfile(p):
            continue
        try:
            with open(p) as f:
                st = json.load(f)
        except (OSError, ValueError):
            continue
        files = {norm_path(x) for x in (st.get("files_changed") or [])} | attempt_files(st)
        found.append((os.path.getmtime(p), other, files))
    result = {}
    for _, other, files in sorted(found, key=lambda t: t[0]):  # oldest first, newest overwrites
        for path in files:
            result[path] = other
    return result


def check_files_changed(session: dict, status: dict, prior_files: dict) -> dict:
    """Check a converge session's files_changed against its attempts and earlier runs.

    Returns {"inherited": [{"path", "run_id"}], "problems": [str]}. Sessions in other modes have
    no attempts, so nothing is inferred and nothing is reported (behaviour unchanged).
    """
    sid = session.get("session_id")
    if session.get("mode") != "converge":
        return {"inherited": [], "problems": []}
    top = {norm_path(f) for f in (status.get("files_changed") or [])}
    att = attempt_files(status)
    problems, inherited, unexplained = [], [], []

    missing = sorted(att - top)
    if missing:
        problems.append(f"session {sid}: attempt files missing from files_changed: {missing}")

    for path in sorted(top - att):
        if path in prior_files:
            inherited.append({"path": path, "run_id": prior_files[path]})
        else:
            unexplained.append(path)
    if unexplained:
        problems.append(
            f"session {sid}: files_changed lists files no attempt changed and no earlier run of "
            f"this session lists: {unexplained}"
        )

    not_owned = [i["path"] for i in inherited if not is_owned(i["path"], session)]
    if not_owned:
        problems.append(f"session {sid}: inherited files outside owned_paths or in exclude_paths: {not_owned}")

    return {"inherited": inherited, "problems": problems}


# --- Session outcome (step limit / unfinished sessions) ------------------------------

# Genie Code's reply when a turn runs out of steps (genie_task_output.agent_output.response).
STEP_LIMIT_TEXT = "reached the maximum number of steps"


def is_step_limit(response) -> bool:
    return STEP_LIMIT_TEXT in str(response or "").lower()


FINAL_STATUSES = frozenset({"pass", "fail", "blocked", "error"})


def session_outcome(response, status, unreadable: bool = False, platform: bool = False) -> dict:
    """{"outcome": complete | step_limit | in_progress | unreadable | missing | platform_unavailable,
    "warning": str | None}.

    platform: every Genie Code attempt of the session had the platform start-failure signature
    (platform_failures.attempts_summary(...)["all_platform"]); an incomplete session is then
    platform_unavailable instead of missing / in_progress (backlog item 49).

    response: the iteration's agent response text (None when unknown).
    status: the parsed status file, or None when it does not exist or cannot be read.
    unreadable: True when the file exists but is not valid JSON (read_status_file).
    Only FINAL_STATUSES are complete; any other value (in_progress, null, a typo) is not.
    The final status write is the session's last step, so a step limit after it gets a
    warning but changes nothing.
    """
    hit = is_step_limit(response)
    if unreadable or (status is not None and not isinstance(status, dict)):
        return {"outcome": "unreadable", "warning": None}
    if status is not None and status.get("status") in FINAL_STATUSES:
        warn = "hit the step limit after writing its final status" if hit else None
        return {"outcome": "complete", "warning": warn}
    if platform:
        return {"outcome": "platform_unavailable", "warning": None}
    if hit:
        return {"outcome": "step_limit", "warning": None}
    return {"outcome": "in_progress" if status is not None else "missing", "warning": None}


def read_status_file(path):
    """(status, problem): the parsed status dict, or None with 'missing' / 'unreadable'."""
    if not os.path.isfile(path):
        return None, "missing"
    try:
        with open(path) as f:
            st = json.load(f)
    except (OSError, ValueError):
        return None, "unreadable"
    return (st, None) if isinstance(st, dict) else (None, "unreadable")


def incomplete_sessions(wave_cfg: dict, status_dir: str, platform_sessions=None) -> list[dict]:
    """Sessions with no final status in status_dir, in manifest order.

    Returns [{"session_id", "title", "reason"}], reason = missing | unreadable | in_progress
    (in_progress = any status outside FINAL_STATUSES). This is session_outcome without an
    agent response, so it matches the gate. pass / fail / blocked / error are not re-run.
    """
    out = []
    for s in wave_cfg.get("sessions") or []:
        sid = s.get("session_id")
        st, problem = read_status_file(os.path.join(status_dir, f"{sid}.json"))
        oc = session_outcome(None, st, unreadable=problem == "unreadable",
                             platform=str(sid) in {str(x) for x in (platform_sessions or ())})["outcome"]
        if oc != "complete":
            out.append({"session_id": sid, "title": s.get("title", sid), "reason": oc})
    return out


def session_problem(session_id, outcome: str, conversation_id, wave, progress=None, continued: int = 0) -> str:
    """Gate problem text for a session that is not complete: who, which conversation, what next.

    continued: the continuation pass that ran the session last (0 = only the first run).
    """
    conv = f"conversation {conversation_id}" if conversation_id else "conversation unknown"
    what = {
        "step_limit": "hit the Genie Code step limit",
        "in_progress": "stopped before finishing (status file has no final status)",
        "missing": "wrote no status file",
        "unreadable": "wrote a status file that is not a readable JSON object",
        "platform_unavailable": ("could not start (every Genie Code attempt ended INTERNAL_ERROR in about a "
                                 "minute with no conversation: platform_unavailable)"),
    }.get(outcome, outcome)
    if continued:
        what += f" after continuation pass {continued}"
    nxt = ""
    if isinstance(progress, dict) and progress.get("next"):
        nxt = f"; next step: {progress['next']}"
    if outcome == "platform_unavailable":
        return (f"session {session_id} {what}: not caused by the session's work; when one smoke run "
                f"passes, repair from w{wave}_sync (does not count against max_repairs)")
    return (f"session {session_id} {what} ({conv}{nxt}): resume that conversation, "
            f"then repair from w{wave}_integrate")


_ITER_RE = re.compile(r"iteration #(\d+)")


def iteration_index(run_name):
    """for_each iteration index from its run name ('w4-1_session iteration #0' -> 0), else None."""
    m = _ITER_RE.search(str(run_name or ""))
    return int(m.group(1)) if m else None


def latest_by_index(entries) -> dict:
    """{index: entry} keeping the highest attempt_number per iteration index (retries).

    entries: dicts with index, attempt_number and anything else.
    """
    best = {}
    for e in entries:
        i = e.get("index")
        if i is None:
            continue
        if i not in best or int(e.get("attempt_number") or 0) >= int(best[i].get("attempt_number") or 0):
            best[i] = e
    return best


SKIPPED_RESULTS = frozenset({"EXCLUDED", "SKIPPED"})


def latest_task_attempt(run_tasks, key):
    """The latest attempt of task key in a runs/get task list that actually ran (None if none did).

    A repair can leave a later Excluded attempt; reading it would drop the earlier iterations.
    """
    ran = [t for t in run_tasks or [] if t.get("task_key") == key
           and ((t.get("state") or {}).get("result_state") not in SKIPPED_RESULTS)]
    if not ran:
        return None
    return max(ran, key=lambda t: (int(t.get("attempt_number") or 0), int(t.get("start_time") or 0)))


def parse_inputs(raw):
    """A for_each task's inputs as a list, or None (e.g. an unresolved {{tasks...}} reference)."""
    if isinstance(raw, list):
        return raw
    if not isinstance(raw, str):
        return None
    try:
        v = json.loads(raw)
    except ValueError:
        return None
    return v if isinstance(v, list) else None


def map_iterations(inputs, entries, not_before=None):
    """({session_id: entry}, [warning]) for a for_each task's iterations.

    inputs: the input list the iterations ran on (iteration #i ran inputs[i]).
    entries: dicts with index, attempt_number, start_time (ms) and anything else.
    not_before: ms timestamp the input list was computed at (the find task's start). An iteration
    that started earlier was kept from an earlier attempt of the for_each (a repair keeps
    SUCCESS iterations), so its index may point at a different session: it is dropped.
    """
    warnings = []
    inputs = inputs if isinstance(inputs, list) else []
    fresh, stale = [], 0
    for e in entries or []:
        st = e.get("start_time")
        if not_before and st and int(st) < int(not_before):
            stale += 1
            continue
        fresh.append(e)
    if stale:
        warnings.append(f"{stale} iteration(s) started before their input list was computed "
                        f"(kept from an earlier attempt); not matched to a session")
    if fresh and not inputs:
        warnings.append(f"{len(fresh)} iteration(s) ran but their input list could not be read; "
                        f"not matched to a session")
        return {}, warnings
    out = {}
    for i, e in sorted(latest_by_index(fresh).items()):
        item = inputs[i] if 0 <= i < len(inputs) else None
        if isinstance(item, dict) and item.get("session_id") is not None:
            out[str(item["session_id"])] = e
        else:
            warnings.append(f"iteration #{i} has no matching input; not matched to a session")
    return out, warnings


# --------------------------------------------------------------------------- session job driver
# Backlog item 7 / P1, plan docs/plans/2026-12-20_failing-iterations-plan.md (A2). Each for_each
# iteration runs a small session job: the Genie Code session, then session_status_check (the
# driver). The driver fails the child run, and so the iteration, when the session did not pass,
# so a repair of the build run re-runs that iteration. Jobs repairs the child run in place and
# re-runs only the driver, so in a repair the driver re-runs the session itself (session-only
# job) before checking.

# D2 (owner decision Q1, 2026-12-20): every final status but pass fails the iteration, blocked
# included. Missing, unreadable and non-final statuses do not: the continuation pass handles them.
ITERATION_FAIL_STATUSES = frozenset({"fail", "error", "blocked"})


def iteration_verdict(status, problem=None) -> dict:
    """{"fail": bool, "status": str | None, "reason": str} for one session's iteration.

    status: the parsed status file (read_status_file), or None. problem: read_status_file's
    'missing' / 'unreadable', if any.
    """
    if problem or not isinstance(status, dict):
        what = problem or "unreadable"
        return {"fail": False, "status": None,
                "reason": f"status file {what}: left to the continuation pass"}
    value = status.get("status")
    if value == "pass":
        return {"fail": False, "status": value, "reason": "pass"}
    if value in ITERATION_FAIL_STATUSES:
        extra = ""
        if value == "blocked":
            on = status.get("blocked_on")
            blocking = str(status.get("blocking") or "").strip()
            extra = "".join([f" on {on}" if on else "", f": {blocking[:200]}" if blocking else ""])
        return {"fail": True, "status": value,
                "reason": f"session ended {value}{extra}; a repair re-runs it after the fix"}
    return {"fail": False, "status": value,
            "reason": f"status {value!r} is not final: left to the continuation pass"}


def in_repair_attempt(repair_history, task_run_id) -> bool:
    """True when task_run_id belongs to a REPAIR of the run (runs/get include_history=true).

    repair_history: list of dicts (API JSON: type, task_run_ids) or SDK objects with the same
    attributes. The original attempt and the serverless automatic retry of a failed task are not
    listed in any REPAIR entry, so they return False (spikes A2 and S2, 2026-12-20).
    """
    try:
        tid = int(task_run_id)
    except (TypeError, ValueError):
        return False
    for h in repair_history or []:
        get = h.get if isinstance(h, dict) else (lambda k, _h=h: getattr(_h, k, None))
        kind = get("type")
        kind = getattr(kind, "value", kind)
        if kind != "REPAIR":
            continue
        if tid in {int(x) for x in (get("task_run_ids") or [])}:
            return True
    return False


def driver_action(repair_history, task_run_id) -> str:
    """'rerun_session' in a repair attempt, else 'check_only'."""
    return "rerun_session" if in_repair_attempt(repair_history, task_run_id) else "check_only"


# --- Reading a session through its child run (item 7 / P1, plan phase 4, D4) ---------------------
# With session jobs, a for_each iteration is a Run Job task: its runs/get-output has no
# genie_task_output, only run_job_output.run_id (the session job run). The Genie Code task is that
# run's `session` task. In a repair, status_check re-ran the session through the session-only job
# and recorded it in its exit value (session_rerun.run_id); that re-run is the latest conversation.

_DRIVER_LOG_MARK = ' | {"session_id"'


def driver_log(output: dict):
    """status_check's log from its runs/get-output: the exit value, or (failed check) the JSON
    after ' | ' in the error. None when neither parses."""
    raw = ((output or {}).get("notebook_output") or {}).get("result")
    if not raw:
        text = str((output or {}).get("error") or "") + "\n" + str((output or {}).get("error_trace") or "")
        i = text.find(_DRIVER_LOG_MARK)
        if i < 0:
            return None
        raw = text[i + 3:]
        try:
            return json.JSONDecoder().raw_decode(raw)[0]
        except ValueError:
            return None
    try:
        v = json.loads(raw)
    except ValueError:
        return None
    return v if isinstance(v, dict) else None


def _genie(output: dict):
    g = (output or {}).get("genie_task_output") or {}
    return g.get("conversation_id"), (g.get("agent_output") or {}).get("response")


def iteration_session(iteration_output: dict, get_run, get_run_output,
                      session_key: str = "session", check_key: str = "status_check",
                      reuse_key: str = "reuse_check", with_attempts: bool = False):
    """(info, warnings) for one for_each iteration, inline runner or session job run.

    iteration_output: runs/get-output of the iteration. get_run / get_run_output: callables taking
    a run id (the Jobs API reads, paged). info has conversation_id, response (the agent reply, for
    the step-limit check), child_run_id (session job run, None inline) and session_run_id (the run
    of the Genie Code task the conversation belongs to: the iteration, the child's session task,
    or the session-only re-run). API errors become warnings; the status file still decides.
    with_attempts: also set info["genie_attempts"], every attempt of the child's session task
    (item 49, platform start failures); off by default so the info shape is unchanged.
    """
    conv, resp = _genie(iteration_output)
    run_id = ((iteration_output or {}).get("metadata") or {}).get("run_id")
    info = {"conversation_id": conv, "response": resp, "child_run_id": None, "session_run_id": run_id}
    warnings = []
    child_id = ((iteration_output or {}).get("run_job_output") or {}).get("run_id")
    if not child_id:  # inline runner (or an iteration with no session job run)
        return info, warnings
    info["child_run_id"] = child_id
    info["session_run_id"] = None
    try:
        tasks = get_run(child_id).get("tasks") or []
    except Exception as e:
        warnings.append(f"session job run {child_id} unreadable ({type(e).__name__})")
        return info, warnings
    session = latest_task_attempt(tasks, session_key)
    if session is None and latest_task_attempt(tasks, reuse_key) is not None:
        # Skip-passed fresh run (D5): reuse_check copied a pass status, the session was Excluded.
        info["reused"] = True
    elif session is None:
        warnings.append(f"session job run {child_id} has no {session_key} task run")
    else:
        info["session_run_id"] = session.get("run_id")
        # Every attempt of the Genie Code session task (item 49: platform start failures).
        if with_attempts:
            info["genie_attempts"] = sorted((x for x in tasks if x.get("task_key") == session_key),
                                            key=lambda x: (int(x.get("attempt_number") or 0),
                                                           int(x.get("start_time") or 0)))
        try:
            info["conversation_id"], info["response"] = _genie(get_run_output(session["run_id"]))
        except Exception as e:
            warnings.append(f"{session_key} task run {session['run_id']} output unreadable ({type(e).__name__})")
    # The latest status_check attempt that re-ran the session (repair) wins over the original.
    checks = sorted((t for t in tasks if t.get("task_key") == check_key),
                    key=lambda t: (int(t.get("attempt_number") or 0), int(t.get("start_time") or 0)),
                    reverse=True)
    for t in checks:
        try:
            log = driver_log(get_run_output(t["run_id"]))
        except Exception as e:
            warnings.append(f"{check_key} run {t['run_id']} output unreadable ({type(e).__name__})")
            continue
        rerun = (log or {}).get("session_rerun") or {}
        if not rerun.get("run_id"):
            continue
        info["session_run_id"], info["conversation_id"] = rerun["run_id"], rerun.get("conversation_id")
        info["response"] = None
        try:
            rr = next(iter(get_run(rerun["run_id"]).get("tasks") or []), None)
            if rr:
                c, info["response"] = _genie(get_run_output(rr["run_id"]))
                info["conversation_id"] = info["conversation_id"] or c
        except Exception as e:
            warnings.append(f"session re-run {rerun['run_id']} unreadable ({type(e).__name__})")
        break
    return info, warnings


def attach_inline_attempts(entries) -> None:
    """Inline runner: set entry["genie_attempts"] to every attempt of the same for_each iteration.

    entries: the gate's iteration entries, one per iteration attempt, each with "index" and "raw"
    (the iteration's runs/get dict: state, start_time, end_time, attempt_number). Entries of session
    jobs (child_run_id set) keep the attempts iteration_session read from the child run.
    """
    by_index = {}
    for e in entries or []:
        by_index.setdefault(e.get("index"), []).append(e.get("raw") or {})
    for e in entries or []:
        if e.get("child_run_id") or e.get("genie_attempts"):
            continue
        e["genie_attempts"] = sorted(by_index.get(e.get("index")) or [],
                                     key=lambda x: (int(x.get("attempt_number") or 0), int(x.get("start_time") or 0)))


# --- Skip passed sessions in a fresh run (item 7 / P1, plan phase 6, D5) --------------------------
# When Jobs refuses a repair (setup re-patched the job), a fresh run is needed. With the build job
# parameter skip_passed_from_run=<earlier build run id>, the session job's reuse_check task copies
# that run's `pass` status file into this run (with reused_from) and the Genie Code session is
# Excluded, provided the session's work is committed on the branch head and its plan has not
# changed since. Anything else runs the session as usual: reuse is only ever an optimisation.


def status_files(status: dict) -> list[str]:
    """Top-level files_changed plus every attempt's files_changed, normalised and sorted."""
    top = {norm_path(f) for f in (status.get("files_changed") or [])}
    return sorted(top | attempt_files(status))


def reuse_git_facts(git, files, plan_path=None, since_epoch=None) -> dict | None:
    """What reuse_decision needs from Git, or None when Git cannot be read.

    git: callable(*args) -> (returncode, stdout) running `git -C <build_root> <args>`; paths are
    build_root-relative. A file counts as committed when HEAD has it (`cat-file -e HEAD:./<f>`)
    and it has no uncommitted change (`status --porcelain -- <f>` empty). plan_changed: the plan
    file's last commit (`log -1 --format=%ct`) is newer than since_epoch (the source status file's
    mtime); None when either is unknown.
    """
    rc, head = git("rev-parse", "HEAD")
    if rc != 0 or not str(head).strip():
        return None
    not_committed = []
    for f in files or []:
        rc_c, _ = git("cat-file", "-e", f"HEAD:./{f}")
        rc_s, out = git("status", "--porcelain", "--", f)
        if rc_c != 0 or rc_s != 0 or str(out).strip():
            not_committed.append(f)
    plan_changed = None
    if plan_path and since_epoch is not None:
        rc_l, ct = git("log", "-1", "--format=%ct", "--", plan_path)
        try:
            plan_changed = int(str(ct).strip()) > int(float(since_epoch)) if rc_l == 0 else None
        except ValueError:
            plan_changed = None
    return {"head": str(head).strip(), "not_committed": not_committed, "plan_changed": plan_changed}


def reuse_decision(source_run_id, run_id, continuation, source_status, source_problem=None,
                   current_exists: bool = False, facts: dict | None = None, forced: bool = False) -> dict:
    """{"reuse": bool, "reason": str} for one session of a skip-passed fresh run.

    source_status / source_problem: read_status_file of status_dir/<source_run_id>/<sid>.json.
    current_exists: this run already has a status file for the session (never overwritten).
    facts: reuse_git_facts, or None when Git could not be read.
    forced: the session is in the run's rerun_sessions (item 40 restart): never reused.
    """
    src = str(source_run_id or "").strip()
    if not src:
        return {"reuse": False, "reason": "skip_passed_from_run not set"}
    if forced:
        return {"reuse": False, "reason": "in rerun_sessions: the restart re-runs this session (item 40)"}
    if src == str(run_id or "").strip():
        return {"reuse": False, "reason": "skip_passed_from_run is this run"}
    if str(continuation or "0").strip() != "0":
        return {"reuse": False, "reason": "continuation pass: never reused"}
    if current_exists:
        return {"reuse": False, "reason": "this run already has a status file for the session"}
    if source_problem or not isinstance(source_status, dict):
        return {"reuse": False, "reason": f"run {src}: status file {source_problem or 'unreadable'}"}
    if source_status.get("status") != "pass":
        return {"reuse": False, "reason": f"run {src}: status {source_status.get('status')!r}, not pass"}
    if facts is None:
        return {"reuse": False, "reason": "Git folder unreadable: cannot check the commit on the branch head"}
    if facts.get("not_committed"):
        return {"reuse": False, "reason": f"not committed on the branch head: {facts['not_committed'][:10]}"}
    if facts.get("plan_changed"):
        return {"reuse": False, "reason": f"plan file changed since run {src}"}
    note = "" if facts.get("plan_changed") is False else " (plan change not checked)"
    return {"reuse": True, "reason": f"run {src} passed and its work is on {str(facts.get('head'))[:12]}{note}"}


def rerun_session_ids(value) -> set:
    """Session ids from the rerun_sessions parameter (comma or whitespace separated)."""
    return {x.strip() for x in str(value or "").replace(",", " ").split() if x.strip()}


def reused_status(source_status: dict, source_run_id, run_id, head, copied_at) -> dict:
    """The status file written into this run for a reused session: the source's, with this run's
    run_id and reused_from (run_id, original_run_id across chained reuses, head, copied_at)."""
    prior = source_status.get("reused_from") if isinstance(source_status.get("reused_from"), dict) else {}
    out = {**source_status, "run_id": str(run_id)}
    out["reused_from"] = {"run_id": str(source_run_id),
                          "original_run_id": str(prior.get("original_run_id") or prior.get("run_id") or source_run_id),
                          "head": head, "copied_at": copied_at}
    return out


# --- Prior status seed (backlog item 21) ---------------------------------------------------------
# A skip-passed fresh run reuses only `pass` status files. A session that ended blocked / fail /
# error / in_progress in the earlier run runs again, and its progress.done would be lost, so a
# one-time side effect (publish, deploy, register) could be repeated. reuse_check therefore copies
# that earlier status file to status_dir/<run_id>/<session_id>.prior.json (with prior_from); the
# runner reads it before its provisional status file and checks each done step against its
# target before skipping it (runner skill, "Prior status seed"). The seed is a hint, never a
# status: readers of status files only match <session_id>.json, so the gate, ledger and
# find_incomplete_sessions never see it.

PRIOR_SEED_STATUSES = ("blocked", "fail", "error", "in_progress")
PRIOR_SEED_SUFFIX = ".prior.json"


def prior_seed_path(status_root: str, run_id, session_id) -> str:
    """status_root/<run_id>/<session_id>.prior.json"""
    return os.path.join(status_root, str(run_id), f"{session_id}{PRIOR_SEED_SUFFIX}")


def prior_seed_decision(source_run_id, run_id, continuation, source_status, source_problem=None,
                        current_exists: bool = False, seed_exists: bool = False) -> dict:
    """{"seed": bool, "reason": str}: copy the earlier non-pass status as a seed for this run?

    Called only when reuse_decision said no. Same inputs as reuse_decision, plus seed_exists
    (this run already has a seed: never overwritten, so a status_check re-run sees the same one).
    No Git facts: the runner re-checks every step itself.
    """
    src = str(source_run_id or "").strip()
    if not src:
        return {"seed": False, "reason": "skip_passed_from_run not set"}
    if src == str(run_id or "").strip():
        return {"seed": False, "reason": "skip_passed_from_run is this run"}
    if str(continuation or "0").strip() != "0":
        return {"seed": False, "reason": "continuation pass: the run's own status file is the record"}
    if current_exists:
        return {"seed": False, "reason": "this run already has a status file for the session"}
    if seed_exists:
        return {"seed": False, "reason": "this run already has a prior status seed"}
    if source_problem or not isinstance(source_status, dict):
        return {"seed": False, "reason": f"run {src}: status file {source_problem or 'unreadable'}"}
    st = source_status.get("status")
    if st not in PRIOR_SEED_STATUSES:
        return {"seed": False, "reason": f"run {src}: status {st!r} is not one of {list(PRIOR_SEED_STATUSES)}"}
    return {"seed": True, "reason": f"run {src} ended {st!r}: seeding its progress for the re-run"}


def prior_seed(source_status: dict, source_run_id, run_id, copied_at) -> dict:
    """The seed written for this run: the earlier status file plus prior_from (run_id, status,
    original_run_id across chained seeds, copied_at). run_id stays the earlier run's, so the seed
    can never pass for this run's status file."""
    prior = source_status.get("prior_from") if isinstance(source_status.get("prior_from"), dict) else {}
    out = dict(source_status)
    out["prior_from"] = {"run_id": str(source_run_id), "status": source_status.get("status"),
                         "original_run_id": str(prior.get("original_run_id") or prior.get("run_id") or source_run_id),
                         "for_run_id": str(run_id), "copied_at": copied_at}
    return out


def set_aside_stale_status(status_path: str, rerun_started_epoch: float, rerun_id, margin_s: float = 60.0,
                           getmtime=None, rename=None) -> dict | None:
    """MC3c F6: after a repair re-ran the session, a status file older than the re-run was written by an
    earlier attempt (the re-run never started, for example in a Genie Code platform window). Checking it
    would replay the old outcome (for example "blocked" after the owner fixed the cause). Rename it to
    <id>.stale-<rerun_id>.json so the session counts as not finished: the wave's continuation pass
    re-runs it. Returns what was done, or None when the file is missing or fresh."""
    import os
    getmtime = getmtime or os.path.getmtime
    rename = rename or os.replace
    try:
        mtime = getmtime(status_path)
    except OSError:
        return None
    if mtime >= rerun_started_epoch - margin_s:
        return None
    base, ext = os.path.splitext(status_path)
    target = f"{base}.stale-{rerun_id}{ext}"
    rename(status_path, target)
    return {"set_aside": target, "status_file_mtime": mtime, "rerun_started": rerun_started_epoch}
