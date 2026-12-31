"""C14 guarded executor (L200-04 3.4) and the tick journal (L300-02 section 1)."""

import json
import os
from datetime import datetime, timezone

import pytest

import monitor_journal as mj
from monitor_act import Act

NOW = datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc)


class FakeApi:
    def __init__(self, run=None, active=None, history=None):
        self.run = run or {"run_id": 100, "job_id": 7, "state": {"life_cycle_state": "TERMINATED", "result_state": "FAILED"},
                           "repair_history": [{"type": "ORIGINAL", "id": 1}],
                           "job_parameters": [{"name": "branch", "value": "b"}, {"name": "build_root", "value": "/r"}],
                           "tasks": [{"task_key": "w1_sync", "attempt_number": 0,
                                      "state": {"life_cycle_state": "TERMINATED", "result_state": "SUCCESS"}}]}
        self.active = active or []
        self.history = [{"run_id": 1}] if history is None else history  # runs of the job (any state)
        self.job_keys = [t["task_key"] for t in self.run.get("tasks") or []]
        self.calls = []

    def do(self, method, path, query=None, body=None):
        self.calls.append((method, path, body))
        if path.endswith("/runs/get"):
            return self.run
        if path.endswith("/jobs/get"):
            return {"settings": {"name": "[dev u] mc3: Build Waves", "tasks": [{"task_key": k} for k in self.job_keys]}}
        if path.endswith("/runs/list"):
            return {"runs": self.active if (query or {}).get("active_only") == "true" else self.active or self.history}
        if path.endswith("/runs/repair"):
            return {"repair_id": 9}
        if path.endswith("/run-now"):
            return {"run_id": 77}
        raise AssertionError(path)


def _act(tmp_path, level="2", api=None, manifest=None, **mon):
    j = {"schema": 1, "monitor": {"level": int(level), "max_repairs": 3, "build_job_id": "7", "build_root": "/r", **mon},
         "cursor": {}, "actions": [], "escalations": [], "budget_used": {"repairs": 0, "fresh_runs": 0}}
    path = str(tmp_path / "monitor" / "journal.json")
    mj.save(path, None, j)
    params = {"level": level, "max_repairs": "3", "build_job_id": "7"}
    return Act(api or FakeApi(), manifest or {"status_dir": ".s"}, path, mj.load(path), params, 555, now=NOW), path


def test_report_once_per_tick_with_marker(tmp_path):
    act, path = _act(tmp_path, level="1")
    r = act.report("wave 1 passed")
    assert r["ok"] and mj.load(path)["actions"][0]["args"]["text"].startswith("[gbw-monitor tick 555]")
    assert act.report("again")["ok"] is False


def test_repair_needs_level_2_and_records(tmp_path):
    act, path = _act(tmp_path, level="1")
    r = act.repair(100, ["w1_sync"], reason="x")
    assert not r["ok"] and "level 1" in r["result"] and mj.load(path)["actions"][-1]["result"].startswith("refused")
    api = FakeApi()
    act, path = _act(tmp_path / "b", level="2", api=api)
    r = act.repair(100, ["w1_sync"], reason="cause gone")
    assert r == {"ok": True, "result": 9, "action_id": "a-0001"}
    body = [c for c in api.calls if c[1].endswith("/runs/repair")][0][2]
    assert body == {"run_id": 100, "rerun_tasks": ["w1_sync"], "rerun_dependent_tasks": True,
                    "job_parameters": {"branch": "b", "build_root": "/r"}}
    j = mj.load(path)
    assert j["budget_used"]["repairs"] == 1 and j["actions"][-1]["args"]["repair_id"] == 9


