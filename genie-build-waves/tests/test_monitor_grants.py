"""Tests for monitor_grants.py (least-privilege grants for the external monitor skill)."""

import json
import os
import sys
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "notebooks"))

from monitor_grants import (  # noqa: E402
    git_folder_of,
    grant_command,
    held_privileges,
    missing_grants,
    monitor_grant_plan,
    monitor_var_problems,
    principal_problem,
    repo_grant_body,
    repo_grant_command,
    repo_read_held,
    workspace_api_path,
)

PLAN = monitor_grant_plan("cat", "sch", "genie_build_monitor")


def test_plan_is_traversal_plus_read_on_the_one_skill():
    assert PLAN == [
        ("catalog", "cat", "USE_CATALOG"),
        ("schema", "cat.sch", "USE_SCHEMA"),
        ("skill", "cat.sch.genie_build_monitor", "READ_VOLUME"),
    ]
    # Never READ VOLUME on the schema (would cover every skill and volume in it)
    assert ("schema", "cat.sch", "READ_VOLUME") not in PLAN


def test_held_privileges_reads_dicts_and_sdk_objects_including_groups():
    as_dicts = [
        {"principal": "account users", "privileges": [{"privilege": "READ_METADATA", "inherited_from_name": "metastore"}]},
        {"principal": "monitor-group", "privileges": [{"privilege": "USE_CATALOG"}]},
    ]
    assert held_privileges(as_dicts) == {"READ_METADATA", "USE_CATALOG"}
    enum_like = SimpleNamespace(value="USE_SCHEMA")
    as_objects = [SimpleNamespace(principal="spn", privileges=[SimpleNamespace(privilege=enum_like)])]
    assert held_privileges(as_objects) == {"USE_SCHEMA"}
    assert held_privileges(None) == set()


def test_missing_grants_skips_held_and_all_privileges():
    held = {
        ("catalog", "cat"): {"USE_CATALOG"},
        ("schema", "cat.sch"): {"ALL_PRIVILEGES"},
    }
    assert missing_grants(PLAN, held) == [("skill", "cat.sch.genie_build_monitor", "READ_VOLUME")]
    assert missing_grants(PLAN, {}) == PLAN
    # READ_METADATA (granted to account users on the metastore) does not count as READ_VOLUME
    assert missing_grants(PLAN[2:], {PLAN[2][:2]: {"READ_METADATA"}}) == PLAN[2:]


def test_principal_problem():
    assert principal_problem("00000000-0000-4000-8000-000000000000") == ""
    assert principal_problem("monitor-agents") == ""
    assert principal_problem("someone@example.com") == ""  # UC grants accept users; the job grant does not
    assert "empty" in principal_problem("")
    assert "whitespace" in principal_problem(" abc")
    assert "placeholder" in principal_problem("<application id>")
    assert "placeholder" in principal_problem("${var.monitor_principal}")


def test_monitor_var_problems():
    spn = "00000000-0000-4000-8000-000000000000"
    assert monitor_var_problems({}) == []
    assert monitor_var_problems({"monitor_principal": ""}) == []
    assert monitor_var_problems({"monitor_principal": spn}) == []
    assert monitor_var_problems({"monitor_principal": spn, "monitor_job_level": "CAN_MANAGE_RUN"}) == []
    assert any("monitor_job_level" in p for p in monitor_var_problems({"monitor_job_level": "CAN_MANAGE"}))
    assert any("monitor_job_level" in p for p in monitor_var_problems({"monitor_job_level": "IS_OWNER"}))
    # A user or a group is a valid monitor principal (owner decision 2026-12-23).
    assert monitor_var_problems({"monitor_principal": "someone@example.com"}) == []
    assert monitor_var_problems({"monitor_principal": "build-monitors"}) == []
    assert any("placeholder" in p for p in monitor_var_problems({"monitor_principal": "<application id>"}))


def test_grant_command_is_valid_cli_json():
    cmd = grant_command("skill", "cat.sch.genie_build_monitor", "READ_VOLUME", "abc")
    assert cmd.startswith("databricks grants update skill cat.sch.genie_build_monitor --json '")
    body = json.loads(cmd.split("--json '", 1)[1].rstrip("'"))
    assert body == {"changes": [{"principal": "abc", "add": ["READ_VOLUME"]}]}


