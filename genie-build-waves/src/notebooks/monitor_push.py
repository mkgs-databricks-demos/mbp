"""C1 push hooks (design L200-01 3.2, L300-05): start one monitor tick after a wave or the run.

push_tick never raises and never fails its caller (a gate, a sync task or build_verdict): it returns
{status: pushed | skipped | error, ...}, which the caller writes into its result file. The monitor job
queues pushes (queue on, max_concurrent_runs 1; spike S8), and tick_check collapses duplicates by
signature, so a push is cheap and safe to repeat.

Launch origin: the push is a notebook task's own run_now (auth/runtime, the run's identity). It is a
clean start as long as the build run itself was started cleanly (L200-01 "Start paths must have a
clean origin").
"""

REASONS = ("schedule", "run_start", "wave_end", "verdict", "owner")


def monitor_level(job: dict):
    """The monitor job's `level` parameter default as an int (0 when missing or unreadable)."""
    for p in ((job or {}).get("settings") or {}).get("parameters") or []:
        if p.get("name") == "level":
            try:
                return int(str(p.get("default") or "0").strip() or 0)
            except ValueError:
                return 0
    return 0


def push_parameters(build_run_id, reason: str, wave=None) -> dict:
    """Job parameters of one push; only these three change per push (the rest keep their defaults)."""
    if reason not in REASONS:
        raise ValueError(f"reason must be one of {REASONS}, not {reason!r}")
    return {"build_run_id": str(build_run_id or ""), "reason": reason, "wave": "" if wave is None else str(wave)}


def push_tick(get_job, run_now, monitor_job_id, *, build_run_id, reason: str, wave=None) -> dict:
    """Start one monitor tick. get_job(job_id) -> jobs/get dict; run_now(job_id, job_parameters=...) -> dict.

    No-op ({status: skipped}) when monitor_job_id is empty (monitor not deployed) or the job's `level`
    default is 0 (monitor off). Errors are returned, never raised.
    """
    jid = str(monitor_job_id or "").strip()
    if not jid:
        return {"status": "skipped", "why": "no monitor job"}
    try:
        params = push_parameters(build_run_id, reason, wave)
        level = monitor_level(get_job(jid))
        if level <= 0:
            return {"status": "skipped", "why": "monitor level 0 (off)", "monitor_job_id": jid}
        resp = run_now(jid, job_parameters=params) or {}
        return {"status": "pushed", "monitor_job_id": jid, "run_id": resp.get("run_id"), "reason": reason,
                "wave": params["wave"], "level": level}
    except Exception as e:  # never fail the caller
        return {"status": "error", "monitor_job_id": jid, "error": f"{type(e).__name__}: {str(e)[:300]}"}