def test_repair_refusals(tmp_path):
    running = FakeApi(run={**FakeApi().run, "state": {"life_cycle_state": "RUNNING"}})
    act, _ = _act(tmp_path / "a", api=running)
    assert "still RUNNING" in act.repair(100, ["w1_sync"], "x")["result"]
    other = FakeApi(run={**FakeApi().run, "job_id": 8})
    act, _ = _act(tmp_path / "b", api=other)
    assert "belongs to job 8" in act.repair(100, ["w1_sync"], "x")["result"]
    act, _ = _act(tmp_path / "c", level="5")
    assert "live level 5 actions not built" in act.repair(100, ["w1_sync"], "x", frame_id="f-555-1")["result"]
    assert "live level 5 actions not built" in act.fresh_run({}, None, "x", frame_id="f-555-1")["result"]
    act, path = _act(tmp_path / "d")
    act.journal["budget_used"] = {"repairs": 2, "fresh_runs": 1}
    mj.save(path, None, act.journal)
    assert "budget" in act.repair(100, ["w1_sync"], "x")["result"]
    bo = {"status_dir": ".s", "blackout_windows": [{"start": "2026-12-29T06:00", "end": "2026-12-29T09:00",
                                                    "tz": "America/New_York", "reason": "freeze"}]}
    act, _ = _act(tmp_path / "e", manifest=bo)
    assert "blackout" in act.repair(100, ["w1_sync"], "x")["result"]
    act, _ = _act(tmp_path / "f")
    assert "no rerun_tasks" in act.repair(100, [], "x")["result"]


def test_repair_passes_latest_repair_id(tmp_path):
    api = FakeApi(run={**FakeApi().run, "repair_history": [{"type": "ORIGINAL", "id": 1}, {"type": "REPAIR", "id": 42}]})
    act, _ = _act(tmp_path, api=api)
    act.repair(100, ["w1_gate"], "x")
    body = [c for c in api.calls if c[1].endswith("/runs/repair")][0][2]
    assert body["latest_repair_id"] == 42


def test_fresh_run(tmp_path):
    api = FakeApi()
    act, path = _act(tmp_path, api=api)
    r = act.fresh_run({"skip_passed_from_run": 100, "rerun_sessions": "01"}, ["w1_sync", "build_verdict"], "restart plan")
    assert r["ok"] and r["result"] == 77 and mj.load(path)["budget_used"]["fresh_runs"] == 1
    body = [c for c in api.calls if c[1].endswith("/run-now")][0][2]
    assert body == {"job_id": 7, "job_parameters": {"skip_passed_from_run": "100", "rerun_sessions": "01"},
                    "only": ["w1_sync", "build_verdict"]}
    busy, _ = _act(tmp_path / "b", api=FakeApi(active=[{"run_id": 5}]))
    assert "is active" in busy.fresh_run({}, None, "x")["result"]


def test_first_run_is_not_charged(tmp_path):
    # MC2 A1: the agent started the build's first run at level 4; it must not use the repair budget.
    act, path = _act(tmp_path, api=FakeApi(active=[], history=[]))
    act.journal["budget_used"] = {"repairs": 2, "fresh_runs": 1}  # budget spent: a restart would be refused
    mj.save(path, None, act.journal)
    r = act.fresh_run({}, None, "start the first run")
    j = mj.load(path)
    assert r["ok"] and j["budget_used"] == {"repairs": 2, "fresh_runs": 1} and j["actions"][-1]["args"]["first_run"]


def test_escalate_and_answer(tmp_path):
    act, path = _act(tmp_path, level="1")
    r = act.escalate(100, "1", "session 02 blocked on a manual prerequisite",
                     [{"summary": "defer 02", "recommended": True}, "fix the grant"], reason="stop condition")
    j = mj.load(path)
    e = j["escalations"][0]
    assert r["result"] == "e-0001" and e["channels"]["failure"] == "555" and e["options"][1]["summary"] == "fix the grant"
    act.answer("e-0001", "defer it", "owner", "genie_one")
    e = mj.load(path)["escalations"][0]
    assert e["answer"] == "defer it" and e["closed_at"] and mj.load(path)["actions"][-1]["kind"] == "answer"
    assert act.answer("e-9", "x", "owner", "slack")["ok"] is False


def test_end_tick_advances_cursor_and_final_report(tmp_path):
    act, path = _act(tmp_path, level="1")
    run = {**FakeApi().run, "state": {"life_cycle_state": "TERMINATED", "result_state": "SUCCESS"}}
    act.end_tick(run, branch_head="a" * 40, final_verdict="BUILD_PASSED")
    j = mj.load(path)
    assert j["cursor"]["run_id"] == "100" and j["cursor"]["sig"] and j["cursor"]["last_tick_run_id"] == "555"
    assert {k: j["final_report"][k] for k in ("run_id", "at", "verdict")} == \
        {"run_id": "100", "at": "2026-12-29T12:00:00Z", "verdict": "BUILD_PASSED"}


