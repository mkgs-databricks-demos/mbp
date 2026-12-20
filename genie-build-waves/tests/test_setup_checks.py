"""Setup checks: monitor read access on the Git folder (backlog item 33) and the git-ignored
status folder (build-2 observation 16)."""

import json

import pytest

import gitignore_check as gi
import monitor_grants as mg

SP = "72bab3e9-303d-4443-b43e-9eaab474d8bb"

# Shape of GET /api/2.0/permissions/repos/<id>, recorded 2026-12-20 on the bakehouse2 child Git
# folder after the owner's hand grant (display names kept, nothing else).
ACL_GRANTED = {"access_control_list": [
    {"service_principal_name": SP, "display_name": "mkgs-devin",
     "all_permissions": [{"permission_level": "CAN_READ", "inherited": False}]},
    {"user_name": "owner@example.com", "all_permissions": [{"permission_level": "CAN_MANAGE", "inherited": True}]},
    {"group_name": "admins", "all_permissions": [{"permission_level": "CAN_MANAGE", "inherited": True}]},
]}
# A Git folder the owner created: owner and admins only (the mbp folder, same day).
ACL_OWNER_ONLY = {"access_control_list": ACL_GRANTED["access_control_list"][1:]}


# --- item 33: Git folder grant ---

@pytest.mark.parametrize("principal,key", [
    (SP, "service_principal_name"), (SP.upper(), "service_principal_name"),
    ("someone@example.com", "user_name"), ("build-monitors", "group_name"),
    ("72bab3e9-303d-4443-b43e", "group_name"),
])
def test_folder_acl_key(principal, key):
    assert mg.folder_acl_key(principal) == key


def test_folder_access_held_on_recorded_acls():
    assert mg.folder_access_held(ACL_GRANTED, SP) == "CAN_READ"
    assert mg.folder_access_held(ACL_OWNER_ONLY, SP) is None
    assert mg.folder_access_held(ACL_GRANTED, "owner@example.com") == "CAN_MANAGE"  # inherited counts
    assert mg.folder_access_held({}, SP) is None and mg.folder_access_held(None, SP) is None


def test_folder_access_takes_the_highest_read_level():
    acl = {"access_control_list": [{"service_principal_name": SP, "all_permissions": [
        {"permission_level": "CAN_READ"}, {"permission_level": "CAN_EDIT", "inherited": True}]}]}
    assert mg.folder_access_held(acl, SP) == "CAN_EDIT"


def test_folder_access_ignores_other_principals_and_unknown_levels():
    acl = {"access_control_list": [
        {"group_name": SP, "all_permissions": [{"permission_level": "CAN_READ"}]},  # wrong field
        {"service_principal_name": SP, "all_permissions": [{"permission_level": "IS_OWNER"}]},
    ]}
    assert mg.folder_access_held(acl, SP) is None


def test_folder_grant_is_can_read_only():
    body = mg.folder_grant_body(SP)
    assert body == {"access_control_list": [{"service_principal_name": SP, "permission_level": "CAN_READ"}]}
    cmd = mg.folder_grant_command(159535215544795, SP)
    assert cmd.startswith("databricks repos update-permissions 159535215544795 --json '")
    assert json.loads(cmd.split("--json ", 1)[1].strip("'")) == body


# --- observation 16: status folder git-ignored ---

@pytest.mark.parametrize("text,ignored", [
    (".build-status/\n", True),
    (".build-status\n", True),
    ("/.build-status/\n", True),
    ("**/.build-status/\n", True),
    (".build-*/\n", True),
    ("*.pyc\n.databricks/\n", False),
    ("", False),
    ("# .build-status/\n", False),
    (".build-status/\n!.build-status/\n", False),  # last rule wins
    (".build-status/\n# note\n\n", True),
])
def test_status_dir_at_the_git_root(text, ignored):
    r = gi.status_dir_check("/W/repo", "/W/repo", ".build-status", {"": text})
    assert r["ok"] is ignored and r["path"] == ".build-status"
    if not ignored:
        assert "`.build-status/`" in r["action"] and ".gitignore" in r["action"]


