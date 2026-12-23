"""Reading a session through its session job run (item 7 / P1, failing-iterations plan phase 4, D4).

Payloads are recorded from spike S2 (2026-12-20, real Genie Code tasks): build run 1019879852432938
of the scratch parent job, session s2e. Its iteration 733277600840076 is a Run Job task whose
session job run 343296108500239 has `session` (conversation 159535215547299, wrote fail) and three
`status_check` attempts: original and automatic retry failed, the repair attempt re-ran the session
through the session-only job (run 556980100092878, conversation 159535215547304, wrote pass).
Trimmed to the fields the readers use; values are as returned.
"""

import copy
import json
import os

import session_status as ss
import waves_manifest as wm

ITERATION_OUTPUT = {
    "metadata": {"job_id": 623236625503478, "run_id": 733277600840076, "run_name": "w_sessions_session iteration #1",
                 "parent_run_id": 815901734006894, "job_run_id": 1019879852432938,
                 "tasks": [{"run_id": 733277600840076, "task_key": "w_sessions_session_iteration_1",
                            "run_job_task": {"job_id": 271609560370308}, "attempt_number": 1}]},
    "error": "Please refer to the logs for this run on the triggered run details page.",
    "run_job_output": {"run_id": 343296108500239},
}


def _state(r):
    return {"life_cycle_state": "TERMINATED", "result_state": r}


CHILD_RUN = {
    "job_id": 271609560370308, "run_id": 343296108500239,
    "job_parameters": [{"name": "session_id", "default": "", "value": "s2e"},
                       {"name": "parent_run_id", "default": "", "value": "1019879852432938"}],
    "tasks": [
        {"task_key": "status_check", "run_id": 356875328803949, "attempt_number": 0, "start_time": 1797742638119,
         "state": _state("FAILED")},
        {"task_key": "status_check", "run_id": 874210265003911, "attempt_number": 1, "start_time": 1797742654248,
         "state": _state("FAILED")},
        {"task_key": "status_check", "run_id": 682209889935435, "attempt_number": 2, "start_time": 1797742697172,
         "state": _state("SUCCESS")},
        {"task_key": "session", "run_id": 267081876069378, "attempt_number": 0, "start_time": 1797742579463,
         "state": _state("SUCCESS")},
    ],
}

_FAILED_LOG = ('{"session_id": "s2e", "task_run_id": 356875328803949, "in_repair": false, "history": '
               '[["ORIGINAL", null, [356875328803949, 267081876069378]]], "status": "fail", "session_runs": null}')
FAILED_CHECK_OUTPUT = {
    "notebook_output": {},
    "error": "RuntimeError: session s2e: status 'fail' -> iteration fails | " + _FAILED_LOG
             + "\n[Trace ID: 00-9bcbf9b0abf041a88e742fe7a190425e-b1ae567915673f08-00]",
    "error_trace": "\x1b[31mRuntimeError\x1b[39m: session s2e: status 'fail' -> iteration fails | " + _FAILED_LOG,
}
REPAIR_CHECK_OUTPUT = {"notebook_output": {"result": (
    '{"session_id": "s2e", "task_run_id": 682209889935435, "in_repair": true, "history": '
    '[["ORIGINAL", null, [356875328803949, 267081876069378]], ["REPAIR", 78229068089982, [682209889935435]]], '
    '"session_rerun": {"run_id": 556980100092878, "result": "SUCCESS", "seconds": 59.0}, '
    '"status": "pass", "session_runs": null}'), "truncated": False}}
SESSION_OUTPUT = {"genie_task_output": {"conversation_id": "159535215547299", "agent_output": {
    "response": "s2_ok session_id=s2e status=fail nonce=n7c41e", "truncated": False}}}
RERUN_RUN = {"job_id": 793145987563031, "run_id": 556980100092878, "tasks": [
    {"task_key": "session", "run_id": 47756140756011, "attempt_number": 0, "start_time": 1797742704981,
     "state": _state("SUCCESS")}]}
RERUN_OUTPUT = {"genie_task_output": {"conversation_id": "159535215547304", "agent_output": {
    "response": "s2_ok session_id=s2e status=pass nonce=rerun-via-session-only-job", "truncated": False}}}