def test_journal_is_append_only(tmp_path):
    path = str(tmp_path / "j.json")
    old = {"actions": [{"id": "a-0001", "kind": "post"}], "escalations": [{"id": "e-0001", "stop": "x"}]}
    mj.save(path, None, old)
    with pytest.raises(ValueError):
        mj.save(path, old, {"actions": [], "escalations": old["escalations"]})
    with pytest.raises(ValueError):
        mj.save(path, old, {"actions": old["actions"], "escalations": [{"id": "e-0001", "stop": "changed"}]})
    mj.save(path, old, {"actions": old["actions"], "escalations": [{"id": "e-0001", "stop": "x", "closed_at": "t"}]})
    assert mj.next_id([{"id": "a-0009"}, {"id": "a-0002"}], "a") == "a-0010"
    assert not os.path.exists(path + ".tmp")


def test_close_escalation(tmp_path):
    act, path = _act(tmp_path, level="4")
    act.escalate(100, "1", "blocked", ["remove the flag"])
    j = mj.load(path)
    j["escalations"][0].update(answered_at="t", answer="done")
    mj.save(path, act.journal, j)
    act.journal = mj.load(path)
    r = act.close_escalation("e-0001", "repaired from w1_sync")
    assert r["ok"] and mj.load(path)["escalations"][0]["closed_at"]
    assert act.close_escalation("e-0001", "again")["ok"] is False


def test_escalation_options_are_normalised(tmp_path):
    act, path = _act(tmp_path, level="4")
    act.escalate(100, "1", "blocked", ["1. (Recommended) Owner deletes the flag", "2) Keep the flag",
                                       {"summary": "Change plan 02", "recommended": False}])
    opts = mj.load(path)["escalations"][0]["options"]
    assert opts == [{"id": "1", "summary": "Owner deletes the flag", "recommended": True},
                    {"id": "2", "summary": "Keep the flag", "recommended": False},
                    {"id": "3", "summary": "Change plan 02", "recommended": False}]


def test_final_report_carries_the_signature(tmp_path):
    act, path = _act(tmp_path, level="4")
    run = {**FakeApi().run, "state": {"life_cycle_state": "TERMINATED", "result_state": "SUCCESS"}}
    act.end_tick(run, branch_head="a" * 40, final_verdict="BUILD_PASSED")
    fr = mj.load(path)["final_report"]
    assert fr["sig"] == mj.load(path)["cursor"]["sig"] and fr["repair_count"] == 0


def test_repair_parameters_skip_unset_values():
    # MC2 F5: runs/repair rejected parameters that only had a default (value null).
    from monitor_act import repair_parameters
    run = {"job_parameters": [{"name": "branch", "value": "b", "default": "main"},
                              {"name": "build_root", "default": "/r"},
                              {"name": "skip_passed_from_run", "default": ""},
                              {"name": "rerun_sessions", "value": None, "default": None}]}
    assert repair_parameters(run) == {"branch": "b", "build_root": "/r"}


def test_repair_of_a_run_from_before_a_redeploy_is_refused_first(tmp_path):
    # MC2 F7: the job lost task w1_synced after the run started; runs/repair would refuse.
    api = FakeApi()
    api.job_keys = ["w1_sync_new"]
    act, path = _act(tmp_path, level="4", api=api)
    r = act.repair(100, ["w1_sync"], "x")
    assert not r["ok"] and "job structure changed" in r["result"] and "fresh_run" in r["result"]
    assert not [c for c in api.calls if c[1].endswith("/runs/repair")]
    assert mj.load(path)["budget_used"]["repairs"] == 0


