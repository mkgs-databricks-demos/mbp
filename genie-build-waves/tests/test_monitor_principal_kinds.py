"""monitor_principal can be a service principal, a user or a group (owner decision 2026-12-23)."""
import json
import os

import pytest

from monitor_grants import (acl_entry_matches, acl_principal_key, job_grant_body, job_grant_command,
                            job_level_held, principal_groups_query, principal_kind, repo_grant_body,
                            repo_grant_command, repo_read_held)

SP = "11111111-2222-3333-4444-555555555555"
USER = "monitor.bot@example.com"
GROUP = "build-monitors"
ROOT = os.path.join(os.path.dirname(__file__), "..")


@pytest.mark.parametrize("principal, kind, key", [
    (SP, "service_principal", "service_principal_name"),
    (SP.upper(), "service_principal", "service_principal_name"),
    (USER, "user", "user_name"),
    (GROUP, "group", "group_name"),
    ("11111111-2222-3333-4444-55555555555", "group", "group_name"),  # not a UUID
    ("gggggggg-2222-3333-4444-555555555555", "group", "group_name"),  # not hex
])
def test_kind_and_acl_key(principal, kind, key):
    assert principal_kind(principal) == kind
    assert acl_principal_key(principal) == key


def test_groups_query_per_kind():
    assert principal_groups_query(SP) == ("service_principals", f'applicationId eq "{SP}"')
    assert principal_groups_query(USER) == ("users", f'userName eq "{USER}"')
    assert principal_groups_query(GROUP) is None


@pytest.mark.parametrize("principal", [SP, USER, GROUP])
def test_grant_bodies_use_the_principal_field(principal):
    key = acl_principal_key(principal)
    assert repo_grant_body(principal) == {"access_control_list": [{key: principal, "permission_level": "CAN_READ"}]}
    assert job_grant_body(principal, "CAN_VIEW") == {"access_control_list": [{key: principal, "permission_level": "CAN_VIEW"}]}
    for cmd in (repo_grant_command("9", principal), job_grant_command("9", principal, "CAN_VIEW")):
        body = json.loads(cmd.split("--json '", 1)[1].rstrip("'"))
        assert body["access_control_list"][0][key] == principal


def _acl(*entries):
    return {"access_control_list": list(entries)}


def test_group_principal_matches_its_own_entry_only_by_group_name():
    acl = _acl({"group_name": GROUP, "all_permissions": [{"permission_level": "CAN_READ"}]})
    assert repo_read_held(acl, GROUP) == "CAN_READ"
    # A user or service principal with the same string is not the group.
    assert repo_read_held(_acl({"user_name": GROUP, "all_permissions": [{"permission_level": "CAN_READ"}]}), GROUP) == ""
    job_acl = _acl({"group_name": GROUP, "all_permissions": [{"permission_level": "CAN_MANAGE_RUN", "inherited": True}]})
    assert job_level_held(job_acl, GROUP) == "CAN_MANAGE_RUN"


def test_user_principal_matches_direct_and_group_entries():
    acl = _acl({"user_name": USER, "all_permissions": [{"permission_level": "CAN_VIEW"}]},
               {"group_name": "ops", "all_permissions": [{"permission_level": "CAN_MANAGE_RUN"}]})
    assert job_level_held(acl, USER) == "CAN_VIEW"
    assert job_level_held(acl, USER, ["ops"]) == "CAN_MANAGE_RUN"
    assert repo_read_held(_acl({"service_principal_name": USER, "all_permissions": [
        {"permission_level": "CAN_READ"}]}), USER) == ""


def test_service_principal_does_not_match_a_user_entry():
    assert not acl_entry_matches({"user_name": SP}, SP)
    assert acl_entry_matches({"service_principal_name": SP}, SP)
    assert acl_entry_matches({"group_name": "ops"}, SP, ["ops"])


def test_setup_looks_up_groups_by_principal_kind():
    with open(os.path.join(ROOT, "src", "notebooks", "setup_build_waves_job.ipynb")) as f:
        src = "".join("".join(c["source"]) for c in json.load(f)["cells"])
    assert "principal_groups_query(monitor_principal)" in src
    assert "applicationId eq" not in src  # no service-principal-only lookup left in setup
    assert src.count("_monitor_groups)") == 2  # Git folder and job grants share the lookup
