"""run_as bundle variable (deploy_instance.py vars split, run_as check, job YAMLs) and the
smoke iteration counts (jobs_api.for_each_iteration_stats)."""

import importlib.util
import json
import os

import jobs_api

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("deploy_instance", os.path.join(ROOT, "scripts", "deploy_instance.py"))
deploy_instance = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(deploy_instance)

SPN = {"service_principal_name": "1918013d-90e8-4e78-b2e9-7596ca2dbfae"}


def test_complex_vars_skip_var_flags():
    v = {"project_name": "X", "run_as": SPN, "monitor_principal": None}
    assert deploy_instance.var_flags(v) == ["--var=monitor_principal=", "--var=project_name=X"]
    assert deploy_instance.split_vars(v)[1] == {"run_as": SPN}


def test_write_overrides_merges_and_skips_empty(tmp_path):
    root = str(tmp_path)
    assert deploy_instance.write_overrides(root, "dev", {}) is None
    path = deploy_instance.overrides_path(root, "dev")
    os.makedirs(os.path.dirname(path))
    with open(path, "w") as f:
        json.dump({"other": {"a": 1}}, f)
    assert deploy_instance.write_overrides(root, "dev", {"run_as": SPN}) == path
    with open(path) as f:
        assert json.load(f) == {"other": {"a": 1}, "run_as": SPN}


def test_overrides_live_in_the_cache_that_is_moved_aside(tmp_path):
    root = str(tmp_path)
    path = deploy_instance.write_overrides(root, "dev", {"run_as": SPN})
    moved = deploy_instance.move_cache_aside(root, "dev")
    assert not os.path.exists(path)
    assert os.path.isfile(os.path.join(moved, "variable-overrides.json"))


def test_run_as_problems():
    assert deploy_instance.run_as_problems({}) == []
    assert deploy_instance.run_as_problems({"run_as": SPN}) == []
    assert deploy_instance.run_as_problems({"run_as": {"user_name": "a@b.com"}}) == []
    assert deploy_instance.run_as_problems({"run_as": "1918013d"})
    assert deploy_instance.run_as_problems({"run_as": {}})
    assert deploy_instance.run_as_problems({"run_as": {"user_name": "a@b.com", **SPN}})
    assert deploy_instance.run_as_problems({"run_as": {"service_principal_name": ""}})
    assert any("unknown" in p for p in deploy_instance.run_as_problems({"run_as": {**SPN, "group": "x"}}))


def test_all_five_jobs_take_run_as_from_the_variable():
    # Item 43: the session jobs hold the Genie Code runner since item 7, so they need the
    # automation owner's identity too.
    for name in ("build_waves.job.yml", "build_waves_smoke.job.yml", "setup_build_waves.job.yml",
                 "build_waves_session.job.yml", "build_waves_session_only.job.yml", "build_waves_monitor.job.yml"):
        with open(os.path.join(ROOT, "resources", name)) as f:
            text = f.read()
        assert "      run_as: ${var.run_as}\n" in text, name
    with open(os.path.join(ROOT, "databricks.yml")) as f:
        yml = f.read()
    assert "  run_as:\n    description:" in yml and "type: complex" in yml
    assert "user_name: ${workspace.current_user.userName}" in yml


# Shape of runs/get for smoke run 581639651747373 (2 iterations, both SUCCESS).
SMOKE_RUN = {"tasks": [
    {"task_key": "capability_probe", "state": {"result_state": "SUCCESS"}},
    {"task_key": "app_probe_check", "state": {"result_state": "SUCCESS"}},
    {"task_key": "smoke_sessions", "state": {"result_state": "SUCCESS"}, "for_each_task": {
        "inputs": "[...]", "task": {"task_key": "smoke_session"},
        "stats": {"task_run_stats": {"total_iterations": 2, "scheduled_iterations": 2, "active_iterations": 0,
                                     "failed_iterations": 0, "succeeded_iterations": 2, "completed_iterations": 2}}}},
]}


def test_for_each_iteration_stats_reads_task_run_stats():
    assert jobs_api.for_each_iteration_stats(SMOKE_RUN) == {
        "total_iterations": 2, "completed_iterations": 2, "succeeded_iterations": 2, "failed_iterations": 0}


def test_for_each_iteration_stats_without_stats_is_zero():
    run = {"tasks": [{"task_key": "s", "for_each_task": {"task": {}}}, {"task_key": "t"}]}
    assert jobs_api.for_each_iteration_stats(run)["completed_iterations"] == 0
    assert jobs_api.for_each_iteration_stats({})["total_iterations"] == 0


def test_every_job_resource_sets_run_as():
    """Any job added under resources/ must take the shared run identity (item 43)."""
    folder = os.path.join(ROOT, "resources")
    for name in sorted(os.listdir(folder)):
        if name.endswith(".job.yml"):
            with open(os.path.join(folder, name)) as f:
                assert "      run_as: ${var.run_as}\n" in f.read(), name


def test_run_as_grants_for_a_service_principal():
    # L5P finding F4: setup running as a non-admin principal could not read the jobs it resets.
    ids = {"setup": 1, "build": 2, "smoke": 3, "session": 4, "session_only": 5}
    grants = deploy_instance.run_as_grants({"run_as": SPN}, ids)
    assert sorted(j for j, _ in grants) == [1, 2, 3, 4, 5]
    assert grants[0][1] == [{"service_principal_name": SPN["service_principal_name"], "permission_level": "CAN_MANAGE"}]
    assert deploy_instance.run_as_grants({"run_as": {"user_name": "a@b.com"}}, ids) == []
    assert deploy_instance.run_as_grants({}, ids) == []