def test_end_tick_signature_matches_tick_check(tmp_path, monkeypatch):
    # MC2 F10: the cursor end_tick wrote never matched tick_check's signature, so every tick woke the agent.
    import tick_state
    build_root = tmp_path / "b"
    (build_root / ".s").mkdir(parents=True)
    (build_root / ".s" / "build_ledger.json").write_text(json.dumps({"generated_at": "2026-12-29T17:11:00Z"}))
    manifest = {"status_dir": ".s", "branch": "feat", "workflow": {"mode": "git"}}
    monkeypatch.setattr(tick_state, "remote_branch_head", lambda root, m, branch="": "c" * 40)
    act, path = _act(tmp_path, level="4", manifest=manifest)
    act.build_root = str(build_root)
    run = {**FakeApi().run, "state": {"life_cycle_state": "TERMINATED", "result_state": "SUCCESS"}}
    act.end_tick(run, branch_head="short", ledger_updated_at=None, final_verdict="BUILD_PASSED")
    ledger_at, head = tick_state.signature_inputs(str(build_root), manifest)
    expected = tick_state.signature(run, ledger_at, head)
    j = mj.load(path)
    assert j["cursor"]["sig"] == expected and j["final_report"]["sig"] == expected
    params = {"level": "4", "reason": "schedule", "build_job_id": "7", "build_root": "/r"}
    d = tick_state.decide(params, j, run, ledger_updated_at=ledger_at, branch_head=head)
    assert d["needs_agent"] is False and d["pause"] is True


def test_report_and_escalate_post_to_the_thread_and_keep_its_id(tmp_path):
    act, path = _act(tmp_path, level="4")
    posts = []

    def poster(text, cid):
        posts.append((text, cid))
        return {"status": 200, "conversation_id": "conv-1", "response_id": f"r{len(posts)}"}

    act.poster = poster
    r = act.report("wave 1 passed")
    assert r["genie_one"]["conversation_id"] == "conv-1" and mj.load(path)["genie_one"]["conversation_id"] == "conv-1"
    assert posts[0][1] is None and posts[0][0].startswith("[gbw-monitor tick 555] REPORT:")
    act.escalate(100, "1", "session 02 blocked", [{"summary": "remove the flag", "recommended": True}])
    assert posts[1][1] == "conv-1" and "1. **remove the flag** \u2b50 recommended" in posts[1][0]


def test_thread_failure_never_blocks_the_action(tmp_path):
    act, path = _act(tmp_path, level="4")
    act.poster = lambda text, cid: (_ for _ in ()).throw(RuntimeError("boom"))
    r = act.report("x")
    assert r["ok"] and r["genie_one"]["status"] == "error"


def test_owner_answers_and_cursor(tmp_path):
    act, path = _act(tmp_path, level="4")
    act.thread_items = [
        {"type": "message", "id": "i1", "role": "user", "content": [{"text": "[gbw-monitor tick 1] ESCALATION:\n1. x"}]},
        {"type": "message", "id": "i2", "role": "assistant", "content": [{"text": "ACK"}]},
        {"type": "message", "id": "i3", "role": "user", "content": [{"text": "1"}]},
    ]
    assert [a["id"] for a in act.owner_answers()] == ["i3"]
    act.end_tick(FakeApi().run, branch_head="a" * 40)
    assert mj.load(path)["cursor"]["last_owner_item_id"] == "i3"
    assert act.owner_answers() == []


def test_escalation_keeps_option_actions_and_posts_context(tmp_path):
    act, path = _act(tmp_path, level="4")
    act.host = "https://h"
    posts = []
    act.poster = lambda text, cid: (posts.append(text), {"status": 200, "conversation_id": "c"})[1]
    act.escalate(100, "1", "Session 02 is blocked.", [
        {"summary": "Delete the flag; I repair from w1_sync", "recommended": True, "effect": "re-runs 02 only",
         "action": "repair", "args": {"rerun_tasks": ["w1_sync"]}}], evidence=["02.json: blocked"], session="02")
    opt = mj.load(path)["escalations"][0]["options"][0]
    assert opt["action"] == "repair" and opt["args"] == {"rerun_tasks": ["w1_sync"]} and opt["effect"] == "re-runs 02 only"
    assert "| **Run** | [100](https://h/jobs/7/runs/100) |" in posts[0] and "**Evidence**" in posts[0]
    assert "monitor-data" in posts[0] and "| **Project** | mc3" in posts[0]  # from the build job's name when the manifest has no name


