"""monitor_ctl (L200-01 3.6) and tick_check observe mode."""

import importlib.util
import os
from datetime import datetime, timezone

import pytest

from tick_state import cursor_for, decide, heartbeat, observe_journal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("monitor_ctl", os.path.join(ROOT, "scripts", "monitor_ctl.py"))
ctl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ctl)

JOB = {"settings": {"schedule": {"quartz_cron_expression": "0 7 * * * ?", "timezone_id": "UTC", "pause_status": "PAUSED"},
                    "parameters": [{"name": n, "default": d} for n, d in (
                        ("build_job_id", "7"), ("level", "0"), ("max_repairs", "3"), ("level5_mode", "shadow"),
                        ("agent_mode", "on"), ("build_root", "/b"))]}}


def _defaults(settings):
    return {p["name"]: p["default"] for p in settings["parameters"]}


def test_start_and_stop_settings():
    s = ctl.start_settings(JOB, 2, max_repairs=5, observe=True)
    assert _defaults(s) == {"build_job_id": "7", "level": "2", "max_repairs": "5", "level5_mode": "shadow",
                            "agent_mode": "observe", "build_root": "/b"}
    assert s["schedule"]["pause_status"] == "UNPAUSED" and s["schedule"]["quartz_cron_expression"] == "0 7 * * * ?"
    stop = ctl.stop_settings(JOB)
    assert _defaults(stop)["level"] == "0" and stop["schedule"]["pause_status"] == "PAUSED"
    with pytest.raises(ValueError):
        ctl.start_settings(JOB, 0)
    with pytest.raises(ValueError):
        ctl.start_settings(JOB, 1, level5_mode="yolo")
    with pytest.raises(ValueError):
        ctl.updated_parameters(JOB["settings"]["parameters"], build_job_id="8")
    old = {"settings": {"parameters": [{"name": "level", "default": "0"}]}}
    with pytest.raises(ValueError):
        ctl.start_settings(old, 1)  # no agent_mode parameter: redeploy


def test_journal_skeleton_and_status():
    now = datetime(2026, 12, 29, 6, 0, tzinfo=timezone.utc)
    j = ctl.journal_skeleton(JOB, 1, "/b", "me@x.com", now=now)
    assert j["monitor"] == {"level": 1, "level5_mode": "shadow", "max_repairs": 3, "started_at": "2026-12-29T06:00:00Z",
                            "started_by": "me@x.com", "build_job_id": "7", "build_root": "/b"}
    assert j["cursor"] == {} and j["actions"] == [] and j["escalations"] == []
    st = ctl.status_summary(JOB, {"reason": "no change"}, {**j, "escalations": [{"id": "e-1"}, {"id": "e-2", "closed_at": "x"}]})
    assert st["level"] == "0" and st["open_escalations"] == ["e-1"] and st["schedule"] == "PAUSED"


RUN = {"run_id": 100, "job_id": 7, "state": {"life_cycle_state": "RUNNING"}, "repair_history": [],
       "tasks": [{"task_key": "w1_sync", "attempt_number": 0, "state": {"life_cycle_state": "TERMINATED", "result_state": "SUCCESS"}}]}
P = {"level": "1", "reason": "wave_end", "build_job_id": "7", "build_root": "/b", "agent_mode": "observe"}


def test_observe_mode_records_but_never_starts_the_agent():
    j = ctl.journal_skeleton(JOB, 1, "/b", "me")
    d = decide(P, j, RUN, branch_head="a" * 40)
    assert d["needs_agent"] is False and d["would_run_agent"] is True and d["reason"].startswith("observe: first tick")
    hb = heartbeat(d, 5, "a" * 40)
    hb["cursor"] = cursor_for(RUN, d, "a" * 40)
    again = decide(P, observe_journal(j, hb), RUN, branch_head="a" * 40)
    assert again["would_run_agent"] is False and again["reason"] == "observe: no change"
    assert heartbeat(again, 6, "a" * 40)["would_run_agent"] is False
    assert observe_journal(j, None) is j