def test_bakehouse2_layout_project_gitignore():
    # build_root is a project folder inside a monorepo Git folder; only the project's own
    # .gitignore names the status folder (the owner's fix in the child build).
    gitignores = {"": ".databricks/\n", "customer-path/bakehouse2": ".build-status/\n"}
    r = gi.status_dir_check("/W/mbp-bakehouse2", "/W/mbp-bakehouse2/customer-path/bakehouse2", ".build-status", gitignores)
    assert r["ok"] and r["path"] == "customer-path/bakehouse2/.build-status"
    assert r["rule"]["gitignore"] == "customer-path/bakehouse2/.gitignore"


def test_bakehouse2_layout_before_the_fix():
    r = gi.status_dir_check("/W/mbp-bakehouse2", "/W/mbp-bakehouse2/customer-path/bakehouse2", ".build-status",
                            {"": ".databricks/\n"})
    assert not r["ok"] and "customer-path/bakehouse2/.gitignore" in r["action"]


def test_root_rule_without_slash_matches_at_any_depth():
    assert gi.status_dir_check("/W/r", "/W/r/a/b", ".build-status", {"": ".build-status/\n"})["ok"]


def test_anchored_root_rule_does_not_match_deeper():
    assert not gi.status_dir_check("/W/r", "/W/r/a", ".build-status", {"": "/.build-status/\n"})["ok"]
    assert gi.status_dir_check("/W/r", "/W/r/a", ".build-status", {"": "a/.build-status/\n"})["ok"]


def test_ignored_parent_folder_covers_the_status_dir():
    r = gi.status_dir_check("/W/r", "/W/r/out/proj", ".build-status", {"": "out/\n"})
    assert r["ok"] and r["rule"]["path"] == "out"


def test_deeper_negation_overrides_shallower_rule():
    gitignores = {"": ".build-status/\n", "proj": "!.build-status/\n"}
    assert not gi.status_dir_check("/W/r", "/W/r/proj", ".build-status", gitignores)["ok"]


def test_negation_cannot_reinclude_inside_an_ignored_folder():
    gitignores = {"": "proj/\n", "proj": "!.build-status/\n"}
    assert gi.status_dir_check("/W/r", "/W/r/proj", ".build-status", gitignores)["ok"]


def test_custom_status_dir_and_file_only_rule():
    assert gi.status_dir_check("/W/r", "/W/r", "state/runs", {"": "state/\n"})["ok"]
    assert gi.ignore_rule("notes.md", {"": "notes.md/\n"}, is_dir=False) is None  # dir-only rule


def test_build_root_outside_the_git_folder():
    r = gi.status_dir_check("/W/repo", "/W/other", ".build-status", {})
    assert not r["ok"] and "not inside" in r["action"]


def test_gitignore_folders_lists_every_parent():
    assert gi.gitignore_folders("customer-path/bakehouse2/.build-status") == ["", "customer-path", "customer-path/bakehouse2"]


@pytest.mark.parametrize("pattern,path,hit", [
    ("*.json", "a/b.json", True), ("a/*.json", "a/b/c.json", False), ("a/**/c.json", "a/b/x/c.json", True),
    ("a/**", "a/b", True), ("[._]build-status/", ".build-status", True), ("build-?tatus", "build-status", True),
    ("\\#x", "#x", True),
])
def test_glob_forms(pattern, path, hit):
    assert (gi.ignore_rule(path, {"": pattern + "\n"}) is not None) is hit


def _setup_cells():
    import ast
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "src", "notebooks", "setup_build_waves_job.ipynb")
    with open(path) as f:
        nb = json.load(f)
    out = []
    for c in nb["cells"]:
        if c.get("cell_type") != "code":
            continue
        src = "".join(c["source"])
        if src.lstrip().startswith("%"):
            continue
        out.append(ast.parse(src))
    return out


def test_monitor_grants_results_are_assigned_by_one_cell_only():
    """The summary's `monitor_grants` is the UC grant results; the task graph cell once rebound
    the name to the grants file, so the summary reported the file (null) instead."""
    import ast
    assigning = []
    for i, tree in enumerate(_setup_cells()):
        for node in ast.walk(tree):
            targets = node.targets if isinstance(node, ast.Assign) else [getattr(node, "target", None)]
            if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)) and any(
                    isinstance(t, ast.Name) and t.id == "monitor_grants" for t in targets):
                assigning.append(i)
    assert len(set(assigning)) == 1, assigning
