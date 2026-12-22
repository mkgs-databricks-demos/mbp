"""Tests for setup_project (build-1 R6, build-2 session 51): SDK setup, project prerequisites,
overrides, vars file, deploy guard, skill probe, scaffold commit check.

Fake clients only; every file is written under pytest's tmp_path.
"""

from __future__ import annotations

import io
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from conftest import FakeNotFound, FakeWorkspaceClient

from genie_ontology_modeled_knowledge_sdk import pages
from genie_ontology_modeled_knowledge_sdk import setup_project as sp

USER = "jane.doe@example.com"
SPN_APP_ID = "72bab3e9-0000-4000-8000-000000000001"
SDK_VOLUME = "/Volumes/cat_a/dev_jane_doe_ontology_sdk/sdk_wheels"
SDK_ROOT = Path(__file__).resolve().parents[1]
NB = SDK_ROOT / "notebooks"


class SetupFakeWorkspace(FakeWorkspaceClient):
    """Adds grants, warehouses, Git folders, skills and Pages to the shared fake."""

    def __init__(
        self,
        *,
        privileges=None,
        warehouses=None,
        repos=None,
        skills=None,
        grants_error=False,
        principals=None,
        repo_kind="REPO",
        repos_get_fails=False,
        skill_error=None,
        state_paths=(),
        **kw,
    ):
        super().__init__(**kw)
        # name -> "user" | "Group" (account) | "WorkspaceGroup" | "service_principal"
        known = (
            principals
            if principals is not None
            else {
                "readers-acct": "Group",
                "curators-acct": "Group",
                "admins": "WorkspaceGroup",
                USER: "user",
                SPN_APP_ID: "service_principal",
            }
        )
        self._privs = privileges or {}  # (type, full_name) -> set of privileges
        self._grants_error = grants_error
        whs = warehouses if warehouses is not None else {"wh1": "RUNNING"}
        repo_map = repos or {}  # git folder path -> branch
        skill_list = list(skills or [])
        outer = self

        class _Grants:
            def get_effective(self, securable_type, full_name, principal=None, **_):
                if outer._grants_error:
                    raise PermissionError("cannot read grants")
                privs = outer._privs.get((securable_type, full_name), set())
                return SimpleNamespace(
                    privilege_assignments=[
                        SimpleNamespace(principal=principal, privileges=[SimpleNamespace(privilege=p) for p in privs])
                    ]
                )

        class _Warehouses:
            def get(self, wid):
                if wid not in whs:
                    raise FakeNotFound(f"warehouse {wid} does not exist")
                return SimpleNamespace(id=wid, name=f"wh-{wid}", state=whs[wid])

        ids = {path: i for i, path in enumerate(repo_map, 1)}

        states = set(state_paths)

        class _Workspace:
            def get_status(self, path):
                if path in ids:
                    # Some workspaces return DIRECTORY for Git folders (B3).
                    return SimpleNamespace(object_type=repo_kind, object_id=ids[path])
                if path in states:
                    return SimpleNamespace(object_type="DIRECTORY", object_id=900)
                if any(r.startswith(path + "/") or path.startswith(r + "/") for r in repo_map):
                    return SimpleNamespace(object_type="DIRECTORY", object_id=0)
                raise FakeNotFound(path)

        class _Repos:
            def get(self, rid):
                if repos_get_fails:
                    raise FakeNotFound(f"repo {rid} does not exist")
                path = next(p for p, i in ids.items() if i == rid)
                return SimpleNamespace(path=path, branch=repo_map[path])

            def list(self, path_prefix="", **_):
                return [
                    SimpleNamespace(path="/Workspace" + p, branch=b)
                    for p, b in repo_map.items()
                    if p.startswith(path_prefix)
                ]

        class _Gateway:
            def list_skills(self, parent):
                prefix = parent.removeprefix("schemas/") + "."
                return [SimpleNamespace(name=f"skills/{s}") for s in skill_list if s.startswith(prefix)]

            def get_skill(self, name):
                if skill_error is not None:
                    raise skill_error
                if name.removeprefix("skills/") not in skill_list:
                    raise FakeNotFound(f"skill {name} does not exist")
                return SimpleNamespace(name=name)

        def _download(path):
            return SimpleNamespace(contents=io.BytesIO(b"---\nname: x\n---\n# skill\n"))

        class _Api:
            def do(self, method, path, query=None):
                if "domains/missing" in str(query):
                    raise FakeNotFound("domain not found")
                if "domains/taken" in str(query):
                    return {"pages": [{"name": "pages/p1", "domain": "domains/taken", "display_name": "Customer"}]}
                return {"pages": []}

        def _lister(kind_ok):
            def _list(filter="", **_):
                name = filter.split('"')[1] if '"' in filter else ""
                kind = known.get(name)
                if kind is None or not kind_ok(kind):
                    return []
                return [SimpleNamespace(meta=SimpleNamespace(resource_type=kind))]

            return SimpleNamespace(list=_list)

        self.service_principals = _lister(lambda k: k == "service_principal")
        self.users = _lister(lambda k: k == "user")
        self.groups = _lister(lambda k: k in ("Group", "WorkspaceGroup"))
        self.grants = _Grants()
        self.warehouses = _Warehouses()
        self.workspace = _Workspace()
        self.repos = _Repos()
        self.ai_gateway = _Gateway()
        self.files.download = _download
        self.api_client = _Api()
        self.current_user = SimpleNamespace(me=lambda: SimpleNamespace(user_name=USER))


def _ws(**kw) -> SetupFakeWorkspace:
    base = dict(
        data={"cat_a": {"dev_jane_doe_ontology_sdk": []}},
        privileges={("catalog", "cat_a"): {"CREATE_SCHEMA", "USE_CATALOG"}},
        repos={"/Users/jane.doe@example.com/repo": "jd-genie-feature"},
        skills=[f"cat_a.dev_jane_doe_ontology_sdk.{i}" for i in sp.DEFAULT_SKILL_IDS],
        volume_dirs={f"{SDK_VOLUME}/.internal": ["genie_ontology_modeled_knowledge_sdk-0.1.0-py3-none-any.whl"]},
    )
    base.update(kw)
    return SetupFakeWorkspace(**base)