def test_thread_id_found_when_the_stream_has_none(tmp_path, monkeypatch):
    # MC3 F1/F3: no conversation id in the stream left the journal without one, so every post opened a thread.
    import owner_channels
    act, path = _act(tmp_path, level="4")
    act.poster = lambda text, cid: {"status": 200}
    monkeypatch.setattr(owner_channels, "find_conversation", lambda api, line: "conv-found")
    r = act.report("x")
    assert r["genie_one"]["conversation_id"] == "conv-found" and mj.load(path)["genie_one"]["conversation_id"] == "conv-found"
    posts = []
    act.poster = lambda text, cid: (posts.append(cid), {"status": 200})[1]
    act.escalate(100, "1", "blocked", ["x"])
    assert posts == ["conv-found"]  # later posts reuse the stored thread


def test_thread_id_is_stored_from_a_real_shaped_result(tmp_path):
    # MC3 F1: the post result looked like a-0002 (status "completed" in place of 200); store the id anyway.
    act, path = _act(tmp_path, level="4")
    act.poster = lambda text, cid: {"status": 200, "response_status": "completed", "conversation_id": "c-real"}
    act.report("x")
    assert mj.load(path)["genie_one"]["conversation_id"] == "c-real"


def test_configured_thread_is_reused_and_a_new_one_recorded(tmp_path):
    # Owner request 2026-12-30: one pinned Genie One thread per project, reused across deploys.
    vars_file = tmp_path / "p.vars.json"
    vars_file.write_text(json.dumps({"project_name": "p"}))
    act, path = _act(tmp_path / "a", level="4")
    act.params["vars_file"] = str(vars_file)
    act.poster = lambda text, cid: {"status": 200, "conversation_id": "new-1"}
    r = act.report("x")
    assert r["genie_one"]["vars_file"] == "written"
    assert json.loads(vars_file.read_text())["genie_one_conversation_id"] == "new-1"
    act2, path2 = _act(tmp_path / "b", level="4")
    act2.params.update(genie_one_conversation_id="pinned-7", vars_file=str(vars_file))
    seen = []
    act2.poster = lambda text, cid: (seen.append(cid), {"status": 200, "conversation_id": cid})[1]
    act2.report("y")
    assert seen == ["pinned-7"] and mj.load(path2)["genie_one"] == {
        "conversation_id": "pinned-7", "created_at": "2026-12-29T12:00:00Z", "source": "vars"}


def test_deleted_configured_thread_is_replaced(tmp_path):
    vars_file = tmp_path / "p.vars.json"
    vars_file.write_text(json.dumps({"genie_one_conversation_id": "gone"}))
    act, path = _act(tmp_path / "a", level="4")
    act.params.update(genie_one_conversation_id="gone", vars_file=str(vars_file))
    act.poster = lambda text, cid: {"status": 404} if cid == "gone" else {"status": 200, "conversation_id": "fresh"}
    r = act.report("x")
    assert r["genie_one"]["conversation_id"] == "fresh" and r["genie_one"]["vars_file"] == "written"
    assert json.loads(vars_file.read_text())["genie_one_conversation_id"] == "fresh"


def test_end_tick_records_final_report_while_the_run_is_terminating(tmp_path):
    # MC3c F8: build_verdict ended while the run was still TERMINATING; the final report was dropped and
    # the next ticks woke the agent again and repeated the report.
    act, path = _act(tmp_path, level="4")
    run = {**FakeApi().run, "state": {"life_cycle_state": "TERMINATING"},
           "tasks": [{"task_key": "build_verdict", "state": {"life_cycle_state": "TERMINATED", "result_state": "SUCCESS"}}]}
    act.end_tick(run, branch_head="a" * 40, final_verdict="BUILD_PASSED")
    assert mj.load(path)["final_report"]["verdict"] == "BUILD_PASSED"
    act2, path2 = _act(tmp_path / "b", level="4")
    running = {**run, "tasks": [{"task_key": "w1_gate", "state": {"life_cycle_state": "RUNNING"}}]}
    act2.end_tick(running, branch_head="a" * 40, final_verdict="BUILD_PASSED")
    assert "final_report" not in mj.load(path2)