def test_answer_records_on_the_newest_open_escalation():
    j = {"escalations": [{"id": "e-0001", "closed_at": "x"}, {"id": "e-0002", "stop": "blocked"}]}
    new, eid = ctl.answered_journal(j, "flag removed, go ahead", "me@x.com",
                                    now=datetime(2026, 12, 29, 8, 0, tzinfo=timezone.utc))
    assert eid == "e-0002" and new["escalations"][1]["answer"] == "flag removed, go ahead"
    assert new["escalations"][1]["answered_at"] == "2026-12-29T08:00:00Z" and "closed_at" not in new["escalations"][1] or \
        new["escalations"][1].get("closed_at") is None
    with pytest.raises(ValueError):
        ctl.answered_journal({"escalations": [{"id": "e-0001", "closed_at": "x"}]}, "x", "me")


def test_answered_escalation_wakes_the_agent():
    j = ctl.journal_skeleton(JOB, 4, "/b", "me")
    p = {**P, "agent_mode": "on", "level": "4"}
    first = decide(p, j, RUN, branch_head="a" * 40)
    j["cursor"] = cursor_for(RUN, first, "a" * 40)
    j["escalations"] = [{"id": "e-0001", "opened_at": "2026-12-29T07:00:00Z"}]
    now = datetime(2026, 12, 29, 8, 0, tzinfo=timezone.utc)  # fixed: the reminder is due 12 h after opening
    assert decide(p, j, RUN, branch_head="a" * 40, now=now)["needs_agent"] is False  # open, unanswered
    j["escalations"][0].update(answered_at="2026-12-29T07:30:00Z", answer="go")
    d = decide(p, j, RUN, branch_head="a" * 40, now=now)
    assert d["needs_agent"] and d["reason"] == "owner answer"


def test_a_seen_answer_does_not_wake_every_tick():
    # MC2 F6: an answered escalation the agent left open woke the agent on every tick.
    j = ctl.journal_skeleton(JOB, 4, "/b", "me")
    p = {**P, "agent_mode": "on", "level": "4"}
    first = decide(p, j, RUN, branch_head="a" * 40)
    j["cursor"] = {**cursor_for(RUN, first, "a" * 40), "last_tick_at": "2026-12-29T07:40:00Z"}
    j["escalations"] = [{"id": "e-0001", "opened_at": "2026-12-29T07:00:00Z", "answered_at": "2026-12-29T07:30:00Z"}]
    now = datetime(2026, 12, 29, 8, 0, tzinfo=timezone.utc)
    assert decide({**p, "reason": "schedule"}, j, RUN, branch_head="a" * 40, now=now)["needs_agent"] is False
    j["escalations"].append({"id": "e-0002", "opened_at": "2026-12-29T07:35:00Z", "answered_at": "2026-12-29T07:50:00Z"})
    assert decide(p, j, RUN, branch_head="a" * 40, now=now)["reason"] == "owner answer"


def test_status_shows_fresh_runs_and_budget():
    # MC3c F9: status showed repairs only; the budget counts repairs and fresh runs.
    status_summary = ctl.status_summary
    job = {"settings": {"parameters": [{"name": "level", "default": "4"}, {"name": "max_repairs", "default": "2"}],
                        "schedule": {"pause_status": "PAUSED"}}}
    s = status_summary(job, None, {"budget_used": {"repairs": 1, "fresh_runs": 1}})
    assert s["repairs_used"] == 1 and s["fresh_runs_used"] == 1 and s["budget"] == "2 of 2"