def _project(tmp_path: Path, **kw) -> dict:
    d = dict(
        project_dir=str(tmp_path / "proj"),
        catalog="cat_a",
        schema_name="ontology_sales",
        warehouse_id="wh1",
        readers="readers-acct, " + SPN_APP_ID,
        curators=["curators-acct"],
        source_catalog="samples",
        source_schema="tpch",
        user_name=USER,
        sdk_volume_path=SDK_VOLUME,
        sdk_version="0.1.0",
        skills_catalog="cat_a",
        skills_schema="dev_jane_doe_ontology_sdk",
        branch="jd-genie-feature",
    )
    d.update(kw)
    return d


def _read(p: Path) -> dict:
    return json.loads(p.read_text())


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def test_dev_prefix_and_resolve_schema():
    assert sp.dev_prefix("Jane.Doe-X@example.com") == "dev_jane_doe_x_"
    assert sp.resolve_schema("ontology", "dev", USER) == "dev_jane_doe_ontology"
    assert sp.resolve_schema("ontology", "prd", USER) == "ontology"
    with pytest.raises(ValueError):
        sp.resolve_schema("ontology", "dev", "")


def test_derive_sources():
    assert sp.derive_sources({"source_tables": ["samples.tpch.orders"]}) == ("samples", "tpch")
    assert sp.derive_sources({"source_schemas": ["c.s"], "source_catalog_for_reads": "x"}) == ("x", "s")
    assert sp.derive_sources({"source_catalogs": ["c"]}) == ("c", "")


def test_unknown_inputs_rejected(tmp_path):
    with pytest.raises(ValueError, match="unknown project inputs"):
        sp.write_overrides(tmp_path, {**_project(tmp_path), "bogus": 1})


# ---------------------------------------------------------------------------
# SDK setup
# ---------------------------------------------------------------------------


def test_setup_sdk_new_schema_writes_overrides(tmp_path):
    res = sp.setup_sdk(_ws(), tmp_path, {"catalog": "cat_a", "warehouse_id": "wh1", "user_name": USER})
    assert res.ok, res.to_dict()
    assert res.target == "dev"
    path = tmp_path / ".databricks/bundle/dev/variable-overrides.json"
    assert _read(path) == {"sdk_catalog": "cat_a", "sdk_schema": "ontology_sdk", "warehouse_id": "wh1"}
    assert any("bundle deploy -t dev" in c for c in res.commands)
    assert any("publish_skills" in c for c in res.commands)
    # second run: nothing changes
    again = sp.setup_sdk(_ws(), tmp_path, {"catalog": "cat_a", "warehouse_id": "wh1", "user_name": USER})
    assert again.overrides.action == "unchanged"


def test_setup_sdk_prod_defaults_to_bundle_readers(tmp_path):
    # No readers: the bundle default applies (account users in prod), so no grants in the overrides.
    inputs = {"catalog": "cat_a", "warehouse_id": "wh1", "target": "prod", "user_name": USER}
    res = sp.setup_sdk(_ws(), tmp_path, inputs)
    assert res.ok, res.to_dict()
    assert "sdk_schema_grants" not in _read(tmp_path / ".databricks/bundle/prod/variable-overrides.json")


def test_setup_sdk_readers_become_grant_lists(tmp_path):
    inputs = {
        "catalog": "cat_a",
        "warehouse_id": "wh1",
        "user_name": USER,
        "readers": f"{USER}, readers-acct, {SPN_APP_ID}",
    }
    res = sp.setup_sdk(_ws(), tmp_path, inputs)
    assert res.ok, res.to_dict()
    data = _read(tmp_path / ".databricks/bundle/dev/variable-overrides.json")
    assert data["sdk_schema_grants"] == [
        {"principal": p, "privileges": ["USE_SCHEMA"]} for p in (USER, "readers-acct", SPN_APP_ID)
    ]
    assert data["sdk_volume_grants"][2] == {"principal": SPN_APP_ID, "privileges": ["READ_VOLUME"]}


def test_setup_sdk_rejects_workspace_local_group(tmp_path):
    inputs = {"catalog": "cat_a", "warehouse_id": "wh1", "user_name": USER, "readers": "admins"}
    res = sp.setup_sdk(_ws(), tmp_path, inputs)
    assert not res.ok and res.overrides is None
    bad = [c for c in res.checks if c.name == "principal:admins"]
    assert bad and bad[0].status == sp.ACTION and "account-level" in bad[0].detail


def test_principal_helpers():
    assert sp.parse_principals(" a, b\nb , ,c ") == ["a", "b", "c"]
    assert sp.principal_kind(SPN_APP_ID) == "service_principal"
    assert sp.principal_kind(USER) == "user"
    assert sp.principal_kind("account users") == "group"
    assert sp.agent_permissions([USER, "readers-acct", SPN_APP_ID], ["curators-acct"]) == [
        {"level": "CAN_RUN", "user_name": USER},
        {"level": "CAN_RUN", "group_name": "readers-acct"},
        {"level": "CAN_RUN", "service_principal_name": SPN_APP_ID},
        {"level": "CAN_EDIT", "group_name": "curators-acct"},
    ]
    checks = {c.name: c.status for c in sp.check_principals(_ws(), ["account users", "nobody-group", SPN_APP_ID])}
    assert checks == {
        "principal:account users": sp.PASS,
        "principal:nobody-group": sp.ACTION,
        f"principal:{SPN_APP_ID}": sp.PASS,
    }


