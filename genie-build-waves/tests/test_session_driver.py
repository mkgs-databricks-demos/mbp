"""Session job driver (backlog item 7 / P1, plan A2): iteration rule and repair detection."""

import json
import os
from types import SimpleNamespace

import pytest

import session_status as ss

# Recorded from spike S2 (2026-12-20), child run 343296108500239 (session s2e): runs/get with
# include_history=true. Task runs: status_check 356875328803949 (attempt 0, original),
# 874210265003911 (attempt 1, serverless automatic retry), 682209889935435 (attempt 2, repair);
# session 267081876069378 (attempt 0).
S2_HISTORY = [
    {"type": "ORIGINAL", "id": None, "task_run_ids": [356875328803949, 267081876069378]},
    {"type": "REPAIR", "id": 78229068089982, "task_run_ids": [682209889935435]},
]
ORIGINAL, AUTO_RETRY, REPAIR = 356875328803949, 874210265003911, 682209889935435


@pytest.mark.parametrize("value,fails", [
    ("pass", False), ("fail", True), ("error", True), ("blocked", True),
    ("in_progress", False), (None, False), ("done", False),
])
def test_iteration_verdict_per_status(value, fails):
    v = ss.iteration_verdict({"status": value})
    assert v["fail"] is fails and v["status"] == value


def test_every_blocked_cause_fails_the_iteration():
    # Owner decision Q1 (2026-12-20): not only unowned_path.
    for on in ("manual_prereq", "unowned_path", "request", "external_fix", None):
        v = ss.iteration_verdict({"status": "blocked", "blocked_on": on, "blocking": "needs X"})
        assert v["fail"] and "needs X" in v["reason"]
        assert (f"on {on}" in v["reason"]) is bool(on)


@pytest.mark.parametrize("problem", ["missing", "unreadable"])
def test_missing_or_unreadable_is_left_to_continuation(problem):
    v = ss.iteration_verdict(None, problem)
    assert not v["fail"] and problem in v["reason"] and "continuation" in v["reason"]


def test_non_dict_status_does_not_fail():
    assert not ss.iteration_verdict(["pass"])["fail"]


def test_fail_statuses_are_final_statuses_but_pass():
    assert ss.ITERATION_FAIL_STATUSES == ss.FINAL_STATUSES - {"pass"}


def test_verdict_from_status_file(tmp_path):
    p = tmp_path / "07.json"
    p.write_text(json.dumps({"status": "blocked", "blocked_on": "unowned_path"}))
    st, problem = ss.read_status_file(str(p))
    assert ss.iteration_verdict(st, problem)["fail"]
    st, problem = ss.read_status_file(str(tmp_path / "nope.json"))
    assert not ss.iteration_verdict(st, problem)["fail"]


def test_repair_detection_on_recorded_history():
    assert ss.driver_action(S2_HISTORY, ORIGINAL) == "check_only"
    assert ss.driver_action(S2_HISTORY, AUTO_RETRY) == "check_only"  # not in any REPAIR entry
    assert ss.driver_action(S2_HISTORY, REPAIR) == "rerun_session"
    assert ss.driver_action(S2_HISTORY, str(REPAIR)) == "rerun_session"  # widget values are strings


def test_automatic_retry_of_a_repair_attempt_only_checks():
    # A failed repair attempt retried automatically must not start a second session.
    assert not ss.in_repair_attempt(S2_HISTORY, 999)


def test_repair_detection_with_sdk_objects():
    hist = [SimpleNamespace(type=SimpleNamespace(value=h["type"]), task_run_ids=h["task_run_ids"]) for h in S2_HISTORY]
    assert ss.in_repair_attempt(hist, REPAIR) and not ss.in_repair_attempt(hist, ORIGINAL)


@pytest.mark.parametrize("history,task", [(None, REPAIR), ([], REPAIR), (S2_HISTORY, ""), (S2_HISTORY, None),
                                          ([{"type": "REPAIR"}], REPAIR)])
def test_repair_detection_degrades_to_check_only(history, task):
    assert ss.driver_action(history, task) == "check_only"


def test_driver_notebook_uses_the_shared_rule():
    """The driver notebook decides with session_status, not its own copy of the rule."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "src", "notebooks", "session_status_check.ipynb")) as f:
        src = "".join("".join(c["source"]) for c in json.load(f)["cells"])
    for name in ("iteration_verdict", "driver_action", "read_status_file"):
        assert name in src
    assert "include_history=True" in src and "run_now(" in src  # jobs_api helpers
