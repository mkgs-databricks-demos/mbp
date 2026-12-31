"""C3 tick_check rules (L200-01 3.3)."""

from datetime import datetime, timedelta, timezone

import pytest

from tick_state import TargetMismatch, changes, cursor_for, decide, heartbeat, signature

NOW = datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc)
P = {"level": "4", "reason": "wave_end", "build_job_id": "7", "build_root": "/b"}


def run(states, life="RUNNING", result=None, repairs=0, rid=100):
    return {"run_id": rid, "job_id": 7, "state": {"life_cycle_state": life, "result_state": result},
            "repair_history": [{"type": "ORIGINAL"}] + [{"type": "REPAIR"}] * repairs,
            "tasks": [{"task_key": k, "attempt_number": a, "state": {"life_cycle_state": lc, "result_state": rs}}
                      for k, lc, rs, a in states]}


R1 = run([("w1_sync", "TERMINATED", "SUCCESS", 0), ("w1_sessions", "RUNNING", None, 0)])
R2 = run([("w1_sync", "TERMINATED", "SUCCESS", 0), ("w1_sessions", "TERMINATED", "FAILED", 0)])


def journal(r=None, head="a" * 40, **extra):
    j = {"monitor": {"build_job_id": "7", "build_root": "/b", "started_at": "2026-12-29T10:00:00Z"},
         "cursor": {}, "escalations": []}
    if r is not None:
        d = decide(P, None, r, branch_head=head, now=NOW)
        j["cursor"] = cursor_for(r, d, head)
    j.update(extra)
    return j


def test_rule1_off_and_not_started():
    assert decide({**P, "level": "0"}, journal(), R1, now=NOW)["needs_agent"] is False
    d = decide({**P, "reason": "schedule"}, None, R1, now=NOW)
    assert d["needs_agent"] is False and "not started" in d["reason"]


def test_first_tick_and_no_change():
    assert decide(P, None, R1, branch_head="a" * 40, now=NOW)["reason"] == "first tick"
    d = decide(P, journal(R1), R1, branch_head="a" * 40, now=NOW)
    assert d["needs_agent"] is False and d["reason"] == "no change"


def test_state_change_and_branch_head_wake_the_agent():
    d = decide(P, journal(R1), R2, branch_head="a" * 40, now=NOW)
    assert d["needs_agent"] and d["reason"] == "state changed"
    assert any("w1_sessions attempt 0: TERMINATED FAILED" in c for c in d["changes"])
    d = decide(P, journal(R1), R1, branch_head="b" * 40, now=NOW)
    assert d["needs_agent"] and any("build branch head" in c for c in d["changes"])


def test_retry_and_repair_change_the_signature():
    retry = run([("w1_sync", "TERMINATED", "SUCCESS", 0), ("w1_sessions", "RUNNING", None, 0),
                 ("w1_sessions", "RUNNING", None, 1)])
    assert signature(retry, None, "a") != signature(R1, None, "a")
    repaired = run([("w1_sync", "TERMINATED", "SUCCESS", 0), ("w1_sessions", "RUNNING", None, 0)], repairs=1)
    d = decide(P, journal(R1), repaired, branch_head="a" * 40, now=NOW)
    assert d["needs_agent"] and any("repair count 0 -> 1" in c for c in d["changes"])


def test_unknown_branch_head_is_noted_and_stable():
    j = journal(R1, head="unknown")
    d = decide(P, j, R1, branch_head="unknown", now=NOW)
    assert d["needs_agent"] is False and any("branch head unknown" in n for n in d["notes"])


def test_rule2_target_mismatch():
    with pytest.raises(TargetMismatch):
        decide({**P, "build_job_id": "8"}, journal(R1), R1, now=NOW)
    with pytest.raises(TargetMismatch):
        decide({**P, "build_root": "/other"}, journal(R1), R1, now=NOW)


def test_rule3_blackout():
    d = decide(P, journal(R1), R2, blackout={"name": "release freeze"}, now=NOW)
    assert d["needs_agent"] is False and "blackout" in d["reason"]


def test_rule6_open_escalation_waits_for_answer_or_reminder():
    esc = {"id": "e-0001", "opened_at": "2026-12-29T11:00:00Z"}
    j = journal(R1, escalations=[esc])
    d = decide(P, j, R2, branch_head="a" * 40, now=NOW)
    assert d["needs_agent"] is False and "e-0001" in d["reason"]
    assert decide(P, j, R2, branch_head="a" * 40, owner_answer=True, now=NOW)["reason"] == "owner answer"
    late = NOW + timedelta(hours=12)
    assert decide(P, j, R2, branch_head="a" * 40, now=late)["reason"] == "reminder due"