def test_setup_sdk_existing_schema_mode(tmp_path):
    ws = _ws(data={"cat_a": {"shared": []}}, privileges={("schema", "cat_a.shared"): {"CREATE_VOLUME"}})
    inputs = {
        "catalog": "cat_a",
        "schema": "shared",
        "schema_mode": "existing",
        "warehouse_id": "wh1",
        "readers": ["readers-acct"],
        "user_name": USER,
    }
    res = sp.setup_sdk(ws, tmp_path, inputs)
    assert res.ok, res.to_dict()
    assert res.target == "prod_existing_schema"
    assert _read(tmp_path / ".databricks/bundle/prod_existing_schema/variable-overrides.json") == {
        "sdk_catalog": "cat_a",
        "sdk_schema": "shared",
        "warehouse_id": "wh1",
        "sdk_schema_grants": [{"principal": "readers-acct", "privileges": ["USE_SCHEMA"]}],
        "sdk_volume_grants": [{"principal": "readers-acct", "privileges": ["READ_VOLUME"]}],
    }


def test_setup_sdk_existing_schema_missing(tmp_path):
    inputs = {"catalog": "cat_a", "schema": "nope", "schema_mode": "existing", "warehouse_id": "wh1", "user_name": USER}
    res = sp.setup_sdk(_ws(), tmp_path, inputs)
    assert not res.ok and res.overrides is None
    assert not (tmp_path / ".databricks").exists()


def test_setup_sdk_refuses_missing_catalog(tmp_path):
    res = sp.setup_sdk(_ws(), tmp_path, {"catalog": "no_such", "warehouse_id": "wh1", "user_name": USER})
    assert not res.ok
    assert res.overrides is None and res.commands == []
    assert any(c.name == "catalog" and c.status == sp.ACTION for c in res.checks)
    assert not (tmp_path / ".databricks").exists()


def test_setup_sdk_refuses_without_create_schema(tmp_path):
    res = sp.setup_sdk(_ws(privileges={}), tmp_path, {"catalog": "cat_a", "warehouse_id": "wh1", "user_name": USER})
    assert not res.ok and any(c.name == "create_schema" for c in res.checks if c.status == sp.ACTION)
    res = sp.setup_sdk(_ws(grants_error=True), tmp_path, {"catalog": "cat_a", "warehouse_id": "wh1", "user_name": USER})
    assert not res.ok  # unknown grants are reported, not assumed


def test_setup_sdk_mode_target_mismatch(tmp_path):
    res = sp.setup_sdk(
        _ws(), tmp_path, {"catalog": "cat_a", "warehouse_id": "wh1", "schema_mode": "existing", "target": "dev"}
    )
    assert not res.ok and "does not fit" in res.checks[0].detail


def test_setup_sdk_keeps_edited_overrides_without_force(tmp_path):
    inputs = {"catalog": "cat_a", "warehouse_id": "wh1", "user_name": USER}
    sp.setup_sdk(_ws(), tmp_path, inputs)
    path = tmp_path / ".databricks/bundle/dev/variable-overrides.json"
    path.write_text(json.dumps({"sdk_catalog": "edited"}))
    res = sp.setup_sdk(_ws(), tmp_path, inputs)
    assert res.overrides.action == "skipped" and not res.ok
    assert _read(path) == {"sdk_catalog": "edited"}
    res = sp.setup_sdk(_ws(), tmp_path, inputs, force=True)
    assert res.overrides.action == "overwritten" and _read(path)["sdk_catalog"] == "cat_a"


# ---------------------------------------------------------------------------
# Project overrides
# ---------------------------------------------------------------------------


def test_write_overrides_both_files_match(tmp_path):
    inputs = _project(tmp_path)
    results = sp.write_overrides(inputs["project_dir"], inputs)
    assert [r.action for r in results] == ["written", "written"]
    root = Path(inputs["project_dir"])
    mv = _read(root / "ontology-metric-views/.databricks/bundle/dev/variable-overrides.json")
    ag = _read(root / "ontology-genie-agents/.databricks/bundle/dev/variable-overrides.json")
    assert mv["catalog"] == ag["catalog"] == "cat_a"
    assert ag["schema"] == "dev_jane_doe_" + mv["schema_name"]
    assert mv["warehouse_id"] == ag["warehouse_id"] == "wh1"
    assert mv["sdk_volume_path"] == SDK_VOLUME and mv["sdk_version"] == "0.1.0"
    assert (mv["source_catalog"], mv["source_schema"]) == ("samples", "tpch")
    assert mv["schema_grants"] == [
        {"principal": p, "privileges": ["USE_SCHEMA", "SELECT"]} for p in ("readers-acct", SPN_APP_ID)
    ]
    assert ag["agent_permissions"] == [
        {"level": "CAN_RUN", "group_name": "readers-acct"},
        {"level": "CAN_RUN", "service_principal_name": SPN_APP_ID},
        {"level": "CAN_EDIT", "group_name": "curators-acct"},
    ]


def test_write_overrides_without_readers_keeps_bundle_defaults(tmp_path):
    inputs = _project(tmp_path, readers="", curators="")
    sp.write_overrides(inputs["project_dir"], inputs)
    root = Path(inputs["project_dir"])
    assert "schema_grants" not in _read(root / "ontology-metric-views/.databricks/bundle/dev/variable-overrides.json")
    agents = _read(root / "ontology-genie-agents/.databricks/bundle/dev/variable-overrides.json")
    assert "agent_permissions" not in agents


def test_write_overrides_dashboard_defaults(tmp_path):
    """B21/D5: viewer data access is written; no run-as and no extra grants unless asked for."""
    inputs = _project(tmp_path)
    sp.write_overrides(inputs["project_dir"], inputs)
    ag = _read(Path(inputs["project_dir"]) / "ontology-genie-agents/.databricks/bundle/dev/variable-overrides.json")
    assert ag["dashboard_data_access"] == {"mode": "viewer", "embed_credentials": False}
    assert "dashboard_run_as" not in ag and "dashboard_permissions" not in ag
    assert "dashboard_publish" not in ag


def test_write_overrides_dashboard_owner_run_as_and_viewers(tmp_path):
    inputs = _project(
        tmp_path, dashboard_data_access="Owner", dashboard_run_as=SPN_APP_ID, dashboard_viewers="readers-acct, " + USER
    )
    sp.write_overrides(inputs["project_dir"], inputs)
    ag = _read(Path(inputs["project_dir"]) / "ontology-genie-agents/.databricks/bundle/dev/variable-overrides.json")
    assert ag["dashboard_data_access"] == {"mode": "owner", "embed_credentials": True}
    assert sp.check_dashboard_data_access(ag["dashboard_data_access"]) == []
    assert ag["dashboard_run_as"] == SPN_APP_ID
    assert ag["dashboard_permissions"] == [
        {"level": "CAN_READ", "group_name": "readers-acct"},
        {"level": "CAN_READ", "user_name": USER},
    ]