class FakeApi:
    """runs/get and runs/get-output by run id; a missing id raises like an API error."""

    def __init__(self, runs=None, outputs=None):
        self.runs = {343296108500239: CHILD_RUN, 556980100092878: RERUN_RUN, **(runs or {})}
        self.outputs = {356875328803949: FAILED_CHECK_OUTPUT, 874210265003911: FAILED_CHECK_OUTPUT,
                        682209889935435: REPAIR_CHECK_OUTPUT, 267081876069378: SESSION_OUTPUT,
                        47756140756011: RERUN_OUTPUT, **(outputs or {})}
        self.calls = []

    def get_run(self, run_id):
        self.calls.append(("get", run_id))
        if self.runs.get(run_id) is None:
            raise RuntimeError(f"RESOURCE_DOES_NOT_EXIST {run_id}")
        return copy.deepcopy(self.runs[run_id])

    def get_run_output(self, run_id):
        self.calls.append(("output", run_id))
        if self.outputs.get(run_id) is None:
            raise RuntimeError(f"RESOURCE_DOES_NOT_EXIST {run_id}")
        return copy.deepcopy(self.outputs[run_id])


def _read(api, output=ITERATION_OUTPUT):
    return ss.iteration_session(output, api.get_run, api.get_run_output)


def test_default_task_keys_are_the_session_job_keys():
    assert wm.SESSION_TASK_KEY == "session" and wm.SESSION_CHECK_TASK_KEY == "status_check"


def test_repaired_iteration_reads_the_session_only_rerun():
    info, warnings = _read(FakeApi())
    assert warnings == []
    assert info == {"conversation_id": "159535215547304",
                    "response": "s2_ok session_id=s2e status=pass nonce=rerun-via-session-only-job",
                    "child_run_id": 343296108500239, "session_run_id": 556980100092878}


def test_unrepaired_iteration_reads_the_child_session_task():
    child = copy.deepcopy(CHILD_RUN)
    child["tasks"] = [t for t in child["tasks"] if t["run_id"] != 682209889935435]  # before the repair
    info, warnings = _read(FakeApi(runs={343296108500239: child}))
    assert warnings == []
    assert info == {"conversation_id": "159535215547299",
                    "response": "s2_ok session_id=s2e status=fail nonce=n7c41e",
                    "child_run_id": 343296108500239, "session_run_id": 267081876069378}


def test_retry_after_a_repair_keeps_the_rerun():
    """A check_only attempt after the repair attempt (automatic retry) does not hide the re-run."""
    child = copy.deepcopy(CHILD_RUN)
    child["tasks"].append({"task_key": "status_check", "run_id": 1, "attempt_number": 3,
                           "start_time": 1797742800000, "state": _state("SUCCESS")})
    api = FakeApi(runs={343296108500239: child},
                  outputs={1: {"notebook_output": {"result": json.dumps({"session_id": "s2e", "status": "pass"})}}})
    info, _ = _read(api)
    assert info["session_run_id"] == 556980100092878 and info["conversation_id"] == "159535215547304"


def test_second_repair_wins_over_the_first():
    """Two repairs each re-ran the session: the later re-run (higher check attempt) is the conversation."""
    child = copy.deepcopy(CHILD_RUN)
    child["tasks"].append({"task_key": "status_check", "run_id": 3, "attempt_number": 3,
                           "start_time": 1797743000000, "state": _state("SUCCESS")})
    log = json.loads(REPAIR_CHECK_OUTPUT["notebook_output"]["result"])
    log["session_rerun"] = {"run_id": 4, "result": "SUCCESS", "conversation_id": "second-repair"}
    api = FakeApi(runs={343296108500239: child,
                        4: {"run_id": 4, "tasks": [{"task_key": "session", "run_id": 5, "attempt_number": 0}]}},
                  outputs={3: {"notebook_output": {"result": json.dumps(log)}},
                           5: {"genie_task_output": {"conversation_id": "second-repair",
                                                     "agent_output": {"response": "done"}}}})
    info, warnings = _read(api)
    assert warnings == []
    assert info == {"conversation_id": "second-repair", "response": "done",
                    "child_run_id": 343296108500239, "session_run_id": 4}