def _l5_manifest():
    return {"status_dir": ".s", "branch": "f", "workflow": {"mode": "git", "sync_branch": True},
            "waves": [{"wave_id": "1", "sessions": [{"session_id": "01", "title": "01", "owned_paths": ["src/a/**"],
                                                       "plan_file": "01.md"}]}],
            "authorization_policy": {"monitor_policy": {"kinds": {"choose_restart_point": {}}}}}


def test_level5_check_records_frame_row_and_labels_the_answer(tmp_path):
    import json, os
    act, path = _act(tmp_path, level="5", manifest=_l5_manifest())
    act.poster = lambda text, cid: {"status": 200, "conversation_id": "c"}
    posts = []
    act.poster = lambda text, cid: (posts.append(text), {"status": 200, "conversation_id": "c"})[1]
    run = {"run_id": 100, "tasks": [{"task_key": k} for k in ("w1_sync", "w1_sessions", "w1_gate", "build_verdict")]}
    prop = {"kind": "choose_restart_point", "stop": {"wave": "1"}, "chosen": "1",
            "options": [{"id": "1", "action": "repair", "args": {"rerun_tasks": ["w1_sync"]}},
                        {"id": "2", "action": "none", "args": {}}]}
    r = act.level5_check(prop, {"changed_paths": ["src/a/x.py"],
                                "session_runs": {"01": {"status": "fail", "iteration_failed": True, "pass": "first"}}},
                         classifier={"choice": "choose_restart_point", "confidence": 0.9}, run=run)
    assert r["result"] == "shadow" and r["frame_id"] == "f-555-1"
    mdir = os.path.dirname(path)
    assert os.path.isfile(os.path.join(mdir, "frames", "f-555-1.json"))
    j = mj.load(path)
    assert j["frames"][0]["verdict"] == "shadow" and j["actions"][-1]["frame_id"] == "f-555-1"
    rows = [json.loads(x) for x in open(os.path.join(mdir, "labelled.jsonl"))]
    assert rows[0]["shadow_option"] == "1" and rows[0]["classifier"]["ok"] is True
    # escalate with the frame: option matching the frame's action is recommended; post has the Level 5 block
    act.escalate(100, "1", "session 01 failed; fix pushed", [
        {"summary": "Leave failed", "action": "none", "args": {}},
        {"summary": "Repair from w1_sync", "action": "repair", "args": {"rerun_tasks": ["w1_sync"], "rerun_dependent_tasks": True}}],
        frame_id="f-555-1")
    e = mj.load(path)["escalations"][0]
    assert [o["recommended"] for o in e["options"]] == [False, True] and e["shadow_row_id"] == "f-555-1"
    assert "**Level 5 (shadow)**" in posts[-1] and "would choose option **2**" in posts[-1]
    act.answer(e["id"], "2", "owner", "genie_one")
    rows = [json.loads(x) for x in open(os.path.join(mdir, "labelled.jsonl"))]
    assert rows[-1]["labels_for"] == "f-555-1" and rows[-1]["same_option"] is True and rows[-1]["owner_option"] == "2"


def test_level5_check_needs_level_5_and_escalate_frames_are_not_counted(tmp_path):
    import os
    act, path = _act(tmp_path / "a", level="4", manifest=_l5_manifest())
    assert "does not allow level5_check" in act.level5_check({"kind": "choose_restart_point"})["result"]
    act, path = _act(tmp_path / "b", level="5", manifest=_l5_manifest())
    r = act.level5_check({"kind": "run_named_job", "options": [], "chosen": "1"})
    assert r["result"] == "escalate"
    assert not os.path.exists(os.path.join(os.path.dirname(path), "labelled.jsonl"))


