"""C3 tick_check rules (design L200-01 3.3, schemas L300-02 sections 1-2). Pure: data in, decision out.

tick_check (the notebook) reads the journal, the followed build run, the build ledger and the remote
branch head, calls decide(), writes only the heartbeat (monitor/last_check.json) and sets the task
values needs_agent, pause, reason and changes. It never acts.
"""

import hashlib
import json
from datetime import datetime, timedelta, timezone

MAX_CHANGES = 50
TERMINAL = {"TERMINATED", "SKIPPED", "INTERNAL_ERROR"}
IDLE_PAUSE_HOURS = 24


class TargetMismatch(Exception):
    """Rule 2: the tick is pointed at another job or build root than the journal's (TICK_TARGET_MISMATCH)."""


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse(ts):
    if not ts:
        return None
    try:
        return datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
    except ValueError:
        return None


def ledger_updated_at(build_root: str, manifest: dict):
    """The build ledger's generated_at (signature input), or None."""
    import os
    path = os.path.join(build_root, manifest["status_dir"], "build_ledger.json")
    try:
        with open(path) as f:
            return json.load(f).get("generated_at")
    except (OSError, ValueError):
        return None


def remote_branch_head(build_root: str, manifest: dict, branch: str = "") -> str:
    """The build branch's remote head SHA (signature input), or "unknown" (no Git workflow, ls-remote failed)."""
    import subprocess
    mode = (manifest.get("workflow") or {}).get("mode") or "git"
    branch = branch or manifest.get("branch") or ""
    if mode not in ("git", "hybrid") or not branch:
        return "unknown"
    try:
        r = subprocess.run(["git", "-C", build_root, "ls-remote", "origin", f"refs/heads/{branch}"],
                           capture_output=True, text=True, timeout=60)
        if r.returncode == 0 and r.stdout.split():
            return r.stdout.split()[0]
    except Exception:
        pass
    return "unknown"


def signature_inputs(build_root: str, manifest: dict, branch: str = "") -> tuple:
    """(ledger_updated_at, branch_head) exactly as tick_check reads them. C14's end_tick uses the same
    function, so the cursor and final report it writes compare equal to the next tick's signature (MC2 F10)."""
    return ledger_updated_at(build_root, manifest), remote_branch_head(build_root, manifest, branch)


def task_states(run: dict) -> list:
    """Sorted [task_key, life_cycle_state, result_state] for every task attempt of a runs/get payload."""
    out = []
    for t in (run or {}).get("tasks") or []:
        st = t.get("state") or {}
        status = t.get("status") or {}
        out.append([str(t.get("task_key")), str(st.get("life_cycle_state") or status.get("state") or ""),
                    str(st.get("result_state") or ((status.get("termination_details") or {}).get("code")) or ""),
                    int(t.get("attempt_number") or 0)])
    return sorted(out)


def repair_count(run: dict) -> int:
    return sum(1 for h in (run or {}).get("repair_history") or [] if h.get("type") == "REPAIR")