def test_dashboard_data_access_validation(tmp_path):
    assert sp.dashboard_data_access() == {"mode": "viewer", "embed_credentials": False}
    with pytest.raises(ValueError, match="dashboard_data_access"):
        sp.dashboard_data_access("publisher")
    with pytest.raises(ValueError, match="dashboard_data_access"):
        sp.project_overrides(_project(tmp_path, dashboard_data_access="draft"))
    assert sp.check_dashboard_data_access({"mode": "owner"})  # embed_credentials missing
    assert sp.check_dashboard_data_access({"mode": "viewer", "embed_credentials": True})
    assert sp.check_dashboard_data_access("owner")


def test_write_overrides_prod_target_has_no_prefix(tmp_path):
    inputs = _project(tmp_path, bundle_target="prd", user_name="")
    sp.write_overrides(inputs["project_dir"], inputs)
    ag = _read(Path(inputs["project_dir"]) / "ontology-genie-agents/.databricks/bundle/prd/variable-overrides.json")
    assert ag["schema"] == "ontology_sales"


def test_write_overrides_second_run_no_change(tmp_path):
    inputs = _project(tmp_path)
    sp.write_overrides(inputs["project_dir"], inputs)
    files = sorted(Path(inputs["project_dir"]).rglob("variable-overrides.json"))
    before = {f: (f.read_bytes(), f.stat().st_mtime_ns) for f in files}
    again = sp.write_overrides(inputs["project_dir"], inputs)
    assert [r.action for r in again] == ["unchanged", "unchanged"]
    assert {f: (f.read_bytes(), f.stat().st_mtime_ns) for f in files} == before


def test_write_overrides_force(tmp_path):
    inputs = _project(tmp_path)
    sp.write_overrides(inputs["project_dir"], inputs)
    mv = Path(inputs["project_dir"]) / "ontology-metric-views/.databricks/bundle/dev/variable-overrides.json"
    edited = {**_read(mv), "catalog": "hand_edited"}
    mv.write_text(json.dumps(edited))
    kept = sp.write_overrides(inputs["project_dir"], inputs)
    assert [r.action for r in kept] == ["skipped", "unchanged"]
    assert _read(mv)["catalog"] == "hand_edited"
    forced = sp.write_overrides(inputs["project_dir"], inputs, force=True)
    assert [r.action for r in forced] == ["overwritten", "unchanged"]
    assert _read(mv)["catalog"] == "cat_a"


def test_write_overrides_whitespace_edit_is_unchanged(tmp_path):
    inputs = _project(tmp_path)
    sp.write_overrides(inputs["project_dir"], inputs)
    mv = Path(inputs["project_dir"]) / "ontology-metric-views/.databricks/bundle/dev/variable-overrides.json"
    mv.write_text(json.dumps(_read(mv)))  # compact formatting, same values
    assert sp.write_overrides(inputs["project_dir"], inputs)[0].action == "unchanged"


def test_write_overrides_requires_inputs(tmp_path):
    with pytest.raises(ValueError, match="warehouse_id"):
        sp.write_overrides(tmp_path, _project(tmp_path, warehouse_id=""))
    with pytest.raises(ValueError, match="sdk_volume_path"):
        sp.write_overrides(tmp_path, _project(tmp_path, sdk_volume_path=""))
    # vendored projects do not need the wheel location
    res = sp.write_overrides(tmp_path, _project(tmp_path, vendor=True, sdk_volume_path="", sdk_version=""))
    assert "sdk_volume_path" not in res[0].values


def test_missing_project_inputs():
    empty = {"project_dir": "", "catalog": "", "schema_name": "", "warehouse_id": ""}
    assert set(sp.missing_project_inputs(empty)) >= {
        "project_dir",
        "catalog",
        "schema_name",
        "warehouse_id",
        "user_name",
        "sdk_volume_path",
        "sdk_version",
    }


# ---------------------------------------------------------------------------
# Vars file, commands, checklist
# ---------------------------------------------------------------------------


def test_write_vars_file_outside_project(tmp_path):
    inputs = _project(tmp_path)
    vf = tmp_path / "vars" / "build-waves.vars.json"
    r = sp.write_vars_file(vf, inputs)
    assert r.action == "written"
    v = _read(vf)
    assert v["build_root"] == inputs["project_dir"]
    assert v["manifest_path"] == inputs["project_dir"] + "/docs/plans/waves.json"
    assert v["build_branch"] == "jd-genie-feature" and v["instance_suffix"] == "-proj"
    assert (v["skills_catalog"], v["skills_schema"]) == ("cat_a", "dev_jane_doe_ontology_sdk")
    assert sp.write_vars_file(vf, inputs).action == "unchanged"
    with pytest.raises(ValueError, match="outside the project"):
        sp.write_vars_file(Path(inputs["project_dir"]) / "docs/plans/vars.json", inputs)


def test_project_commands_and_checklist(tmp_path):
    inputs = _project(tmp_path, vars_file="/tmp/v.json", genie_build_waves_dir="/gbw")
    cmds = sp.project_commands(inputs)
    assert cmds[0].endswith("ontology-metric-views && databricks bundle validate --strict --target dev")
    assert any("deploy_instance.py --target dev --vars /tmp/v.json" in c for c in cmds)
    assert all("PYTHONPATH" not in c for c in cmds)
    overrides = sp.write_overrides(inputs["project_dir"], inputs)
    text = sp.checklist(
        {
            "checks": [sp.Check("catalog", sp.PASS, "ok"), sp.Check("skills", sp.ACTION, "publish")],
            "overrides": overrides,
            "commands": cmds,
        }
    )
    assert "- [x] catalog" in text and "- [ ] skills" in text
    assert "- [ ] genie-build-waves vars file" in text and "Owner steps" in text