# --- Build Git folder read access (backlog item 33) ---

SPN = "00000000-0000-4000-8000-000000000000"

# Shapes copied from real responses (2026-12-22): get-status of a Git folder root and of a
# subfolder, and GET /api/2.0/permissions/repos/<id> with inherited entries.
STATUS = {
    "/Users/me/build": {"object_type": "DIRECTORY", "object_id": 159535215546971,
                        "directory_info": {"is_git_folder": True}},
    "/Users/me/build/proj": {"object_type": "DIRECTORY", "object_id": 159535215547035,
                             "directory_info": {"is_git_folder": False}},
    "/Users/me": {"object_type": "DIRECTORY", "object_id": 1},
}
ACL = {
    "object_id": "/repos/159535215546971", "object_type": "repo",
    "access_control_list": [
        {"user_name": "me@example.com", "all_permissions": [
            {"permission_level": "CAN_MANAGE", "inherited": True, "inherited_from_object": ["/directories/3"]}]},
        {"group_name": "admins", "all_permissions": [
            {"permission_level": "CAN_MANAGE", "inherited": True, "inherited_from_object": ["/directories/"]}]},
    ],
}


def test_workspace_api_path_drops_fuse_prefix_and_trailing_slash():
    assert workspace_api_path("/Workspace/Users/me/build/proj/") == "/Users/me/build/proj"
    assert workspace_api_path("/Users/me/build") == "/Users/me/build"
    assert workspace_api_path("/WorkspaceX/a") == "/WorkspaceX/a"  # only the exact /Workspace prefix


def test_git_folder_of_walks_up_from_a_subfolder():
    calls = []

    def get_status(p):
        calls.append(p)
        return STATUS.get(p)

    assert git_folder_of("/Workspace/Users/me/build/proj", get_status) == ("/Users/me/build", "159535215546971")
    assert calls == ["/Users/me/build/proj", "/Users/me/build"]  # stops at the Git folder
    assert git_folder_of("/Users/me/build", STATUS.get) == ("/Users/me/build", "159535215546971")


def test_git_folder_of_accepts_repo_type_and_returns_none_outside_git():
    assert git_folder_of("/Repos/me/r/sub", {"/Repos/me/r": {"object_type": "REPO", "object_id": 7}}.get) == ("/Repos/me/r", "7")
    assert git_folder_of("/Users/me/plain/x", lambda p: None) is None
    assert git_folder_of("/Users/me", STATUS.get) is None


def test_repo_read_held_direct_group_inherited_and_none():
    assert repo_read_held(ACL, SPN) == ""  # not listed, groups unknown
    assert repo_read_held(ACL, SPN, ["admins"]) == "CAN_MANAGE"  # inherited group entry counts
    direct = {"access_control_list": ACL["access_control_list"] + [
        {"service_principal_name": SPN, "all_permissions": [{"permission_level": "CAN_READ", "inherited": False}]}]}
    assert repo_read_held(direct, SPN) == "CAN_READ"
    both = {"access_control_list": direct["access_control_list"] + [
        {"group_name": "monitors", "all_permissions": [{"permission_level": "CAN_EDIT"}]}]}
    assert repo_read_held(both, SPN, ["monitors"]) == "CAN_EDIT"  # highest level wins
    assert repo_read_held({"access_control_list": [{"service_principal_name": SPN, "all_permissions": [
        {"permission_level": "SOMETHING_ELSE"}]}]}, SPN) == ""
    assert repo_read_held(None, SPN) == ""


def test_repo_grant_body_and_command_add_one_read_entry():
    assert repo_grant_body(SPN) == {"access_control_list": [
        {"service_principal_name": SPN, "permission_level": "CAN_READ"}]}
    cmd = repo_grant_command("159535215546971", SPN)
    assert cmd.startswith("databricks permissions update repos 159535215546971 --json '")
    assert json.loads(cmd.split("--json '", 1)[1].rstrip("'")) == repo_grant_body(SPN)
