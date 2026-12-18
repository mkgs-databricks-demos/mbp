"""Tests for previews.check_previews (build-2 B18): probes with fake clients, mode fallback, files."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from genie_ontology_modeled_knowledge_sdk import previews
from genie_ontology_modeled_knowledge_sdk.config import PREVIEW_FEATURES

BASE = {
    "target_catalog": "main",
    "target_schema": "ontology_tpch",
    "domain_name": "tpch_supply_chain",
    "domain_context": "TPC-H",
    "source_tables": ["samples.tpch.orders"],
    "warehouse_id": "wh1",
    "pages_domain_id": "dom1",
    "skills": {"catalog": "cat", "schema": "sdk"},
}
NOW = datetime(2026, 12, 15, tzinfo=UTC)


class ApiError(Exception):
    pass


class FakeApi:
    """``api_client.do`` for the wikis and Pages endpoints; ``mode`` per endpoint."""

    def __init__(self, wikis="ok", pages="ok"):
        self.wikis, self.pages, self.calls = wikis, pages, []

    def do(self, method, path, query=None, body=None):
        self.calls.append((method, path))
        mode = self.wikis if path.startswith("/api/2.0/knowledge/tables/") else self.pages
        if mode == "ok":
            return {}
        if mode == "not_found":
            raise ApiError("NOT_FOUND: No page found for table 'samples.tpch.orders'.")
        if mode == "forbidden":
            raise ApiError("PERMISSION_DENIED: Domain Admin permissions are required to list pages.")
        raise ApiError("FEATURE_DISABLED: Wikis are not enabled for this workspace")


class FakeTables:
    def __init__(self, missing=()):
        self.missing = set(missing)

    def get(self, name):
        if name in self.missing:
            raise ApiError(f"NOT_FOUND: Table '{name}' does not exist.")
        return SimpleNamespace(full_name=name)


def fake_ws(**kw):
    return SimpleNamespace(api_client=FakeApi(**kw), tables=FakeTables())


def sql_runner(version='{"dbr_version": null, "dbsql_version": "2026.47"}', fail_on=None):
    """Fake SQL runner: returns the version row; records every statement; ``fail_on`` substring raises."""
    statements: list[str] = []

    def run(sql):
        statements.append(sql)
        if fail_on and fail_on in sql:
            raise ApiError("[FEATURE_NOT_ENABLED] metric view relationships are not enabled")
        if "current_version" in sql:
            return [[version]]
        return []

    run.statements = statements
    return run


def with_previews(**modes):
    return {**BASE, "features": {"previews": modes}}


# --- warehouse version --------------------------------------------------------------


@pytest.mark.parametrize(
    "version,status",
    [
        ('{"dbr_version": null, "dbsql_version": "2026.47"}', "enabled"),
        ('{"dbr_version": null, "dbsql_version": "2026.50.1"}', "enabled"),
        ('{"dbr_version": null, "dbsql_version": "2026.40"}', "disabled"),
        ('{"dbr_version": "19.1", "dbsql_version": null}', "enabled"),
        ('{"dbr_version": "18.0", "dbsql_version": null}', "disabled"),
        ("not json", "unknown"),
    ],
)
def test_warehouse_version_probe(version, status):
    assert previews.probe_warehouse_version(sql_runner(version))["status"] == status


def test_warehouse_version_struct_and_errors():
    assert previews.probe_warehouse_version(lambda sql: [[{"dbsql_version": "2026.47"}]])["status"] == "enabled"
    assert previews.probe_warehouse_version(None)["status"] == "unknown"

    def boom(sql):
        raise ApiError("warehouse stopped")

    assert previews.probe_warehouse_version(boom)["status"] == "unknown"


# --- check_previews: enabled / disabled / unknown -------------------------------------


def test_all_enabled_apply_stands_and_ddl_probe_cleans_up():
    run = sql_runner()
    cfg = with_previews(default_mode="apply")
    result = previews.check_previews(fake_ws(), cfg, run_sql=run, allow_ddl=True, now=NOW)
    assert result["probes"]["mv_relationships"]["status"] == "enabled"
    assert result["probes"]["wikis"]["status"] == "enabled"
    assert result["probes"]["pages_publish"]["status"] == "enabled"
    for name in ("mv_relationships", "query_time_joins", "wikis", "pages_publish"):
        assert result["modes"][name] == "apply", name
    # no probe path for these two: apply drops to suggest with a warning and an owner request
    assert result["modes"]["domain_creation"] == "suggest"
    assert result["modes"]["subagents_mode"] == "suggest"
    assert {r["feature"] for r in result["requests"]} == {"domain_creation", "subagents_mode"}
    assert all(r["to"] == "owner" and r["priority"] == "normal" for r in result["requests"])
    # scratch naming (B35) and both views dropped
    creates = [s for s in run.statements if s.startswith("CREATE OR REPLACE VIEW")]
    drops = [s for s in run.statements if s.startswith("DROP VIEW IF EXISTS")]
    assert len(creates) == 2 and len(drops) == 2
    assert all("`cat`.`sdk`.`scratch_tpch_supply_chain_probe_" in s for s in creates + drops)
    assert any("MANY TO ONE RELATIONSHIP" in s for s in run.statements)
    assert result["generated_at"] == "2026-12-15T00:00:00+00:00"


def test_feature_disabled_probe_turns_apply_into_suggest_with_warning_and_request():
    run = sql_runner(fail_on="ADD CONSTRAINT")
    cfg = with_previews(mv_relationships="apply", wikis="apply", pages_publish="apply")
    ws = fake_ws(wikis="disabled", pages="forbidden")
    result = previews.check_previews(ws, cfg, run_sql=run, allow_ddl=True, now=NOW)
    for name in ("mv_relationships", "wikis", "pages_publish"):
        assert result["probes"][name]["status"] == "disabled", name
        assert result["modes"][name] == "suggest", name
        assert result["features"][name]["requested"] == "apply"
        assert "using suggest" in result["features"][name]["warning"]
    assert {"mv_relationships", "wikis", "pages_publish"} <= {r["feature"] for r in result["requests"]}
    assert len(result["warnings"]) == len(result["requests"])
    # the failed ADD still dropped both scratch views
    assert len([s for s in run.statements if s.startswith("DROP VIEW IF EXISTS")]) == 2


def test_unknown_probes_keep_suggest_and_never_raise():
    cfg = {k: v for k, v in BASE.items() if k not in ("warehouse_id", "pages_domain_id", "skills")}
    cfg = {**cfg, "features": {"previews": {"default_mode": "apply"}}}

    class Broken:
        def __getattr__(self, name):
            raise RuntimeError("client is broken")

    result = previews.check_previews(Broken(), cfg, now=NOW)
    for name in PREVIEW_FEATURES:
        assert result["probes"][name]["status"] in ("unknown", "disabled"), name
        assert result["modes"][name] == "suggest", name
    assert result["probes"]["warehouse_version"]["status"] == "unknown"
    assert result["probes"]["pages_publish"]["detail"].startswith("no pages_domain_id")


def test_wikis_404_means_enabled_and_missing_table_unknown():
    assert previews.probe_wikis(fake_ws(wikis="not_found"), "samples.tpch.orders")["status"] == "enabled"
    ws = SimpleNamespace(api_client=FakeApi(), tables=FakeTables(missing={"samples.tpch.orders"}))
    assert previews.probe_wikis(ws, "samples.tpch.orders")["status"] == "unknown"
    assert previews.probe_wikis(fake_ws(), None)["status"] == "unknown"


def test_ddl_probe_runs_only_when_allowed_and_apply_requested():
    run = sql_runner()
    previews.check_previews(fake_ws(), with_previews(mv_relationships="apply"), run_sql=run)  # allow_ddl False
    assert run.statements == ["SELECT current_version()"]
    run = sql_runner()
    result = previews.check_previews(fake_ws(), BASE, run_sql=run, allow_ddl=True)  # requested: suggest
    assert run.statements == ["SELECT current_version()"]
    assert result["probes"]["mv_relationships"]["status"] == "unknown"
    assert result["modes"]["mv_relationships"] == "suggest" and result["requests"] == []


def test_bad_scratch_schema_is_not_interpolated():
    run = sql_runner()
    probe = previews.probe_mv_relationships(run, "cat.sdk; DROP TABLE x", "p", allow_ddl=True)
    assert probe["status"] == "unknown" and run.statements == []


def test_old_warehouse_disables_relationships_and_query_time_joins():
    run = sql_runner('{"dbr_version": null, "dbsql_version": "2026.10"}')
    cfg = with_previews(mv_relationships="apply", query_time_joins="apply")
    result = previews.check_previews(fake_ws(), cfg, run_sql=run, allow_ddl=True)
    assert result["probes"]["mv_relationships"]["status"] == "disabled"
    assert result["modes"]["mv_relationships"] == result["modes"]["query_time_joins"] == "suggest"
    assert not any(s.startswith("CREATE") for s in run.statements)


def test_statement_runner_uses_statement_execution():
    calls = []

    def execute_statement(**kw):
        calls.append(kw)
        return SimpleNamespace(
            status=SimpleNamespace(state=SimpleNamespace(value="SUCCEEDED")),
            result=SimpleNamespace(data_array=[['{"dbsql_version": "2026.47"}']]),
        )

    ws = fake_ws()
    ws.statement_execution = SimpleNamespace(execute_statement=execute_statement)
    result = previews.check_previews(ws, BASE)
    assert result["probes"]["warehouse_version"]["status"] == "enabled"
    assert calls[0]["warehouse_id"] == "wh1"


def test_regulated_domain_forces_subagents_off_and_local_mv_off():
    result = previews.check_previews(fake_ws(), {**BASE, "regulated_domain": True}, run_sql=sql_runner())
    assert result["modes"]["subagents_mode"] == "off"
    assert result["modes"]["local_mv_mode"] == "off"


def test_invalid_config_is_reported_not_raised():
    result = previews.check_previews(fake_ws(), {"target_catalog": "main"})
    assert result["probes"]["config"]["status"] == "unknown"
    assert all(result["modes"][f] == "suggest" for f in PREVIEW_FEATURES)


# --- files ------------------------------------------------------------------------


def test_writes_capabilities_json_and_inputs_report_section(tmp_path):
    report = tmp_path / "docs" / "inputs_report.md"
    report.parent.mkdir(parents=True)
    report.write_text("# Inputs report\n\nAccess checks: 0 problems.\n")
    cfg = with_previews(wikis="apply")
    result = previews.check_previews(fake_ws(wikis="disabled"), cfg, project_dir=tmp_path, run_sql=sql_runner())
    cap = json.loads((tmp_path / previews.CAPABILITIES_FILE).read_text())
    assert cap["modes"]["wikis"] == "suggest" and cap["probes"]["wikis"]["status"] == "disabled"
    assert "files" not in cap and len(result["files"]) == 2
    text = report.read_text()
    assert text.startswith("# Inputs report\n\nAccess checks: 0 problems.")
    assert text.count(previews.SECTION_START) == 1 and "| `wikis` | apply | suggest | disabled |" in text
    # re-running replaces the section instead of appending a second one
    previews.write_previews(result, tmp_path)
    assert report.read_text().count(previews.SECTION_START) == 1


def test_manage_pages_probe_is_read_only_and_maps_statuses():
    ws = fake_ws()
    ok = previews.probe_manage_pages(ws, "dom1")
    assert ok["status"] == "enabled" and "MANAGE PAGES held" in ok["detail"]
    assert ws.api_client.calls == [("GET", "/api/2.0/knowledge/pages")]  # one read, no write
    denied = previews.probe_manage_pages(fake_ws(pages="forbidden"), "domains/dom1")
    assert denied["status"] == "disabled" and "MANAGE PAGES not confirmed" in denied["detail"]
    assert previews.probe_manage_pages(fake_ws(pages="disabled"), "dom1")["status"] == "disabled"
    assert previews.probe_manage_pages(fake_ws(), "")["status"] == "unknown"
    assert previews.probe_pages is previews.probe_manage_pages  # session 57 name kept


def test_failed_manage_pages_probe_drops_pages_publish_apply():
    cfg = with_previews(pages_publish="apply")
    result = previews.check_previews(fake_ws(pages="forbidden"), cfg, run_sql=sql_runner(), now=NOW)
    f = result["features"]["pages_publish"]
    assert (f["requested"], f["mode"], f["probe"]) == ("apply", "suggest", "disabled")
    assert "MANAGE PAGES not confirmed" in f["warning"]
    assert [r["priority"] for r in result["requests"] if r["feature"] == "pages_publish"] == ["normal"]


def test_write_previews_creates_report_when_missing(tmp_path):
    result = previews.check_previews(fake_ws(), BASE, run_sql=sql_runner())
    paths = previews.write_previews(result, tmp_path)
    assert (tmp_path / previews.INPUTS_REPORT_FILE).read_text().startswith("# Inputs report")
    assert paths[0].endswith("capabilities.json")


# ----------------------------------------------------------------------------- B32 subagents preflight


def _acl(*pairs):
    return {
        "access_control_list": [
            {"user_name": who, "all_permissions": [{"permission_level": level}]} for who, level in pairs
        ]
    }


class _Perms:
    def __init__(self, acls, fail=()):
        self.acls, self.fail, self.calls = acls, set(fail), []

    def get(self, object_type, object_id):
        self.calls.append((object_type, object_id))
        if object_id in self.fail:
            raise ApiError("PERMISSION_DENIED: no rights")
        return self.acls.get(object_id, {"access_control_list": []})


def test_preflight_subagents_passes_with_edit_on_router_and_view_on_subagents():
    perms = _Perms(
        {
            "router": _acl(("me@x.com", "CAN_EDIT")),
            "s1": _acl(("me@x.com", "CAN_VIEW")),
            "s2": _acl(("me@x.com", "CAN_MANAGE")),
        }
    )
    ws = SimpleNamespace(permissions=perms)
    subs = {"sales": "s1", "supply": "s2"}
    caps = {"subagents_mode": "enabled"}
    out = previews.preflight_subagents(ws, "router", subs, principals=["me@x.com"], capabilities=caps)
    assert out["ok"] and out["warnings"] == []
    names = [c["name"] for c in out["checks"]]
    assert names == ["subagents preview", "CAN EDIT on router", "CAN VIEW on sales", "CAN VIEW on supply"]
    assert all(t == "genie" for t, _ in perms.calls)


def test_preflight_subagents_reports_missing_grants_and_never_raises():
    perms = _Perms({"router": _acl(("me@x.com", "CAN_VIEW")), "s1": _acl(("other@x.com", "CAN_VIEW"))}, fail={"s2"})
    out = previews.preflight_subagents(
        SimpleNamespace(permissions=perms), "router", {"sales": "s1", "supply": "s2"}, principals=["me@x.com"]
    )
    status = {c["name"]: c["status"] for c in out["checks"]}
    assert not out["ok"]
    assert status == {
        "subagents preview": previews.DISABLED,
        "CAN EDIT on router": previews.DISABLED,
        "CAN VIEW on sales": previews.DISABLED,
        "CAN VIEW on supply": previews.UNKNOWN,
    }
    assert len(out["warnings"]) == 4
    none = previews.preflight_subagents(SimpleNamespace(permissions=perms), "router", {"sales": "s1"})
    assert {c["status"] for c in none["checks"][1:]} == {previews.UNKNOWN}