# ---------------------------------------------------------------------------
# Prerequisites
# ---------------------------------------------------------------------------


def _by_name(checks):
    return {c.name: c for c in checks}


@pytest.fixture
def no_collisions(monkeypatch):
    """pages.title_collisions (session 53 contract) returning no titles; records its calls."""
    calls = []

    def _fake(client, domain_id, terms):
        calls.append((domain_id, list(terms)))
        return []

    monkeypatch.setattr(pages, "title_collisions", _fake, raising=False)
    return calls


def test_check_prereqs_all_pass(tmp_path, no_collisions):
    inputs = _project(tmp_path, project_dir="/Workspace/Users/jane.doe@example.com/repo/proj", pages_domain_id="d1")
    checks = _by_name(sp.check_prereqs(_ws(), inputs))
    assert {n: c.status for n, c in checks.items()} == {
        "catalog": "pass",
        "warehouse": "pass",
        "git_folder": "pass",
        "skills": "pass",
        "skill_load": "pass",
        "pages_domain": "pass",
        "page_titles": "pass",
        "bundle_state": "pass",
        "sdk_wheel": "pass",
        "scaffold_committed": "skip",  # not scaffolded on this machine
        "principal:readers-acct": "pass",
        f"principal:{SPN_APP_ID}": "pass",
        "principal:curators-acct": "pass",
    }
    assert no_collisions == [("domains/d1", [])]


def test_check_prereqs_reports_actions(tmp_path):
    ws = _ws(
        privileges={},
        warehouses={},
        repos={"/Users/jane.doe@example.com/repo": "main"},
        skills=["cat_a.dev_jane_doe_ontology_sdk.ontology_tuning"],
        volume_dirs={},
        principals={},
    )
    inputs = _project(tmp_path, project_dir="/Users/jane.doe@example.com/repo/proj", pages_domain_id="missing")
    checks = _by_name(sp.check_prereqs(ws, inputs))
    probes = {"skill_load": sp.SKIP, "bundle_state": sp.PASS, "scaffold_committed": sp.SKIP}
    assert {n: checks[n].status for n in probes} == probes
    assert "page_titles" not in checks  # domain not readable: no collision check
    assert all(c.status == sp.ACTION for n, c in checks.items() if n not in probes), checks
    assert "CREATE SCHEMA" in checks["catalog"].detail
    assert "'main'" in checks["git_folder"].detail
    assert "ontology_mv_synthesis" in checks["skills"].detail


def test_check_prereqs_not_git_and_vendor_and_no_domain(tmp_path):
    inputs = _project(tmp_path, project_dir="/Users/jane.doe@example.com/elsewhere", vendor=True)
    checks = _by_name(sp.check_prereqs(_ws(), inputs))
    assert checks["git_folder"].status == sp.ACTION
    assert checks["sdk_wheel"].status == sp.SKIP
    assert checks["pages_domain"].status == sp.SKIP


def test_check_prereqs_wrong_branch_and_missing_wheel_version(tmp_path):
    inputs = _project(tmp_path, project_dir="/Users/jane.doe@example.com/repo", branch="other", sdk_version="9.9.9")
    checks = _by_name(sp.check_prereqs(_ws(), inputs))
    assert "expected 'other'" in checks["git_folder"].detail
    assert checks["sdk_wheel"].status == sp.ACTION and "9.9.9" in checks["sdk_wheel"].detail


# ---------------------------------------------------------------------------
# Build-2 session 51: B3, B4, B5, B6, B7, B11, B15, B40
# ---------------------------------------------------------------------------

REPO = "/Users/jane.doe@example.com/repo"


def test_git_folder_directory_object_b3(tmp_path):
    inputs = _project(tmp_path, project_dir=f"/Workspace{REPO}/proj")
    # The workspace returns DIRECTORY for the Git folder; repos.get(object_id) knows it.
    checks = _by_name(sp.check_prereqs(_ws(repo_kind="DIRECTORY"), inputs))
    assert checks["git_folder"].status == sp.PASS and "jd-genie-feature" in checks["git_folder"].detail
    # repos.get fails: the repos list by path prefix finds it.
    checks = _by_name(sp.check_prereqs(_ws(repo_kind="DIRECTORY", repos_get_fails=True), inputs))
    assert checks["git_folder"].status == sp.PASS and REPO in checks["git_folder"].detail
    # A plain directory (no Git folder above it) still needs action.
    plain = _project(tmp_path, project_dir="/Users/jane.doe@example.com/elsewhere/proj")
    checks = _by_name(sp.check_prereqs(_ws(repo_kind="DIRECTORY", repos={}), plain))
    assert checks["git_folder"].status == sp.ACTION


def test_config_with_setup_inputs_reaches_scaffolded_config_b4(tmp_path, tpch_config):
    from genie_ontology_modeled_knowledge_sdk.scaffold import scaffold_project

    inputs = _project(tmp_path, pages_domain_id="abc123")
    cfg = sp.config_with_setup_inputs(tpch_config, inputs)
    assert cfg["pages_domain_id"] == "domains/abc123"
    assert cfg["skills"] == {"catalog": "cat_a", "schema": "dev_jane_doe_ontology_sdk"}
    assert "skills" not in tpch_config  # input not mutated
    target = tmp_path / "proj"
    scaffold_project(cfg, target, SDK_ROOT, project_name="proj", branch=inputs["branch"])
    written = _read(target / "sdk_config.json")
    assert written["pages_domain_id"] == "domains/abc123"
    assert written["skills"]["catalog"] == "cat_a" and written["skills"]["schema"] == "dev_jane_doe_ontology_sdk"
    # Empty inputs leave the config alone; existing skill ids are kept.
    keep = {**tpch_config, "skills": {"catalog": "x", "schema": "y", "ids": ["ontology_tuning"]}}
    out = sp.config_with_setup_inputs(keep, _project(tmp_path, skills_catalog="", pages_domain_id=""))
    assert out == keep
    out = sp.config_with_setup_inputs(keep, inputs)
    assert out["skills"]["ids"] == ["ontology_tuning"] and out["skills"]["catalog"] == "cat_a"


