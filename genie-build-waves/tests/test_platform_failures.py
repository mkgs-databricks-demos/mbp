import pytest

from platform_failures import (attempts_summary, classify_origin, is_platform_start_failure,
                               platform_problem)
from session_status import incomplete_sessions, session_outcome, session_problem
from gate_helpers import build_verdict, verdict_message

MSG = ("System error occurred during execution of task Agent scheduled task: Genie Code ran into an "
       "unexpected problem. Try again later")


def att(life="TERMINATED", result="FAILED", secs=55, msg=MSG, code=None):
    tr = {"state": {"life_cycle_state": life, "result_state": result, "state_message": msg},
          "start_time": 1_000_000, "end_time": 1_000_000 + int(secs * 1000)}
    if code:
        tr["status"] = {"termination_details": {"code": code}}
    return tr


def ok(secs=68):
    return {"state": {"life_cycle_state": "TERMINATED", "result_state": "SUCCESS"},
            "start_time": 1, "end_time": 1 + secs * 1000}


@pytest.mark.parametrize("tr", [att(), att(life="INTERNAL_ERROR", result=None, msg=""),
                                att(result="INTERNAL_ERROR", msg=""), att(code="INTERNAL_ERROR", msg="")])
def test_signature_variants(tr):
    assert is_platform_start_failure(tr)


def test_not_signature_when_long_or_conversation_or_other_failure():
    assert not is_platform_start_failure(att(secs=400))
    assert not is_platform_start_failure(att(), {"genie_task_output": {"conversation_id": "123"}})
    assert not is_platform_start_failure(att(msg="Task failed with exit code 1"))
    assert not is_platform_start_failure(ok())
    assert is_platform_start_failure(att(), {"genie_task_output": {}})


def test_attempts_summary():
    s = attempts_summary([(att(), None), (att(), None), (att(), None)])
    assert s == {"attempts": 3, "platform_failures": 3, "all_platform": True,
                 "first_attempt_failed": True, "recovered": False}
    r = attempts_summary([(att(), None), (ok(), {"genie_task_output": {"conversation_id": "c"}})])
    assert r["recovered"] and not r["all_platform"] and r["first_attempt_failed"]
    assert attempts_summary([])["all_platform"] is False


@pytest.mark.parametrize("email,run_by,ua,expected", [
    ("me@x.com", "bb16928a-07ec-47f0-b859-221d5361e551", "cli/1.31.0 cmd/jobs_run-now auth/pat", "sandbox_origin"),
    ("me@x.com", "me@x.com", "databricks-sdk-py/0.122.0 auth/runtime", "owner"),
    ("me@x.com", "me@x.com", "Mozilla/5.0", "owner"),
    ("72bab3e9", "72bab3e9", "cli/1.33.0 auth/oauth-m2m", "service_principal"),
    ("System-User", "System-User", "", "scheduler"),
    (None, None, None, "unknown"),
])
def test_classify_origin(email, run_by, ua, expected):
    assert classify_origin(email, run_by, ua) == expected


def test_platform_problem_texts():
    s = {"attempts": 3}
    assert "platform_unavailable" in platform_problem("session 02", s)
    assert "sandbox_origin" in platform_problem("session 02", s, origin="sandbox_origin")


def test_session_outcome_platform():
    assert session_outcome(None, None, platform=True)["outcome"] == "platform_unavailable"
    # a final status still wins
    assert session_outcome(None, {"status": "pass"}, platform=True)["outcome"] == "complete"
    assert session_outcome(None, None)["outcome"] == "missing"
    txt = session_problem("02", "platform_unavailable", None, "1")
    assert "platform_unavailable" in txt and "w1_sync" in txt and "max_repairs" in txt


def test_incomplete_sessions_platform(tmp_path):
    wave = {"sessions": [{"session_id": "01"}, {"session_id": "02"}]}
    (tmp_path / "01.json").write_text('{"status": "pass"}')
    out = incomplete_sessions(wave, str(tmp_path), platform_sessions={"02"})
    assert out == [{"session_id": "02", "title": "02", "reason": "platform_unavailable"}]
    assert incomplete_sessions(wave, str(tmp_path))[0]["reason"] == "missing"


def test_verdict_paused_platform():
    states = {"w1_gate": "SUCCESS", "w1_sync": "SUCCESS"}
    results = {"1": {"status": "fail", "problems": ["session 02 could not start"]}}
    v = build_verdict(["1"], states, results, platform_waves={"1": ["02", "w1_integrate"]})
    assert v["paused_platform"] and v["waves"][0]["platform"] == ["02", "w1_integrate"]
    m = verdict_message(v)
    assert m.startswith("BUILD_PAUSED_PLATFORM") and "w1_sync" in m and "max_repairs" in m


def test_verdict_mixed_failure_is_not_paused():
    states = {"w1_gate": "SUCCESS", "w2_gate": "SUCCESS"}
    results = {"1": {"status": "fail", "problems": ["x"]}, "2": {"status": "fail", "problems": ["y"]}}
    v = build_verdict(["1", "2"], states, results, platform_waves={"1": ["02"]})
    assert not v["paused_platform"]
    assert verdict_message(v).startswith("BUILD_FAILED")


def test_verdict_default_unchanged():
    v = build_verdict(["1"], {"w1_gate": "SUCCESS"}, {"1": {"status": "pass"}})
    assert v["paused_platform"] is False and verdict_message(v).startswith("BUILD_PASSED")
