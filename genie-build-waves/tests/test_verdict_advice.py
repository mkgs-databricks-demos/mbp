"""Verdict repair advice names w<w>_sync only when the run has a sync task (L5P P2 finding)."""

from gate_helpers import build_verdict, verdict_message


def _v(states):
    return build_verdict(["1"], states, {"1": {"status": "fail", "problems": ["session 02 blocked"]}},
                         session_statuses={"1": {"02": "blocked"}}, session_jobs=True)


def test_workspace_mode_advice_has_no_sync():
    msg = verdict_message(_v({"w1_gate": "SUCCESS"}))
    assert "repair from w1_sessions with rerun_dependent_tasks" in msg and "w1_sync" not in msg


def test_git_mode_advice_mentions_sync():
    msg = verdict_message(_v({"w1_sync": "SUCCESS", "w1_gate": "SUCCESS"}))
    assert "w1_sync (a fix pushed to the branch) or w1_sessions" in msg