def test_inside_sdk_checkout_b4(tmp_path):
    assert sp.inside_sdk_checkout(NB)
    assert not sp.inside_sdk_checkout(tmp_path)
    assert sp.inside_sdk_checkout(tmp_path / "sdk" / "notebooks", tmp_path / "sdk")


def test_vars_file_monitor_and_skills_schema_options_b5(tmp_path):
    base = sp.vars_file_values(_project(tmp_path))
    assert set(base) == {
        "project_name",
        "instance_suffix",
        "build_root",
        "build_branch",
        "manifest_path",
        "skills_catalog",
        "skills_schema",
    }
    full = sp.vars_file_values(_project(tmp_path, monitor_principal=SPN_APP_ID, create_skills_schema=False))
    assert full == {
        **base,
        "monitor_principal": SPN_APP_ID,
        "monitor_job_level": "CAN_MANAGE_RUN",
        "create_skills_schema": "false",
    }
    level = sp.vars_file_values(_project(tmp_path, monitor_principal=USER, monitor_job_level="can_view"))
    assert level["monitor_job_level"] == "CAN_VIEW"
    vf = tmp_path / "vars" / "v.json"
    sp.write_vars_file(vf, _project(tmp_path, monitor_principal=SPN_APP_ID, create_skills_schema="true"))
    assert _read(vf)["create_skills_schema"] == "true" and _read(vf)["monitor_job_level"] == "CAN_MANAGE_RUN"
    with pytest.raises(ValueError, match="monitor_job_level"):
        sp.vars_file_values(_project(tmp_path, monitor_principal=USER, monitor_job_level="OWNER"))
    with pytest.raises(ValueError, match="create_skills_schema"):
        sp.vars_file_values(_project(tmp_path, create_skills_schema="maybe"))


def test_title_collisions_reported_b6(tmp_path, monkeypatch):
    seen = []

    def _fake(client, domain_id, terms):
        seen.append((domain_id, list(terms)))
        return ["Supplier", "Customer"]

    monkeypatch.setattr(pages, "title_collisions", _fake, raising=False)
    inputs = _project(tmp_path, project_dir=f"{REPO}/proj", pages_domain_id="domains/d1")
    checks = _by_name(sp.check_prereqs(_ws(), inputs))
    c = checks["page_titles"]
    assert c.status == sp.ACTION and "Customer, Supplier" in c.detail and "domains/d1" in c.detail
    # Terms are passed through to the pages contract.
    term = SimpleNamespace(term="Order")
    assert sp.check_title_collisions(_ws(), "domains/d1", "", terms=[term]).status == sp.ACTION
    assert seen[-1] == ("domains/d1", [term])
    # No pages_domain_id: no collision check at all.
    assert "page_titles" not in _by_name(sp.check_prereqs(_ws(), _project(tmp_path)))


def test_title_collisions_with_real_pages_contract_b6():
    # No monkeypatch: the session 53 pages.title_collisions through RestPagesClient(ws).
    c = sp.check_title_collisions(_ws(), "domains/taken", "", terms=["Customer", "Order"])
    assert c.status == sp.ACTION and "Customer" in c.detail and "Order" not in c.detail
    assert sp.check_title_collisions(_ws(), "domains/d1", "", terms=["Customer"]).status == sp.PASS


def test_title_collisions_none_and_errors_b6(tmp_path, monkeypatch, no_collisions):
    assert sp.check_title_collisions(_ws(), "domains/d1", str(tmp_path)).status == sp.PASS

    def _boom(client, domain_id, terms):
        raise RuntimeError("pages API down")

    monkeypatch.setattr(pages, "title_collisions", _boom)
    c = sp.check_title_collisions(_ws(), "domains/d1", str(tmp_path))
    assert c.status == sp.ACTION and "pages API down" in c.detail


CREATE_ONLY_PLAN = {
    "plan": {
        "resources.schemas.ontology": {"action": "create"},
        "resources.jobs.register_metric_views": {"action": "create"},
    }
}
OWN = ["schemas.ontology", "resources.jobs.register_metric_views"]


def _mv_project(tmp_path: Path, mode: str | None, relationship_file: bool) -> Path:
    root = tmp_path / "proj"
    (root / "docs" / "previews").mkdir(parents=True)
    (root / "ontology-metric-views" / "relationships").mkdir(parents=True)
    if mode is not None:
        caps = {"modes": {"mv_relationships": mode}}
        (root / "docs" / "previews" / "capabilities.json").write_text(json.dumps(caps))
    if relationship_file:
        (root / "ontology-metric-views" / "relationships" / "d.yml").write_text("relationships: []\n")
    return root


@pytest.mark.parametrize(
    ("mode", "relationship_file", "expected"),
    [
        ("apply", True, "true"),
        ("apply", False, "false"),
        ("suggest", True, "false"),
        ("off", True, "false"),
        (None, True, "false"),
    ],
)
def test_metric_views_deploy_args(tmp_path, mode, relationship_file, expected):
    # Build 2 observation 29: one helper decides the variable for every metric view deploy.
    root = _mv_project(tmp_path, mode, relationship_file)
    assert sp.enable_mv_relationships(root) is (expected == "true")
    assert sp.metric_views_deploy_args(root) == ["--var", f"enable_mv_relationships={expected}"]


def test_metric_views_deploy_args_bad_capabilities(tmp_path):
    root = _mv_project(tmp_path, None, True)
    (root / "docs" / "previews" / "capabilities.json").write_text("not json")
    assert sp.metric_views_deploy_args(root) == ["--var", "enable_mv_relationships=false"]