def test_rerun_conversation_from_the_driver_log_when_the_rerun_is_unreadable():
    """The current driver records session_rerun.conversation_id; it is used if the re-run cannot be read."""
    log = json.loads(REPAIR_CHECK_OUTPUT["notebook_output"]["result"])
    log["session_rerun"]["conversation_id"] = "conv-from-log"
    api = FakeApi(runs={556980100092878: None},
                  outputs={682209889935435: {"notebook_output": {"result": json.dumps(log)}}})
    info, warnings = _read(api)
    assert info["conversation_id"] == "conv-from-log" and info["session_run_id"] == 556980100092878
    assert info["response"] is None
    assert len(warnings) == 1 and "re-run 556980100092878 unreadable" in warnings[0]


def test_inline_runner_iteration_is_read_as_before():
    out = {"metadata": {"run_id": 11, "run_name": "w1_session iteration #0"}, **SESSION_OUTPUT}
    api = FakeApi()
    info, warnings = _read(api, out)
    assert warnings == [] and api.calls == []
    assert info == {"conversation_id": "159535215547299",
                    "response": "s2_ok session_id=s2e status=fail nonce=n7c41e",
                    "child_run_id": None, "session_run_id": 11}


def test_unreadable_child_run_is_a_warning():
    info, warnings = _read(FakeApi(runs={343296108500239: None}))
    assert info == {"conversation_id": None, "response": None, "child_run_id": 343296108500239,
                    "session_run_id": None}
    assert len(warnings) == 1 and "session job run 343296108500239 unreadable" in warnings[0]


def test_unreadable_check_output_is_a_warning_and_the_session_task_is_used():
    child = copy.deepcopy(CHILD_RUN)
    child["tasks"] = [t for t in child["tasks"] if t["run_id"] in (356875328803949, 267081876069378)]
    info, warnings = _read(FakeApi(runs={343296108500239: child}, outputs={356875328803949: None}))
    assert info["conversation_id"] == "159535215547299" and info["session_run_id"] == 267081876069378
    assert len(warnings) == 1 and "status_check run 356875328803949" in warnings[0]


def test_session_retries_use_the_latest_attempt():
    child = copy.deepcopy(CHILD_RUN)
    child["tasks"] = [t for t in child["tasks"] if t["task_key"] == "session"] + [
        {"task_key": "session", "run_id": 2, "attempt_number": 1, "start_time": 1797742600000,
         "state": _state("SUCCESS")}]
    api = FakeApi(runs={343296108500239: child},
                  outputs={2: {"genie_task_output": {"conversation_id": "retry-conv", "agent_output": {}}}})
    info, warnings = _read(api)
    assert warnings == [] and info["conversation_id"] == "retry-conv" and info["session_run_id"] == 2


def test_driver_log_parses_exit_value_and_failed_check():
    assert ss.driver_log(REPAIR_CHECK_OUTPUT)["session_rerun"]["run_id"] == 556980100092878
    failed = ss.driver_log(FAILED_CHECK_OUTPUT)
    assert failed["status"] == "fail" and failed["task_run_id"] == 356875328803949
    trace_only = {"notebook_output": {}, "error_trace": FAILED_CHECK_OUTPUT["error_trace"]}
    assert ss.driver_log(trace_only)["in_repair"] is False
    for bad in ({}, None, {"notebook_output": {"result": "not json"}}, {"notebook_output": {"result": "[1]"}},
                {"error": 'x | {"session_id": broken'}, {"error": "plain error"}):
        assert ss.driver_log(bad) is None


def test_gate_reads_iterations_through_iteration_session():
    """The gate uses the shared reader and records the child run links per session."""
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "src", "notebooks", "wave_gate_check.ipynb")
    with open(path) as f:
        src = "".join("".join(c["source"]) for c in json.load(f)["cells"])
    assert "iteration_session(out," in src
    assert '"child_run_id": it.get("child_run_id")' in src and '"session_run_id": it.get("session_run_id")' in src
    assert 'out.get("genie_task_output")' not in src
