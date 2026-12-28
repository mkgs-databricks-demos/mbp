"""Machine-checked wave preconditions (backlog item 11, W2)."""

import json

import waves_manifest as wm
from gate_helpers import build_verdict, verdict_message
from preconditions import (precondition_problems, preconditions_keys, run_preconditions,
                           validate_preconditions)

UC = {("schema", "main.sales"), ("catalog", "main"), ("volume", "main.sales.raw")}


def uc_exists(t, name):
    if name == "boom.x":
        raise RuntimeError("api down")
    return (t, name) in UC


def test_validate_preconditions():
    assert validate_preconditions("1", None) == []
    assert validate_preconditions("1", "x") == ["wave 1: preconditions must be a list"]
    good = [{"name": "schema", "check": "uc_object_exists", "object_type": "schema", "object": "main.sales",
             "hint": "create it"},
            {"name": "env", "check": "file_exists", "path": ".env", "hint": "copy .env.example"},
            {"name": "ovr", "check": "json_value_matches", "file": "agents/overrides.json", "key": "schema",
             "object_type": "schema", "hint": "fix the overrides file"}]
    assert validate_preconditions("1", good) == []
    bad = [{"name": "a", "check": "nope", "hint": "h"},
           {"name": "a", "check": "file_exists", "path": "/abs", "hint": "h"},
           {"check": "uc_object_exists", "object_type": "view", "object": "x", "hint": "h"},
           {"name": "b", "check": "json_value_matches", "file": "f.json", "object_type": "schema"}]
    errs = validate_preconditions("1", bad)
    assert any("check must be one of" in e for e in errs)
    assert any("duplicate name" in e for e in errs)
    assert any("relative to build_root" in e for e in errs)
    assert any("name is required" in e for e in errs)
    assert any("object_type must be one of" in e for e in errs)
    assert any("needs key" in e for e in errs) and any("hint is required" in e for e in errs)


def test_run_preconditions(tmp_path):
    (tmp_path / "agents").mkdir()
    (tmp_path / "agents" / "overrides.json").write_text(json.dumps({"targets": {"dev": {"schema": "main.salez"}}}))
    (tmp_path / ".env").write_text("x")
    items = [
        {"name": "env", "check": "file_exists", "path": ".env", "hint": "h"},
        {"name": "missing", "check": "file_exists", "path": "nope.txt", "hint": "add it"},
        {"name": "schema", "check": "uc_object_exists", "object_type": "schema", "object": "main.sales", "hint": "h"},
        {"name": "badname", "check": "uc_object_exists", "object_type": "table", "object": "main.sales", "hint": "h"},
        {"name": "ovr", "check": "json_value_matches", "file": "agents/overrides.json", "key": "targets.dev.schema",
         "object_type": "schema", "hint": "fix the schema name in the overrides file"},
        {"name": "nokey", "check": "json_value_matches", "file": "agents/overrides.json", "key": "targets.prod.schema",
         "object_type": "schema", "hint": "h"},
        {"name": "api", "check": "uc_object_exists", "object_type": "schema", "object": "boom.x", "hint": "h"},
    ]
    r = run_preconditions(items, str(tmp_path), uc_exists)
    by = {x["name"]: x["result"] for x in r["results"]}
    assert by == {"env": "pass", "missing": "fail", "schema": "pass", "badname": "fail", "ovr": "fail",
                  "nokey": "fail", "api": "error"}
    assert not r["passed"] and r["failed"] == ["missing", "badname", "ovr", "nokey", "api"]
    lines = precondition_problems(r)
    assert lines[0].startswith("PRECONDITION_FAILED: missing: add it")
    assert any("main.salez" in x for x in lines)
    assert run_preconditions([], str(tmp_path), uc_exists) == {"passed": True, "results": [], "failed": []}


def _m(pre=None, mode="git"):
    w1 = {"wave_id": "1", "gate": ["x"], "sessions": [{"session_id": "01", "title": "a", "plan_file": "01.md",
                                                       "scope": "s", "owned_paths": ["a/**"]}]}
    if pre is not None:
        w1["preconditions"] = pre
    return {"version": 1, "status_dir": ".build-status", "plans_dir": "docs/plans", "branch": "b",
            "workflow": {"mode": mode}, "waves": [w1]}


PRE = [{"name": "env", "check": "file_exists", "path": ".env", "hint": "copy .env.example"}]
CFG = {"runner": "r", "integrator": "i"}


def test_task_graph_inserts_preconditions_after_sync():
    tasks = {t["task_key"]: t for t in wm.generate_wave_tasks(_m(PRE), CFG, "/nb/wave_gate_check.ipynb")}
    k = preconditions_keys("w1")
    assert tasks[k["check"]]["notebook_task"]["notebook_path"] == "/nb/wave_preconditions.ipynb"
    assert tasks[k["check"]]["depends_on"] == [{"task_key": "w1_synced", "outcome": "true"}]
    assert tasks[k["check"]]["max_retries"] == 0
    assert tasks[k["ok"]]["condition_task"]["left"] == "{{tasks.w1_preconditions.values.passed}}"
    assert tasks["w1_sessions"]["depends_on"] == [{"task_key": "w1_preconditions_ok", "outcome": "true"}]
    assert len(tasks) == wm.job_task_count(_m(PRE))
    plain = {t["task_key"] for t in wm.generate_wave_tasks(_m(), CFG, "/nb/wave_gate_check.ipynb")}
    assert "w1_preconditions" not in plain and len(plain) == wm.job_task_count(_m())
    nosync = {t["task_key"]: t for t in wm.generate_wave_tasks(_m(PRE, mode="workspace"), CFG, "/nb/g.ipynb")}
    assert "depends_on" not in nosync["w1_preconditions"]


def test_validator_reports_bad_preconditions():
    errors, _ = wm.validate_manifest(_m([{"name": "x", "check": "nope", "hint": "h"}]))
    assert any("preconditions[0]" in e for e in errors)
    errors, _ = wm.validate_manifest(_m(PRE))
    assert not any("preconditions" in e for e in errors)


def test_verdict_fails_a_wave_with_a_failed_precondition():
    states = {"w1_sync": "SUCCESS", "w1_preconditions": "SUCCESS", "w1_gate": "EXCLUDED"}
    pre = {"passed": False, "failed": ["env"], "results": [
        {"name": "env", "check": "file_exists", "result": "fail", "detail": ".env not found", "hint": "copy .env.example"}]}
    v = build_verdict(["1"], states, {}, precondition_results={"1": pre})
    assert not v["passed"] and v["waves"][0]["precondition_failed"]
    msg = verdict_message(v)
    assert "PRECONDITION_FAILED: env: copy .env.example" in msg and "repair from w1_preconditions" in msg


def test_verdict_precondition_task_crash_and_pass():
    v = build_verdict(["1"], {"w1_preconditions": "FAILED", "w1_gate": "EXCLUDED"}, {})
    assert "preconditions task w1_preconditions ended FAILED" in v["waves"][0]["problems"][0]
    ok = build_verdict(["1"], {"w1_preconditions": "SUCCESS", "w1_gate": "SUCCESS"}, {"1": {"status": "pass"}},
                       precondition_results={"1": {"passed": True, "results": [], "failed": []}})
    assert ok["passed"]