def test_deploy_guard_b7():
    assert sp.deploy_guard(CREATE_ONLY_PLAN, []) == []  # creates always pass
    assert sp.deploy_guard(json.dumps(CREATE_ONLY_PLAN), OWN) == []  # JSON text
    foreign_delete = {"plan": {"resources.genie_spaces.tpch_agent": {"action": "delete"}}}
    problems = sp.deploy_guard(foreign_delete, OWN)
    assert problems and "genie_spaces.tpch_agent" in problems[0] and "delete" in problems[0]
    # The project's own delete passes; a foreign recreate does not.
    assert sp.deploy_guard({"plan": {"resources.schemas.ontology": {"action": "delete"}}}, OWN) == []
    assert sp.deploy_guard({"plan": {"resources.jobs.other": {"action": "recreate"}}}, OWN)
    rename = {
        "plan": {
            "resources.schemas.tpch": {
                "action": "update",
                "changes": {"name": {"old": "ontology_tpch", "new": "ontology_child"}},
            }
        }
    }
    assert "rename" in sp.deploy_guard(rename, OWN)[0]
    plain_update = {"plan": {"resources.jobs.other": {"action": "update", "changes": {"tags": {"new": "x"}}}}}
    assert sp.deploy_guard(plain_update, OWN) == []
    as_list = [{"resource": "jobs.other", "action": "delete"}, {"resource": "jobs.mine", "action": "delete"}]
    assert sp.deploy_guard(as_list, ["jobs.mine"]) == [
        "jobs.other: plan would delete a resource this project did not create"
    ]


def test_bundle_state_warns_b7(tmp_path):
    inputs = _project(tmp_path, project_name="bakery")
    roots = sp.bundle_root_paths(inputs)
    assert roots[sp.MV_BUNDLE] == f"/Users/{USER}/.bundle/bakery-ontology-metric-views/dev"
    assert sp.bundle_root_paths({**inputs, "bundle_target": "prod"})[sp.AGENTS_BUNDLE] == (
        "/.bundle/bakery-ontology-genie-agents/prod"
    )
    assert sp.check_bundle_state(_ws(), inputs).status == sp.PASS
    c = sp.check_bundle_state(_ws(state_paths={roots[sp.MV_BUNDLE] + "/state"}), inputs)
    assert c.status == sp.WARN and c.ok and "deploy_guard" in c.detail and "bundle plan" in c.detail
    assert "- [x] bundle_state: warn" in sp.checklist({"checks": [c]})  # a warning is not an open action


def test_skill_load_probe_b11():
    full = "cat_a.dev_jane_doe_ontology_sdk"
    ok = sp.check_skill_load(_ws(), "cat_a", "dev_jane_doe_ontology_sdk", "ontology_tuning")
    assert ok.status == sp.PASS and f"{full}.ontology_tuning" in ok.detail
    missing = sp.check_skill_load(_ws(), "cat_a", "dev_jane_doe_ontology_sdk", "ontology-tuning")
    assert missing.status == sp.ACTION and "ontology-tuning" in missing.detail and "id format" in missing.detail
    denied_ws = _ws(skill_error=PermissionError("403 PERMISSION_DENIED"))
    denied = sp.check_skill_load(denied_ws, "cat_a", "dev_jane_doe_ontology_sdk", "ontology_tuning")
    assert denied.status == sp.ACTION and "READ VOLUME" in denied.detail and "grant" in denied.detail
    # In check_prereqs the probe runs as the current identity once the skills check passes.
    checks = _by_name(sp.check_prereqs(_ws(skill_error=PermissionError("Forbidden")), _project(Path("/x"))))
    assert checks["skill_load"].status == sp.ACTION and "agent_curation" in checks["skill_load"].detail


def _git_fake(status_out="", upstream=True, ahead="0", available=True):
    calls = []

    def run(args):
        calls.append(args)
        if not available:
            return 127, "git: command not found"
        cmd = args[2]
        if cmd == "rev-parse" and "--show-toplevel" in args:
            return 0, "/repo\n"
        if cmd == "status":
            return 0, status_out
        if cmd == "rev-parse":
            return (0, "origin/jd-genie-feature\n") if upstream else (128, "fatal: no upstream configured")
        if cmd == "rev-list":
            return 0, ahead + "\n"
        return 1, "unexpected"

    return run, calls


def test_scaffold_committed_b40(tmp_path):
    proj = tmp_path / "proj"
    assert sp.check_scaffold_committed(str(proj), "jd-genie-feature").status == sp.SKIP  # not scaffolded
    proj.mkdir()
    run, calls = _git_fake(status_out="?? proj/sdk_config.json\n?? proj/docs/plans/waves.json\n M proj/x.md\n")
    c = sp.check_scaffold_committed(str(proj), "jd-genie-feature", git=run)
    assert c.status == sp.ACTION and "2 untracked and 1 uncommitted" in c.detail
    assert "git -C /repo add" in c.detail and "git -C /repo push -u origin jd-genie-feature" in c.detail
    assert "--untracked-files=all" in calls[1]
    run, _ = _git_fake(upstream=False)
    c = sp.check_scaffold_committed(str(proj), "jd-genie-feature", git=run)
    assert c.status == sp.ACTION and "not pushed" in c.detail
    run, _ = _git_fake(ahead="2")
    c = sp.check_scaffold_committed(str(proj), "jd-genie-feature", git=run)
    assert c.status == sp.ACTION and "2 commit(s)" in c.detail
    run, _ = _git_fake()
    assert sp.check_scaffold_committed(str(proj), "jd-genie-feature", git=run).status == sp.PASS
    run, _ = _git_fake(available=False)
    c = sp.check_scaffold_committed(str(proj), "jd-genie-feature", git=run)
    assert c.status == sp.SKIP and "Git folder UI" in c.detail
    # check_prereqs passes the runner through.
    run, _ = _git_fake(status_out="?? proj/sdk_config.json\n")
    checks = _by_name(sp.check_prereqs(_ws(), _project(tmp_path, project_dir=str(proj)), git_runner=run))
    assert checks["scaffold_committed"].status == sp.ACTION


