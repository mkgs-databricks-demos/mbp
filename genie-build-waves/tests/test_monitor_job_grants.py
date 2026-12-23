import glob
import json
import os

import pytest

from monitor_grants import (job_grant_body, job_grant_command, job_level_covers, job_level_held,
                            monitor_job_plan)

SP = "11111111-2222-3333-4444-555555555555"
ROOT = os.path.join(os.path.dirname(__file__), "..")


def test_plan_levels_and_skips_empty_ids():
    plan = monitor_job_plan({"build": "1", "setup": "2", "session": "3", "session_only": ""}, "CAN_MANAGE_RUN")
    assert plan == [("build", "1", "CAN_MANAGE_RUN"), ("setup", "2", "CAN_MANAGE_RUN"), ("session", "3", "CAN_VIEW")]
    assert monitor_job_plan({}, "CAN_VIEW") == []


def test_plan_rejects_manage():
    with pytest.raises(ValueError):
        monitor_job_plan({"build": "1"}, "CAN_MANAGE")


def test_held_direct_group_inherited():
    acl = {"access_control_list": [
        {"user_name": "owner@example.com", "all_permissions": [{"permission_level": "IS_OWNER"}]},
        {"service_principal_name": SP, "all_permissions": [{"permission_level": "CAN_VIEW"}]},
        {"group_name": "admins", "all_permissions": [{"permission_level": "CAN_MANAGE", "inherited": True}]},
    ]}
    assert job_level_held(acl, SP) == "CAN_VIEW"
    assert job_level_held(acl, SP, ["admins"]) == "CAN_MANAGE"
    assert job_level_held(acl, "other") == ""
    assert job_level_held(None, SP) == ""


def test_covers():
    assert job_level_covers("CAN_MANAGE_RUN", "CAN_VIEW")
    assert not job_level_covers("CAN_VIEW", "CAN_MANAGE_RUN")
    assert not job_level_covers("", "CAN_VIEW")


def test_body_and_command():
    assert job_grant_body(SP, "CAN_VIEW") == {"access_control_list": [
        {"service_principal_name": SP, "permission_level": "CAN_VIEW"}]}
    cmd = job_grant_command("42", SP, "CAN_VIEW")
    assert cmd.startswith("databricks permissions update jobs 42 --json '")
    assert json.loads(cmd.split("--json '", 1)[1].rstrip("'")) == job_grant_body(SP, "CAN_VIEW")


def test_job_yaml_has_no_monitor_permissions():
    # An entry with an empty monitor_principal fails `bundle validate --strict` (CLI v1.33.0);
    # setup grants the jobs instead.
    for path in glob.glob(os.path.join(ROOT, "resources", "*.yml")):
        text = open(path).read()
        assert "service_principal_name: ${var.monitor_principal}" not in text, path


def test_setup_passes_level_and_grants_jobs():
    yml = open(os.path.join(ROOT, "resources", "setup_build_waves.job.yml")).read()
    assert "monitor_job_level: ${var.monitor_job_level}" in yml
    cells = json.load(open(os.path.join(ROOT, "src", "notebooks", "setup_build_waves_job.ipynb")))["cells"]
    src = "\n".join("".join(c["source"]) for c in cells)
    assert 'dbutils.widgets.text("monitor_job_level"' in src
    assert "monitor_job_plan(" in src and 'monitor_grants["jobs"]' in src
