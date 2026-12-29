"""Level 5 wiring: monitor_job_id reaches the first sync, every gate and build_verdict (L200-01 3.2)."""

import os

import waves_manifest as wm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = {"runner": "r", "integrator": "i"}


def _m(mode="git"):
    s = lambda sid: {"session_id": sid, "title": sid, "plan_file": f"{sid}.md", "scope": "s", "owned_paths": [f"{sid}/**"]}
    return {"version": 1, "status_dir": ".build-status", "plans_dir": "docs/plans", "branch": "b",
            "workflow": {"mode": mode},
            "waves": [{"wave_id": "1", "gate": ["x"], "sessions": [s("01")]},
                      {"wave_id": "2", "gate": ["x"], "sessions": [s("02")]}]}


def _tasks(**kw):
    return {t["task_key"]: t for t in wm.generate_wave_tasks(_m(**kw.pop("m", {})), CFG, "/nb/wave_gate_check.ipynb", **kw)}


def _bp(t):
    return t["notebook_task"]["base_parameters"]


def test_monitor_job_id_reaches_first_sync_gates_and_verdict():
    t = _tasks(monitor_job_id=99)
    assert _bp(t["w1_sync"])["monitor_job_id"] == "99"
    assert "monitor_job_id" not in _bp(t["w2_sync"])
    assert _bp(t["w1_gate"])["monitor_job_id"] == "99" and _bp(t["w2_gate"])["monitor_job_id"] == "99"
    assert _bp(t["build_verdict"])["monitor_job_id"] == "99"


def test_no_monitor_job_no_parameter():
    t = _tasks()
    assert all("monitor_job_id" not in _bp(x) for x in t.values() if "notebook_task" in x)


def test_monitor_job_resource():
    with open(os.path.join(ROOT, "resources", "build_waves_monitor.job.yml")) as f:
        text = f.read()
    for needle in ("run_as: ${var.run_as}", "max_concurrent_runs: 1", "enabled: true", "pause_status: PAUSED",
                   'default: "0"', "task_key: tick_check", "task_key: monitor", "task_key: tick_report",
                   "task_key: tick_pause", "max_retries: 0"):
        assert needle in text, needle
    with open(os.path.join(ROOT, "resources", "setup_build_waves.job.yml")) as f:
        assert "monitor_job_id: ${resources.jobs.build_waves_monitor.id}" in f.read()
