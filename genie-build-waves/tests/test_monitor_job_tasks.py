"""Level 5 monitor job tasks and prompt (L200-02 3.1)."""

import os

import waves_manifest as wm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_monitor_job_tasks_match_the_yaml_graph():
    auth = wm.monitor_authorizations(7, "b", "/r")
    tasks = {t["task_key"]: t for t in wm.monitor_job_tasks("cfg-1", "/nb", "/nb", auth, retries={"max_retries": 2})}
    assert list(tasks) == ["tick_check", "tick_needs_agent", "monitor", "tick_report", "tick_should_pause", "tick_pause"]
    m = tasks["monitor"]
    assert m["genie_task"]["configuration_id"] == "cfg-1" and m["max_retries"] == 2
    assert m["depends_on"] == [{"task_key": "tick_needs_agent", "outcome": "true"}]
    assert m["timeout_seconds"] == wm.MONITOR_TICK_TIMEOUT_MIN * 60
    p = m["genie_task"]["parameters"]
    assert list(p) == wm.MONITOR_PARAMS
    assert p["changes"] == "{{tasks.tick_check.values.changes}}" and p["tick_run_id"] == "{{job.run_id}}"
    assert p["level"] == "{{job.parameters.level}}" and p["act_path"] == "/nb"
    assert tasks["tick_check"]["notebook_task"]["notebook_path"] == "/nb/tick_check.ipynb"
    assert tasks["tick_check"]["max_retries"] == 1 and tasks["tick_report"]["max_retries"] == 0
    assert tasks["tick_pause"]["max_retries"] == 0 and tasks["tick_report"]["run_if"] == "ALL_DONE"
    assert tasks["tick_report"]["disable_auto_optimization"] and tasks["tick_pause"]["disable_auto_optimization"]


def test_authorizations_name_the_resources():
    a = wm.monitor_authorizations(7, "feature-x", "/Workspace/p")
    assert "build job 7" in a and "feature-x" in a and "/Workspace/p" in a and "Do nothing else" in a
    assert "close_escalation" in a  # MC2 F8: Auto Mode refused an action the line did not name


def test_yaml_task_keys_match_the_generator():
    with open(os.path.join(ROOT, "resources", "build_waves_monitor.job.yml")) as f:
        keys = [ln.split("task_key:", 1)[1].strip() for ln in f if ln.startswith("        - task_key:")]
    gen = [t["task_key"] for t in wm.monitor_job_tasks("c", "/nb", "/nb", "a")]
    assert keys == gen


def test_skill_has_tick_mode():
    with open(os.path.join(ROOT, "src", "skills", "genie-build-monitor", "SKILL.md")) as f:
        text = f.read()
    assert "## Tick mode" in text and "act.end_tick" in text and "{{act_path}}" in text


def test_authorizations_name_the_level5_methods():
    # MC4 F4: the agent read the method list as exhaustive and never called level5_check.
    a = wm.monitor_authorizations(7, "b", "/r")
    assert "level5_check" in a and "precondition_results" in a and "ai_decide" in a and "Do nothing else" in a