def test_local_setup_files_never_replaced_b15(tmp_path):
    assert "never replaced" in sp.__doc__ and "skills_publish" in sp.__doc__
    inputs = _project(tmp_path)
    vf = tmp_path / "vars" / "v.json"
    sp.write_vars_file(vf, inputs)
    edited = {**_read(vf), "project_name": "hand edited"}
    vf.write_text(json.dumps(edited))
    before = vf.read_bytes()
    assert sp.write_vars_file(vf, inputs).action == "skipped"
    assert vf.read_bytes() == before  # a second setup run leaves the local file unchanged
    assert sp.write_vars_file(vf, inputs, force=True).action == "overwritten"


# ---------------------------------------------------------------------------
# Notebooks
# ---------------------------------------------------------------------------


def _code(nb: Path) -> str:
    cells = json.loads(nb.read_text())["cells"]
    return "\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "code")


REQUIRED_WIDGETS = (
    "domain_name",
    "domain_context",
    "target_catalog",
    "target_schema",
    "source_tables",
    "warehouse_id",
    "readers",
    "curators",
    "target_dir",
)


def test_init_notebook_required_widgets_empty():
    code = _code(NB / "init_ontology_project.ipynb")
    for name in REQUIRED_WIDGETS:
        assert f'dbutils.widgets.text("{name}", "",' in code, name
    assert 'dbutils.widgets.dropdown("example", "none", ["none", "tpch"]' in code
    assert 'dbutils.widgets.dropdown("vendor", "false", ["false", "true"]' in code
    assert "examples/tpch/sdk_config.json" in code
    assert '"main"' not in code and "samples.tpch" not in code
    assert code.count("sys.path") == 1  # the guarded developer fallback only


def test_init_notebook_setup_hardening_b4_b5_b40():
    code = _code(NB / "init_ontology_project.ipynb")
    assert 'dbutils.widgets.dropdown("reset_widgets", "false", ["false", "true"]' in code
    assert "dbutils.widgets.removeAll()" in code
    assert 'dbutils.widgets.text("monitor_principal", "",' in code
    assert '"monitor_job_level", "", ["", "CAN_VIEW", "CAN_MANAGE_RUN", "CAN_MANAGE"]' in code
    assert '"create_skills_schema", "false", ["", "true", "false"]' in code
    assert code.count("dbutils.widgets.dropdown(\n") >= 2
    assert 'dbutils.widgets.text("max_metric_views_per_agent", "50",' in code  # D14: default stays 50
    assert "sp.config_with_setup_inputs(" in code and "branch=project.branch" in code
    assert "sp.inside_sdk_checkout(" in code and "sp.check_scaffold_committed(" in code
    for name in ("monitor_principal", "monitor_job_level", "create_skills_schema"):
        assert f'{name}=_w("{name}")' in code, name


@pytest.mark.parametrize("name", ["init_ontology_project.ipynb", "setup_sdk.ipynb"])
def test_notebooks_ship_without_outputs_b4(name):
    cells = json.loads((NB / name).read_text())["cells"]
    assert all(not c.get("outputs") for c in cells if c["cell_type"] == "code"), name


def test_setup_sdk_notebook_widgets():
    code = _code(NB / "setup_sdk.ipynb")
    assert 'dbutils.widgets.text("sdk_catalog", "",' in code
    assert 'dbutils.widgets.text("sdk_schema", "ontology_sdk",' in code
    assert 'dbutils.widgets.dropdown("schema_mode", "new", ["new", "existing"]' in code
    assert "sys.path" not in code and '"main"' not in code


# ---------------------------------------------------------------------------
# Preview features (build-2 B18, session 57)
# ---------------------------------------------------------------------------

PREVIEW_CFG = {
    "target_catalog": "cat_a",
    "target_schema": "ontology_sales",
    "domain_name": "sales",
    "domain_context": "Sales",
    "source_tables": ["samples.tpch.orders"],
    "features": {"previews": {"wikis": "apply", "subagents_mode": "off"}},
}


def _preview_result(wikis_status: str) -> dict:
    from genie_ontology_modeled_knowledge_sdk.config import resolve_modes

    resolved = resolve_modes(PREVIEW_CFG, {"wikis": wikis_status})
    return {"features": resolved["features"], "requests": resolved["requests"], "warnings": resolved["warnings"]}


def test_check_prereqs_failed_preview_probe_is_a_warning_not_an_action(tmp_path):
    checks = sp.check_prereqs(
        _ws(), _project(tmp_path), git_runner=lambda args: (0, ""), previews_result=_preview_result("disabled")
    )
    preview = {c.name: c for c in checks if c.name.startswith("preview:")}
    assert preview["preview:wikis"].status == sp.WARN and "using suggest" in preview["preview:wikis"].detail
    assert preview["preview:subagents_mode"].status == sp.SKIP
    assert preview["preview:mv_relationships"].status == sp.PASS
    assert "preview:local_mv_mode" in preview
    assert all(c.ok for c in preview.values())  # never ACTION: the inputs check still passes


def test_check_prereqs_without_cfg_adds_no_preview_checks(tmp_path):
    checks = sp.check_prereqs(_ws(), _project(tmp_path), git_runner=lambda args: (0, ""))
    assert not any(c.name.startswith("preview") for c in checks)


def test_check_preview_features_probes_with_cfg_and_never_raises():
    checks = sp.check_preview_features(_ws(), PREVIEW_CFG)
    assert checks and all(c.ok for c in checks)
    assert {c.name for c in checks} >= {"preview:wikis", "preview:pages_publish", "preview:local_mv_mode"}
    broken = sp.check_preview_features(_ws(), None, result={"no": "features"})
    assert [(c.name, c.status) for c in broken] == [("previews", sp.WARN)]


def test_init_notebook_preview_widgets_b18():
    code = _code(NB / "init_ontology_project.ipynb")
    assert 'dbutils.widgets.dropdown("enable_previews", "", ["", "off", "suggest", "apply"]' in code
    assert 'dbutils.widgets.dropdown("local_mv_mode", "", ["", "off", "suggest", "apply_extend"]' in code
    assert 'dbutils.widgets.dropdown("regulated_domain", "", ["", "false", "true"]' in code
    assert "config_with_feature_overrides(" in code and "config_with_sdk_version(" in code
    assert "check_previews(" in code and "previews_result=" in code and "write_previews(" in code