class _FakeWsApi:
    """Workspace export/import/mkdirs over a dict (MC3c F10 tests)."""

    def __init__(self, files=None):
        self.files = dict(files or {})
        self.calls = []

    def do(self, method, path, query=None, body=None):
        import base64
        self.calls.append((method, path, (query or body or {}).get("path")))
        if path.endswith("/export"):
            if query["path"] not in self.files:
                raise RuntimeError("RESOURCE_DOES_NOT_EXIST: Path does not exist")
            return {"content": base64.b64encode(self.files[query["path"]].encode()).decode()}
        if path.endswith("/import"):
            self.files[body["path"]] = base64.b64decode(body["content"]).decode()
        return {}


def test_workspace_files_strip_prefix_and_missing_is_none():
    import json as _json
    api = _FakeWsApi({"/Users/u/m.json": _json.dumps({"status_dir": ".build-status"})})
    f = ctl.WorkspaceFiles(api)
    assert f.read_json("/Workspace/Users/u/m.json") == {"status_dir": ".build-status"}
    assert f.read("/Workspace/Users/u/none.json") is None
    d, j, h = ctl._paths(f, "/Workspace/Users/u/repo", "/Workspace/Users/u/m.json")
    assert j == "/Workspace/Users/u/repo/.build-status/monitor/journal.json"
    f.write(j, "{}")
    assert api.files["/Users/u/repo/.build-status/monitor/journal.json"] == "{}"


def test_save_journal_refuses_when_the_journal_changed_underneath():
    # MC3c F10: a stale read must never overwrite the agent's newer journal.
    import json as _json
    path = "/Workspace/Users/u/repo/.build-status/monitor/journal.json"
    old = {"actions": [{"id": "a-0001"}], "escalations": []}
    newer = {"actions": [{"id": "a-0001"}, {"id": "a-0002"}], "escalations": []}
    api = _FakeWsApi({"/Users/u/repo/.build-status/monitor/journal.json": _json.dumps(newer)})
    f = ctl.WorkspaceFiles(api)
    with pytest.raises(RuntimeError, match="journal changed"):
        ctl.save_journal(f, path, old, {**old, "escalations": []})
    api.files["/Users/u/repo/.build-status/monitor/journal.json"] = _json.dumps(old)
    ctl.save_journal(f, path, old, {**old, "note": "x"})
    assert _json.loads(api.files["/Users/u/repo/.build-status/monitor/journal.json"])["note"] == "x"


def test_level5_start_needs_a_valid_policy_and_status_counts_frames():
    assert ctl.level5_start_problem({}, 4) is None
    assert "needs authorization_policy.monitor_policy" in ctl.level5_start_problem({}, 5)
    bad = {"authorization_policy": {"monitor_policy": {"kinds": {"nope": {}}}}}
    assert "unknown kind nope" in ctl.level5_start_problem(bad, 5)
    ok = {"authorization_policy": {"monitor_policy": {"kinds": {"choose_restart_point": {}}}}}
    assert ctl.level5_start_problem(ok, 5) is None
    j = {"frames": [{"kind": "a", "verdict": "shadow"}, {"kind": "a", "verdict": "escalate"}, {"kind": "a", "verdict": "shadow"}]}
    assert ctl.frame_counts(j) == {"a": {"shadow": 2, "escalate": 1}}
    assert ctl.labelled_rows('{"a": 1}\nbad\n{"b": 2}') == [{"a": 1}, {"b": 2}]


def test_missing_file_with_sdk_wording_is_none():
    # MC4 F1: the SDK's message is "Path (...) doesn't exist."
    class Api:
        def do(self, method, path, query=None, body=None):
            raise RuntimeError("ResourceDoesNotExist: Path (/Users/u/x.json) doesn't exist.")
    assert ctl.WorkspaceFiles(Api()).read("/Workspace/Users/u/x.json") is None
    class Boom:
        def do(self, method, path, query=None, body=None):
            raise RuntimeError("PERMISSION_DENIED: no access")
    with pytest.raises(RuntimeError):
        ctl.WorkspaceFiles(Boom()).read("/Workspace/Users/u/x.json")
