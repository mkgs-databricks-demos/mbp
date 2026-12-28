"""Platform start failures of Genie Code tasks and the origin of a run chain (backlog item 49).

Observed 2026-12-25 to 12-28: a Genie Code task attempt that ends INTERNAL_ERROR about 55 s after
it starts, with the message "Genie Code ran into an unexpected problem" and no conversation in
genie_task_output, did not fail because of the session's work. Two causes produce it:

* platform: a Genie Code service problem (an incident window); retries usually recover it;
* sandbox_origin: the run chain was started with a Databricks Sandbox credential (a delegated
  run_by with auth/pat); every attempt fails and retries never help.

This module classifies attempts and launch identities so the gate, the verdict and the monitor can
report these cases instead of "session wrote no status file". Plain Python, no Spark or dbutils.
"""

PLATFORM_ERROR_TEXT = "genie code ran into an unexpected problem"
# Failed attempts in the evidence lasted 53-60 s (one 87 s); successful ones 57 s and longer, so the
# band is only one of the conditions, never the only one.
MAX_PLATFORM_SECONDS = 120
_FAILED_STATES = {"INTERNAL_ERROR", "FAILED"}


def _seconds(task_run: dict):
    """Attempt duration in seconds from execution_duration, run_duration or end-start (ms)."""
    tr = task_run or {}
    for key in ("execution_duration", "run_duration"):
        if tr.get(key):
            return int(tr[key]) / 1000.0
    start, end = tr.get("start_time"), tr.get("end_time")
    if start and end:
        return (int(end) - int(start)) / 1000.0
    return None


def _state(task_run: dict):
    st = (task_run or {}).get("state") or {}
    status = (task_run or {}).get("status") or {}
    term = status.get("termination_details") or {}
    life = st.get("life_cycle_state") or status.get("state")
    result = st.get("result_state")
    message = " ".join(str(x) for x in (st.get("state_message"), term.get("message")) if x)
    code = term.get("code")
    return life, result, message, code


def has_conversation(output) -> bool:
    g = ((output or {}).get("genie_task_output") or {})
    return bool(g.get("conversation_id"))


def is_platform_start_failure(task_run: dict, output: dict | None = None,
                              max_seconds: float = MAX_PLATFORM_SECONDS) -> bool:
    """True for a Genie Code attempt with the platform start-failure signature.

    task_run: the attempt's entry from runs/get (tasks[]) or runs/get of the task run.
    output: its runs/get-output, when read; a conversation id there means the agent did produce a
    conversation, so this is not the signature. Requires: an INTERNAL_ERROR life-cycle state, result
    or termination code, or a failed result with the platform message; duration at most max_seconds
    when known.
    """
    life, result, message, code = _state(task_run)
    msg = message.lower()
    failed = (life == "INTERNAL_ERROR" or result == "INTERNAL_ERROR" or code == "INTERNAL_ERROR"
              or (result in _FAILED_STATES and PLATFORM_ERROR_TEXT in msg))
    if not failed:
        return False
    secs = _seconds(task_run)
    if secs is not None and secs > max_seconds:
        return False
    if output is not None and has_conversation(output):
        return False
    return True


def attempts_summary(attempts) -> dict:
    """Summary of one task's attempts: [(task_run, output_or_None)] in attempt order.

    Returns {"attempts", "platform_failures", "all_platform", "first_attempt_failed", "recovered"}.
    all_platform: every attempt has the signature (nothing succeeded). recovered: an earlier attempt
    had the signature and the last attempt succeeded.
    """
    rows = list(attempts or [])
    flags = [is_platform_start_failure(tr, out) for tr, out in rows]
    last_ok = bool(rows) and _state(rows[-1][0])[1] == "SUCCESS"
    return {
        "attempts": len(rows),
        "platform_failures": sum(flags),
        "all_platform": bool(rows) and all(flags),
        "first_attempt_failed": bool(flags) and flags[0],
        "recovered": any(flags[:-1]) and last_ok,
    }


def classify_origin(email=None, run_by=None, user_agent=None) -> str:
    """Launcher class of a run chain's origin event from its audit row.

    owner: run_by equals the user (browser session, interactive Genie Code, a notebook runtime);
    scheduler: the System-User (cron, file arrival, table update);
    service_principal: OAuth machine-to-machine;
    genie_code_agent: auth/runtime with a delegated run_by (a Genie Code job task's agent calling the
        SDK in its own session); clean: its run_now and repair_run start Genie Code tasks normally
        (spikes S1 and S11, 2026-12-25..28);
    sandbox_origin: auth/pat with a delegated run_by that is not the user (Databricks Sandbox);
        a chain it starts fails every Genie Code attempt;
    unknown: anything else.
    """
    ua = str(user_agent or "").lower()
    rb, em = (str(run_by or "").strip(), str(email or "").strip())
    if rb.lower() == "system-user" or em.lower() == "system-user":
        return "scheduler"
    if "auth/oauth-m2m" in ua:
        return "service_principal"
    delegated = bool(rb) and rb.lower() != em.lower()
    if "auth/pat" in ua and delegated:
        return "sandbox_origin"
    if "auth/runtime" in ua and delegated:
        return "genie_code_agent"
    if rb and em and rb.lower() == em.lower():
        return "owner"
    return "unknown"


def platform_problem(subject: str, summary: dict, origin: str | None = None) -> str:
    """Problem text for a session or task whose Genie Code attempts all hit the signature."""
    n = summary.get("attempts", 0)
    if origin == "sandbox_origin":
        return (f"{subject} could not run: all {n} Genie Code attempt(s) ended INTERNAL_ERROR in about a "
                f"minute with no conversation, and the run chain started with a Databricks Sandbox "
                f"credential (sandbox_origin). Retries and repairs will fail the same way: start the build "
                f"from the UI, interactive Genie Code, a schedule or a service principal")
    return (f"{subject} could not start: all {n} Genie Code attempt(s) ended INTERNAL_ERROR in about a "
            f"minute with no conversation (platform_unavailable). Not caused by the session's work; "
            f"run one smoke run, and when it passes repair from the wave's sync task")
