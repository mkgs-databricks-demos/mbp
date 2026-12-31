"""Tests for dry_run (B35): fake statement client only, no workspace."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from genie_ontology_modeled_knowledge_sdk import dry_run as dr

CAT, SCH = "my_cat", "my_sdk_schema"
PARAMS = {"source_catalog": "samples", "source_schema": "tpch"}

MV = """# subdomain: sales
version: 1.1
source: ${source_catalog}.${source_schema}.orders
dimensions:
  - name: Order Year
    expr: year(o_orderdate)
  - name: Order Status
    expr: o_orderstatus
measures:
  - name: Order Count
    expr: COUNT(1)
    comment: Orders.
  - name: Running Count
    expr: MEASURE(`Order Count`)
    comment: Cumulative.
    window:
      - order: Order Status
        range: cumulative
        semiadditive: last
materialization:
  schedule: every 6 hours
  mode: relaxed
  materialized_views:
    - name: by_year
      type: aggregated
      dimensions:
        - Order Year
      measures:
        - Order Count
"""


class FakeSql:
    """Records statements; ``fail`` maps a substring to the error to raise."""

    def __init__(self, fail: dict[str, str] | None = None, tables: list[list[object]] | None = None):
        self.statements: list[str] = []
        self.fail = fail or {}
        self.tables = tables or []
        self.live: set[str] = set()

    def __call__(self, sql: str) -> list[list[object]]:
        self.statements.append(sql)
        for key, msg in self.fail.items():
            if key in sql:
                raise RuntimeError(msg)
        if sql.startswith("CREATE OR REPLACE VIEW"):
            self.live.add(sql.split()[4])
        elif sql.startswith("DROP VIEW IF EXISTS"):
            self.live.discard(sql.split()[4])
        elif "information_schema.tables" in sql:
            return self.tables
        return []


def _write(tmp_path: Path, files: dict[str, str]) -> Path:
    root = tmp_path / "metric_views" / "dom"
    root.mkdir(parents=True)
    for name, text in files.items():
        (root / f"{name}.yml").write_text(text)
    return tmp_path / "metric_views"


def _run(mv_dir: Path, sql: FakeSql, **kw: object) -> list[dr.Result]:
    return dr.dry_run(mv_dir, CAT, SCH, "TPC-H", run_sql=sql, params=PARAMS, sweep_older_than=None, **kw)


def test_scratch_name_shape_and_hash():
    a = dr.scratch_name("TPC-H", "mv_x", "ddl one")
    assert a.startswith("scratch_tpc_h_mv_x_") and len(a.rsplit("_", 1)[1]) == 6
    assert a == dr.scratch_name("TPC-H", "mv_x", "ddl one")
    assert a != dr.scratch_name("TPC-H", "mv_x", "ddl two")


def test_create_and_drop_pairs(tmp_path: Path):
    sql = FakeSql()
    results = _run(_write(tmp_path, {"mv_a": MV, "mv_b": MV}), sql)
    assert [r.status for r in results] == ["pass", "pass"]
    assert all(r.dropped for r in results)
    creates = [s for s in sql.statements if s.startswith("CREATE")]
    drops = [s for s in sql.statements if s.startswith("DROP")]
    assert len(creates) == len(drops) == 2
    for r in results:
        fq = f"`{CAT}`.`{SCH}`.`{r.scratch_name}`"
        i_create = next(i for i, s in enumerate(sql.statements) if s.startswith(f"CREATE OR REPLACE VIEW {fq}"))
        i_drop = sql.statements.index(f"DROP VIEW IF EXISTS {fq}")
        assert i_create < i_drop
        assert r.scratch_name.startswith("scratch_tpc_h_")
    assert not sql.live


def test_query_selects_dimension_window_order_and_every_measure(tmp_path: Path):
    sql = FakeSql()
    _run(_write(tmp_path, {"mv_a": MV}), sql)
    query = next(s for s in sql.statements if s.startswith("SELECT"))
    assert "`Order Year`" in query and "`Order Status`" in query
    assert "MEASURE(`Order Count`)" in query and "MEASURE(`Running Count`)" in query
    assert query.endswith("GROUP BY ALL LIMIT 1")


def test_materialization_stripped_by_default_and_kept_on_request(tmp_path: Path):
    mv_dir = _write(tmp_path, {"mv_a": MV})
    sql = FakeSql()
    _run(mv_dir, sql)
    create = next(s for s in sql.statements if s.startswith("CREATE"))
    assert "materialization" not in create and "samples.tpch.orders" in create
    sql2 = FakeSql()
    _run(mv_dir, sql2, keep_materialization=True)
    assert "materialization:" in next(s for s in sql2.statements if s.startswith("CREATE"))


def test_drop_on_create_error_and_on_query_error(tmp_path: Path):
    mv_dir = _write(tmp_path, {"mv_a": MV, "mv_b": MV.replace("Order Count", "Order Total")})
    # ", MEASURE(" appears only in the SELECT, so the CREATE succeeds and the query fails
    sql = FakeSql(fail={"MEASURE(`Order Total`), MEASURE(": f"[UNRESOLVED_COLUMN] in {CAT}.{SCH}.x"})
    results = {r.view: r for r in _run(mv_dir, sql)}
    assert results["mv_a"].status == "pass"
    bad = results["mv_b"]
    assert (bad.status, bad.stage, bad.dropped) == ("error", "query", True)
    assert CAT not in bad.error and SCH not in bad.error and "UNRESOLVED_COLUMN" in bad.error

    sql2 = FakeSql(fail={"CREATE OR REPLACE VIEW": "[METRIC_VIEW_INVALID_VIEW_DEFINITION] bad"})
    results2 = _run(mv_dir, sql2)
    assert all((r.status, r.stage, r.dropped) == ("error", "create", True) for r in results2)
    assert sum(s.startswith("DROP VIEW") for s in sql2.statements) == 2


def test_forced_failure_midway_leaves_no_scratch_view(tmp_path: Path):
    mv_dir = _write(tmp_path, {"mv_a": MV, "mv_b": MV, "mv_c": MV})
    calls = {"n": 0}
    inner = FakeSql()

    def flaky(sql: str) -> list[list[object]]:
        if sql.startswith("SELECT"):
            calls["n"] += 1
            if calls["n"] == 2:
                inner.statements.append(sql)
                raise RuntimeError("boom")
        return inner(sql)

    results = dr.dry_run(mv_dir, CAT, SCH, "tpch", run_sql=flaky, params=PARAMS, sweep_older_than=None)
    assert [r.status for r in results] == ["pass", "error", "pass"]
    assert not inner.live


def test_render_error_is_reported_without_sql(tmp_path: Path):
    sql = FakeSql()
    results = dr.dry_run(_write(tmp_path, {"mv_a": MV}), CAT, SCH, "tpch", run_sql=sql, sweep_older_than=None)
    assert results[0].status == "error" and results[0].stage == "render" and "unresolved" in results[0].error
    assert sql.statements == []


def test_drop_failure_is_recorded(tmp_path: Path):
    sql = FakeSql(fail={"DROP VIEW": "denied"})
    r = _run(_write(tmp_path, {"mv_a": MV}), sql)[0]
    assert r.status == "pass" and not r.dropped and "drop failed" in r.error


def test_sweep_by_age():
    now = datetime(2026, 12, 15, 12, 0, tzinfo=UTC)
    rows = [
        ["scratch_tpch_old_abc123", "2026-12-13T10:00:00.000Z"],
        ["scratch_tpch_new_abc123", "2026-12-15T11:00:00Z"],
        ["scratch_other_old_abc123", "2026-12-01T00:00:00Z"],
        ["scratch_tpch_nodate", None],
    ]
    sql = FakeSql(tables=rows)
    dropped = dr.sweep(CAT, SCH, "tpch", run_sql=sql, now=now)
    assert dropped == ["scratch_tpch_old_abc123"]
    assert f"DROP VIEW IF EXISTS `{CAT}`.`{SCH}`.`scratch_tpch_old_abc123`" in sql.statements
    assert "startswith(table_name, 'scratch_tpch_')" in sql.statements[0]
    assert dr.sweep(CAT, SCH, "tpch", run_sql=FakeSql(tables=rows), now=now, older_than=timedelta(0)) == [
        "scratch_tpch_new_abc123",
        "scratch_tpch_old_abc123",
    ]


def test_dry_run_sweeps_after_views(tmp_path: Path):
    sql = FakeSql()
    dr.dry_run(_write(tmp_path, {"mv_a": MV}), CAT, SCH, "tpch", run_sql=sql, params=PARAMS)
    assert "information_schema.tables" in sql.statements[-1]


@pytest.mark.parametrize("catalog,schema", [("a;drop", SCH), (CAT, "x' OR 1=1"), ("", SCH)])
def test_identifier_guard(tmp_path: Path, catalog: str, schema: str):
    with pytest.raises(ValueError):
        dr.dry_run(tmp_path, catalog, schema, "tpch", run_sql=FakeSql())
    with pytest.raises(ValueError):
        dr.sweep(catalog, schema, "tpch", run_sql=FakeSql())


def test_needs_runner_or_workspace(tmp_path: Path):
    with pytest.raises(ValueError):
        dr.dry_run(tmp_path, CAT, SCH, "tpch")


def test_report_has_no_schema_names(tmp_path: Path):
    results = [
        dr.Result("mv_a", "scratch_tpch_mv_a_123456", "pass", dropped=True),
        dr.Result("mv_b", "scratch_tpch_mv_b_123456", "error", "query", "bad | pipe", True),
    ]
    path = dr.write_report(results, tmp_path / "docs" / "registration" / "dry_run.md", project="tpch")
    text = Path(path).read_text()
    assert "1 pass, 1 error, 2 total" in text and "| mv_b | error | query | yes | bad \\| pipe |" in text
    assert CAT not in text and SCH not in text


def test_statement_runner_polls_and_raises():
    states = iter(["RUNNING", "SUCCEEDED"])

    def resp(state: str) -> SimpleNamespace:
        return SimpleNamespace(
            statement_id="s1",
            status=SimpleNamespace(state=state, error=SimpleNamespace(message="nope")),
            result=SimpleNamespace(data_array=[["1"]]),
        )

    api = SimpleNamespace(
        execute_statement=lambda **kw: resp("PENDING"),
        get_statement=lambda sid: resp(next(states)),
        cancel_execution=lambda sid: None,
    )
    run = dr.statement_runner(SimpleNamespace(statement_execution=api), "wh", poll_s=0)
    assert run("SELECT 1") == [["1"]]
    api.execute_statement = lambda **kw: resp("FAILED")
    with pytest.raises(RuntimeError, match="FAILED: nope"):
        run("SELECT 1")


def test_cli_requires_command():
    with pytest.raises(SystemExit):
        dr.main([])