def signature(run: dict, ledger_updated_at, branch_head) -> str:
    """SHA-256 over [run_id, repair_count, task states, ledger.updated_at, branch_head] (L300-02 section 2).

    An unknown branch head is hashed as "unknown", so a failed ls-remote never changes the signature on
    its own once it has been seen as unknown.
    """
    payload = [str((run or {}).get("run_id") or ""), repair_count(run), task_states(run),
               str(ledger_updated_at or ""), str(branch_head or "unknown")]
    return hashlib.sha256(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def changes(prev: dict, run: dict, branch_head) -> list:
    """Human-readable changes since the journal cursor (at most MAX_CHANGES)."""
    prev = prev or {}
    out = []
    rid = str((run or {}).get("run_id") or "")
    if rid and rid != str(prev.get("run_id") or ""):
        out.append(f"run {rid} is new to the monitor")
    rc = repair_count(run)
    if rc != int(prev.get("repair_count") or 0) and rid == str(prev.get("run_id") or ""):
        out.append(f"repair count {prev.get('repair_count') or 0} -> {rc}")
    old = {(k, a): (lc, rs) for k, lc, rs, a in prev.get("task_states") or []}
    for k, lc, rs, a in task_states(run):
        if old.get((k, a)) != (lc, rs):
            out.append(f"{k} attempt {a}: {lc} {rs}".strip())
    if branch_head and branch_head != "unknown" and branch_head != prev.get("branch_head"):
        out.append(f"build branch head {str(prev.get('branch_head') or 'none')[:12]} -> {branch_head[:12]}")
    life = ((run or {}).get("state") or {}).get("life_cycle_state") or ((run or {}).get("status") or {}).get("state")
    if life in TERMINAL and (prev.get("run_life") not in TERMINAL or rid != str(prev.get("run_id") or "")):
        out.append(f"run {rid} ended {((run or {}).get('state') or {}).get('result_state') or life}")
    return out[:MAX_CHANGES]


def pending_answer(journal: dict):
    """An escalation the owner answered (monitor_ctl.py answer) that no tick has acted on yet."""
    for e in reversed((journal or {}).get("escalations") or []):
        if e.get("answered_at") and not e.get("closed_at"):
            return e
    return None


def open_escalation(journal: dict):
    for e in reversed((journal or {}).get("escalations") or []):
        if not e.get("closed_at") and not e.get("answered_at"):
            return e
    return None


def decide(params: dict, journal, run, *, ledger_updated_at=None, branch_head=None, owner_answer=False,
           blackout=None, now=None, max_wait_hours=24) -> dict:
    """{needs_agent, pause, reason, changes, sig, notes} for one tick (rules 1-8 of L200-01 3.3).

    params: the monitor job parameters (level, reason, build_job_id, build_root, build_run_id).
    journal: the parsed journal, or None when there is none yet. run: runs/get of the followed run
    (include_history), or None when no build run exists. blackout: protection.active_blackout(...)
    result or None. owner_answer: a new owner message was found in a channel (rule 5).
    Raises TargetMismatch for rule 2.
    """
    now = now or datetime.now(timezone.utc)
    notes = []
    pa = pending_answer(journal)
    last_tick = _parse(((journal or {}).get("cursor") or {}).get("last_tick_at"))
    if pa and (last_tick is None or (_parse(pa.get("answered_at")) or now) > last_tick):
        # Recorded by monitor_ctl.py answer (until owner channels, L200-06). Only an answer no agent tick
        # has seen yet wakes the agent; one it left open on purpose does not wake every tick (MC2 F6).
        owner_answer = True
    level = int(str((params or {}).get("level") or "0") or 0)
    reason = (params or {}).get("reason") or "schedule"
    sig = signature(run, ledger_updated_at, branch_head) if run else None
    base = {"needs_agent": False, "pause": False, "reason": reason, "changes": [], "sig": sig, "notes": notes}
    if branch_head in (None, "", "unknown"):
        notes.append("branch head unknown (ls-remote failed or no Git workflow)")

    # Rule 1: monitor off, or not started and nothing asked for it.
    if level <= 0:
        return {**base, "reason": "monitor off (level 0)"}
    if journal is None and reason == "schedule":
        return {**base, "reason": "monitor not started (no journal)"}

    # Rule 2: wrong target.
    mon = (journal or {}).get("monitor") or {}
    bj = str((params or {}).get("build_job_id") or "")
    if run and bj and str(run.get("job_id") or bj) != bj:
        raise TargetMismatch(f"TICK_TARGET_MISMATCH: run {run.get('run_id')} belongs to job {run.get('job_id')}, "
                             f"the monitor follows job {bj}")
    if mon.get("build_job_id") and bj and str(mon["build_job_id"]) != bj:
        raise TargetMismatch(f"TICK_TARGET_MISMATCH: journal follows job {mon['build_job_id']}, this tick {bj}")
    br = str((params or {}).get("build_root") or "")
    if mon.get("build_root") and br and mon["build_root"].rstrip("/") != br.rstrip("/"):
        raise TargetMismatch(f"TICK_TARGET_MISMATCH: journal build_root {mon['build_root']}, this tick {br}")

    # Rule 3: blackout.
    if blackout:
        return {**base, "reason": f"blackout: {blackout.get('reason') or blackout.get('name') or 'window in force'}"}

    cursor = (journal or {}).get("cursor") or {}
    # MC4 F2: once an agent tick has run (it acted or ended its tick), "no run yet" is not a first tick
    # again; the build's run_start push, a run appearing or an owner push wakes the agent instead.
    first_tick = journal is None or (not cursor.get("sig") and not cursor.get("last_tick_run_id")
                                     and not (journal or {}).get("actions"))
    ch = changes(cursor, run, branch_head) if run else []

    # Rule 8: pause when the followed run is finished and reported, or nothing ran for a day.
    life = ((run or {}).get("state") or {}).get("life_cycle_state") or ((run or {}).get("status") or {}).get("state")
    final = (journal or {}).get("final_report") or {}
    pause = False
    # The final report must be for this state of the run (a repair re-opens the same run id; MC2), and
    # nothing may be waiting for the owner: an open escalation keeps the hourly tick for its reminder.
    # A report without a signature (written before 2026-12-29) never matches: it cannot tell a repaired
    # run from the one it reported.
    reported = (str(final.get("run_id") or "") == str((run or {}).get("run_id") or "")
                and bool(final.get("sig")) and final.get("sig") == sig)
    unclosed = any(not e.get("closed_at") for e in (journal or {}).get("escalations") or [])
    if run and life in TERMINAL and reported and not unclosed:
        pause = True
    if not run:
        last = _parse(cursor.get("last_post_at")) or _parse(mon.get("started_at"))
        if last and now - last > timedelta(hours=IDLE_PAUSE_HOURS):
            pause = True

    # Rule 6: an open, unanswered escalation keeps the agent asleep until an answer or the reminder.
    esc = open_escalation(journal)
    reminder_due = False
    if esc and not owner_answer:
        opened = _parse(esc.get("opened_at"))
        reminded = esc.get("reminded_at")
        if opened and not reminded and now - opened >= timedelta(hours=max_wait_hours / 2):
            reminder_due = True
        if not reminder_due:
            return {**base, "pause": pause, "changes": ch,
                    "reason": f"escalation {esc.get('id')} open and unanswered"}

    # Rule 7.
    sig_changed = bool(sig) and sig != cursor.get("sig")
    observe = str((params or {}).get("agent_mode") or "on").strip() == "observe"
    needs = sig_changed or owner_answer or reminder_due or first_tick or reason == "owner"
    why = ("first tick" if first_tick else "owner answer" if owner_answer else "reminder due" if reminder_due
           else "owner push" if reason == "owner" and not sig_changed else "state changed" if sig_changed
           else "no change")
    if pause and not (owner_answer or reminder_due):
        needs = False
        why = "followed run finished and reported" if run else f"no build run for {IDLE_PAUSE_HOURS} h"
    if observe:  # agent_mode=observe: decide and record, never start the agent (monitor_ctl --observe)
        return {**base, "needs_agent": False, "would_run_agent": bool(needs), "pause": pause, "changes": ch,
                "reason": f"observe: {why}"}
    return {**base, "needs_agent": bool(needs), "pause": pause, "changes": ch, "reason": why}


def observe_journal(journal, last_check):
    """In observe mode C14 never runs, so nothing advances the journal cursor: tick_check keeps its own
    cursor in the heartbeat and compares against it. Returns the journal to pass to decide()."""
    if not last_check or not last_check.get("cursor"):
        return journal
    j = dict(journal or {})
    j["cursor"] = last_check["cursor"]
    return j


def heartbeat(decision: dict, tick_run_id, branch_head, now=None) -> dict:
    """monitor/last_check.json content (L300-02 section 2)."""
    now = now or datetime.now(timezone.utc)
    return {"at": _iso(now), "tick_run_id": str(tick_run_id or ""), "reason": decision.get("reason"),
            "sig": decision.get("sig"), "branch_head": branch_head or "unknown",
            "needs_agent": bool(decision.get("needs_agent")), "pause": bool(decision.get("pause")),
            "changes_count": len(decision.get("changes") or []), "changes": list(decision.get("changes") or [])[:MAX_CHANGES],
            "notes": list(decision.get("notes") or []),
            **({"would_run_agent": decision["would_run_agent"]} if "would_run_agent" in decision else {})}


def cursor_for(run: dict, decision: dict, branch_head) -> dict:
    """The cursor C14 records after a tick (so the next tick compares against this state)."""
    life = ((run or {}).get("state") or {}).get("life_cycle_state") or ((run or {}).get("status") or {}).get("state")
    return {"sig": decision.get("sig"), "run_id": str((run or {}).get("run_id") or ""),
            "repair_count": repair_count(run), "branch_head": branch_head or "unknown",
            "task_states": task_states(run), "run_life": life}