def test_rule8_pause_after_final_report_and_idle():
    done = run([("build_verdict", "TERMINATED", "SUCCESS", 0)], life="TERMINATED", result="SUCCESS")
    j = journal(R1, final_report={"run_id": "100", "verdict": "BUILD_PASSED",
                                  "sig": signature(done, None, "a" * 40)})
    d = decide(P, j, done, branch_head="a" * 40, now=NOW)
    assert d["pause"] and d["needs_agent"] is False
    legacy = journal(R1, final_report={"run_id": "100", "verdict": "BUILD_PASSED"})  # no signature
    assert decide(P, legacy, done, branch_head="a" * 40, now=NOW)["pause"] is False
    idle = decide(P, journal(), None, now=NOW + timedelta(days=2))
    assert idle["pause"] and idle["needs_agent"] is False


def test_run_end_is_a_change_and_heartbeat_shape():
    done = run([("w1_sync", "TERMINATED", "SUCCESS", 0), ("w1_sessions", "TERMINATED", "FAILED", 0)],
               life="TERMINATED", result="FAILED")
    d = decide(P, journal(R1), done, branch_head="a" * 40, now=NOW)
    assert any("ended FAILED" in c for c in d["changes"])
    hb = heartbeat(d, 555, "a" * 40, now=NOW)
    assert set(hb) == {"at", "tick_run_id", "reason", "sig", "branch_head", "needs_agent", "pause",
                       "changes_count", "changes", "notes"} and hb["at"] == "2026-12-29T12:00:00Z"
    assert hb["changes"] == d["changes"] and hb["changes_count"] == len(d["changes"])  # MC1 finding F2


def test_changes_cap():
    many = run([(f"t{i}", "TERMINATED", "SUCCESS", 0) for i in range(80)])
    assert len(changes({}, many, "a" * 40)) == 50


def test_no_pause_while_an_escalation_is_open_or_after_a_repair():
    # MC2 findings: a final report for a failed run must not pause the schedule while the owner has
    # not answered, nor once a repair re-opened the same run id.
    done = run([("w1_sessions", "TERMINATED", "FAILED", 0)], life="TERMINATED", result="FAILED")
    sig = signature(done, None, "a" * 40)
    j = journal(R1, final_report={"run_id": "100", "verdict": "BUILD_FAILED", "sig": sig},
                escalations=[{"id": "e-0001", "opened_at": "2026-12-29T11:30:00Z"}])
    assert decide(P, j, done, branch_head="a" * 40, now=NOW)["pause"] is False
    j["escalations"][0]["closed_at"] = "2026-12-29T11:50:00Z"
    assert decide(P, j, done, branch_head="a" * 40, now=NOW)["pause"] is True
    repaired = run([("w1_sessions", "TERMINATED", "FAILED", 0), ("w1_sessions", "TERMINATED", "SUCCESS", 1)],
                   life="TERMINATED", result="SUCCESS", repairs=1)
    d = decide(P, j, repaired, branch_head="a" * 40, now=NOW)
    assert d["pause"] is False and d["needs_agent"] is True


def test_signature_inputs_without_git(tmp_path):
    from tick_state import signature_inputs
    (tmp_path / ".s").mkdir()
    (tmp_path / ".s" / "build_ledger.json").write_text('{"generated_at": "t1"}')
    assert signature_inputs(str(tmp_path), {"status_dir": ".s", "workflow": {"mode": "workspace"}}) == ("t1", "unknown")
    assert signature_inputs(str(tmp_path / "none"), {"status_dir": ".s", "branch": "b", "workflow": {"mode": "git"}})[0] is None


def test_no_run_is_a_first_tick_only_once():
    # MC4 F2: after an agent tick with no run, the next scheduled tick must not start the agent again.
    j = {"monitor": {}, "cursor": {"last_tick_run_id": "934"}, "actions": [{"id": "a-0001", "kind": "post"}]}
    d = decide({**P, "reason": "schedule"}, j, None, now=NOW)
    assert d["needs_agent"] is False and d["reason"] != "first tick"
    assert decide({**P, "reason": "owner"}, j, None, now=NOW)["needs_agent"] is True