def test_precondition_results_run_now(tmp_path):
    root = tmp_path / "root"
    (root / "flags").mkdir(parents=True)
    (root / "flags" / "ok").write_text("x")
    m = {"status_dir": ".s", "waves": [{"wave_id": "2", "preconditions": [
        {"name": "flag", "check": "file_exists", "path": "flags/ok"}]}]}
    act, _ = _act(tmp_path / "a", level="5", manifest=m)
    act.build_root = str(root)
    assert act.precondition_results("2", uc_exists=lambda t, n: True)[0]["result"] == "pass"


def test_end_tick_without_a_run_records_the_tick(tmp_path):
    act, path = _act(tmp_path, level="4")
    act.end_tick(None)
    assert mj.load(path)["cursor"]["last_tick_run_id"] == "555"


def test_level5_escalation_needs_a_frame_or_a_skip_reason(tmp_path):
    # MC4 F3: the agent escalated a precondition stop at level 5 without running the pipeline.
    act, path = _act(tmp_path, level="5", manifest=_l5_manifest())
    r = act.escalate(100, "2", "precondition failed", ["create the flag"])
    assert r["ok"] is False and "call act.level5_check first" in r["result"]
    r = act.escalate(100, "2", "platform window", ["wait"], level5_skip="platform start failure: no listed kind")
    assert r["ok"] is True and mj.load(path)["actions"][-1]["args"]["level5_skip"].startswith("platform")
    act4, _ = _act(tmp_path / "b", level="4", manifest=_l5_manifest())
    assert act4.escalate(100, "2", "x", ["y"])["ok"] is True


def test_answer_labels_the_newest_shadow_frame_not_an_escalated_one(tmp_path):
    # MC4 F5: e-0003 carried an `escalate` frame; after an answer in words the agent re-checked (shadow
    # frame) and reported. The owner's "1" must label the shadow frame, with the frame's option.
    import json, os
    act, path = _act(tmp_path, level="5", manifest=_l5_manifest())
    act.poster = lambda text, cid: {"status": 200, "conversation_id": "c"}
    run = {"run_id": 100, "tasks": [{"task_key": k} for k in ("w1_sync", "w1_sessions", "w1_gate", "build_verdict")]}
    bad = {"kind": "choose_restart_point", "stop": {"wave": "1"}, "chosen": "1",
           "options": [{"id": "1", "action": "repair", "args": {"rerun_tasks": ["w9_sync"]}}]}
    r1 = act.level5_check(bad, {"changed_paths": ["src/a/x.py"],
                                "session_runs": {"01": {"status": "fail", "iteration_failed": True, "pass": "first"}}}, run=run)
    assert r1["result"] == "escalate"
    act.escalate(100, "1", "stop", [{"summary": "repair w1", "action": "repair", "args": {"rerun_tasks": ["w1_sync"]}},
                                    {"summary": "nothing", "action": "none", "args": {}}], frame_id=r1["frame_id"])
    good = {**bad, "options": [{"id": "1", "action": "repair", "args": {"rerun_tasks": ["w1_sync"]}}]}
    r2 = act.level5_check(good, {"changed_paths": ["src/a/x.py"],
                                 "session_runs": {"01": {"status": "fail", "iteration_failed": True, "pass": "first"}}}, run=run)
    assert r2["result"] == "shadow"
    e = mj.load(path)["escalations"][0]
    act.answer(e["id"], "1", "owner", "genie_one")
    rows = [json.loads(x) for x in open(os.path.join(os.path.dirname(path), "labelled.jsonl"))]
    lab = [x for x in rows if x.get("labels_for")]
    assert len(lab) == 1 and lab[0]["labels_for"] == r2["frame_id"] and lab[0]["frame_option"] == "1" and lab[0]["same_option"]
    # an answer in words labels nothing
    act2, path2 = _act(tmp_path / "b", level="5", manifest=_l5_manifest())


def test_answer_option_parsing():
    from monitor_act import answer_option
    opts = [{"id": "1"}, {"id": "2"}, {"id": "3"}]
    assert answer_option("1", opts) == "1" and answer_option("option 2", opts) == "2"
    assert answer_option(" 3. go ahead", opts) == "3" and answer_option("1 - repair", opts) == "1"
    assert answer_option("I created mc4/flags/ready.flag.", opts) is None   # MC4 F5
    assert answer_option("4", opts) is None and answer_option("12", opts) is None
