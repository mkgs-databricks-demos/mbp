"""Tests for relationships.py (B19): validation rules, deterministic rendering, TPC-H file."""

from __future__ import annotations

from pathlib import Path

import pytest

from genie_ontology_modeled_knowledge_sdk import relationships as rel

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures" / "relationships"
TPCH_MV_DIR = ROOT / "examples" / "tpch" / "ontology-metric-views" / "metric_views"
TPCH_FILE = ROOT / "examples" / "tpch" / "ontology-metric-views" / "relationships" / "tpch_supply_chain.yml"

SHOP_MVS = {
    "mv_lines": rel.MetricViewInfo(
        "mv_lines", "sales", frozenset({"Order Key", "Order Year"}), frozenset({"Revenue"}), False
    ),
    "mv_orders": rel.MetricViewInfo(
        "mv_orders", "sales", frozenset({"Order Key", "Order Year"}), frozenset({"Order Count"}), False
    ),
    "mv_stock": rel.MetricViewInfo("mv_stock", "inventory", frozenset({"Order Year"}), frozenset({"Stock"}), False),
    "mv_blend": rel.MetricViewInfo("mv_blend", "inventory", frozenset({"Order Key"}), frozenset({"Blend"}), True),
}


def _errors_for(errors: list[str], name: str) -> list[str]:
    return [e for e in errors if f"'{name}'" in e]


# --------------------------------------------------------------------------- validation


def test_bare_on_key_is_not_read_as_boolean():
    rs = rel.load_text(
        "domain: d\nrelationships:\n  - {name: a, from: x, to: y, cardinality: many_to_one, on: x.k = y.k}\n"
    )
    assert rs.problems == ()
    assert rs.relationships[0].on == "x.k = y.k"


def test_good_fixture_passes():
    rs = rel.load(FIX / "good.yml")
    assert rel.validate(rs, SHOP_MVS) == []
    assert rs.domain == "shop"
    assert rs.names == ["lines_to_orders", "lines_to_stock_by_year", "blend_to_orders"]
    assert all(r.source == "eda" for r in rs.relationships)


@pytest.mark.parametrize(
    ("name", "needle"),
    [
        ("dup_name", "duplicate name"),
        ("measure_in_on", "measure"),
        ("aggregate_in_on", "aggregates"),
        ("window_in_on", "window"),
        ("bad_cardinality", "cardinality"),
        ("one_to_many_source", "one_to_many"),
        ("view_not_in_domain", "not a metric view of the domain"),
        ("wrong_subdomain", "subdomain"),
        ("both_on_and_using", "exactly one of"),
        ("using_unknown_field", "not a field of"),
        ("other_view_in_on", "neither"),
    ],
)
def test_each_bad_entry_is_rejected(name: str, needle: str):
    errors = rel.validate(rel.load(FIX / "bad.yml"), SHOP_MVS)
    mine = _errors_for(errors, name)
    assert mine, f"{name} was not rejected"
    assert any(needle in e for e in mine), mine


def test_on_longer_than_limit_is_rejected():
    long_on = " AND ".join(["mv_lines.`Order Key` = mv_orders.`Order Key`"] * 30)
    assert len(long_on) > rel.MAX_ON_LENGTH
    rs = rel.parse(
        {
            "domain": "shop",
            "relationships": [
                {
                    "name": "too_long",
                    "from": "mv_lines",
                    "to": "mv_orders",
                    "from_subdomain": "sales",
                    "to_subdomain": "sales",
                    "cardinality": "many_to_one",
                    "on": long_on,
                }
            ],
        }
    )
    assert any("characters" in e for e in rel.validate(rs, SHOP_MVS))


def test_using_column_count_limits():
    base = {
        "name": "u",
        "from": "mv_lines",
        "to": "mv_orders",
        "from_subdomain": "sales",
        "to_subdomain": "sales",
        "cardinality": "many_to_one",
    }
    too_many = rel.parse({"domain": "shop", "relationships": [{**base, "using": [f"c{i}" for i in range(21)]}]})
    assert any("1-20" in e for e in rel.validate(too_many, SHOP_MVS))
    empty = rel.parse({"domain": "shop", "relationships": [{**base, "using": []}]})
    assert any("exactly one of" in e for e in rel.validate(empty, SHOP_MVS))


def test_structural_problems_are_reported():
    rs = rel.load_text("version: 2\nrelationships: {}\nextra: 1\n")
    errors = rel.validate(rs, SHOP_MVS)
    assert any("version" in e for e in errors)
    assert any("domain" in e for e in errors)
    assert any("must be a list" in e for e in errors)
    assert any("unknown top-level keys" in e for e in errors)


# --------------------------------------------------------------------------- BI import candidates


def test_bi_import_candidates_validated_and_marked():
    rs = rel.load(FIX / "good.yml")
    good = {
        "name": "stock_to_orders_by_year",
        "from": "mv_stock",
        "to": "mv_orders",
        "from_subdomain": "inventory",
        "to_subdomain": "sales",
        "cardinality": "many_to_many",
        "using": ["Order Year"],
    }
    bad = {**good, "name": "bad_candidate", "on": "mv_stock.`Stock` = mv_orders.`Order Key`", "using": None}
    dup = {**good}
    merged, messages = rel.merge_candidates(rs, [good, bad, dup], SHOP_MVS)
    added = [r for r in merged.relationships if r.name == "stock_to_orders_by_year"]
    assert len(added) == 1 and added[0].source == "bi_import"
    assert "bad_candidate" not in merged.names
    assert any("bad_candidate" in m for m in messages)
    assert any("duplicate name" in m for m in messages)
    assert rel.validate(merged, SHOP_MVS) == []
    assert "source: bi_import" in merged.dump()


# --------------------------------------------------------------------------- render


def test_render_sql_is_drop_then_add_and_deterministic():
    rs = rel.load(FIX / "good.yml")
    sql = rel.render_sql(rs, "main", "ontology_shop")
    assert sql == rel.render_sql(rel.load(FIX / "good.yml"), "main", "ontology_shop")
    assert len(sql) == 2 * len(rs.relationships)
    for drop, add in zip(sql[::2], sql[1::2], strict=True):
        assert "DROP CONSTRAINT IF EXISTS" in drop
        assert "ADD CONSTRAINT" in add and "RELATIONSHIP TO `main`.`ontology_shop`." in add
    by_name = {s.split("ADD CONSTRAINT ")[1].split()[0]: s for s in sql[1::2]}
    assert set(by_name) == set(rs.names)
    assert "MANY TO ONE RELATIONSHIP" in by_name["lines_to_orders"]
    assert by_name["lines_to_stock_by_year"].endswith("USING (`Order Year`)")
    assert "ON mv_lines.`Order Key` = mv_orders.`Order Key`" in by_name["lines_to_orders"]


def test_render_sql_rejects_unsafe_identifiers():
    rs = rel.load(FIX / "good.yml")
    with pytest.raises(ValueError):
        rel.render_sql(rs, "main; DROP TABLE x", "s")


def test_dashboard_model_every_name_rendered_and_deterministic():
    rs = rel.load(FIX / "good.yml")
    datasets = {
        "mv_lines": "ds_lines",
        "mv_orders": {"dataset": "ds_orders", "fields": {"Order Key": "order_key"}},
        "mv_stock": {"dataset": "ds_stock", "grain": ["Order Year"]},
        "mv_blend": "ds_blend",
    }
    model = rel.render_dashboard_model(rs, datasets)
    assert model == rel.render_dashboard_model(rel.load(FIX / "good.yml"), datasets)
    graph = model["graph"]
    assert model["skipped"] == []
    assert {r["name"] for r in graph["relationships"]} == set(rs.names)
    assert {s["datasetName"] for s in graph["sources"]} == {"ds_lines", "ds_orders", "ds_stock", "ds_blend"}
    by_name = {r["name"]: r for r in graph["relationships"]}
    assert by_name["lines_to_orders"]["cardinality"] == "CARDINALITY_MANY_TO_ONE"
    assert by_name["lines_to_orders"]["on"] == "`mv_lines`.`order_key` = `mv_orders`.`order_key`"
    # many_to_many renders many-to-one toward a dataset grouped exactly by the join field
    assert by_name["lines_to_stock_by_year"]["cardinality"] == "CARDINALITY_MANY_TO_ONE"


def test_dashboard_model_skips_and_reports_unsupported():
    rs = rel.load(FIX / "good.yml")
    model = rel.render_dashboard_model(rs, {"mv_lines": "a", "mv_stock": "b", "mv_orders": "c"})
    skipped = {s["name"]: s["reason"] for s in model["skipped"]}
    assert "blend_to_orders" in skipped and "no dashboard dataset" in skipped["blend_to_orders"]
    assert "lines_to_stock_by_year" in skipped and "cardinality" in skipped["lines_to_stock_by_year"]
    rendered = {r["name"] for r in model["graph"]["relationships"]}
    assert rendered | set(skipped) == set(rs.names)


# --------------------------------------------------------------------------- TPC-H


def test_tpch_relationship_file_validates_and_renders():
    mvs = rel.load_metric_views(TPCH_MV_DIR)
    assert len(mvs) == 7
    rs = rel.load(TPCH_FILE)
    assert rs.domain == "tpch_supply_chain"
    assert rel.validate(rs, mvs) == []
    cross = [r for r in rs.relationships if r.from_subdomain != r.to_subdomain]
    assert any(r.from_subdomain == "procurement" and r.to_subdomain == "sales" for r in cross)
    sql = rel.render_sql(rs, "main", "ontology_tpch")
    assert sql == rel.render_sql(rel.load(TPCH_FILE), "main", "ontology_tpch")
    grains = {
        "mv_tpch_supply_chain_orders": ["Order Year"],
        "mv_tpch_supply_chain_supply_cost": ["Part Type"],
    }
    datasets = {
        name: {"dataset": name.removeprefix("mv_tpch_supply_chain_"), "grain": grains.get(name)} for name in mvs
    }
    model = rel.render_dashboard_model(rs, datasets)
    assert model == rel.render_dashboard_model(rel.load(TPCH_FILE), datasets)
    assert model["skipped"] == []
    names = set(rs.names)
    assert {r["name"] for r in model["graph"]["relationships"]} == names
    assert {s.split("ADD CONSTRAINT ")[1].split()[0] for s in sql[1::2]} == names


def test_validator_rejects_view_outside_tpch_domain():
    mvs = rel.load_metric_views(TPCH_MV_DIR)
    rs = rel.load(TPCH_FILE)
    first = rs.relationships[0]
    bad = rel.RelationshipSet(
        domain=rs.domain,
        relationships=(*rs.relationships, rel.Relationship(**{**first.__dict__, "name": "x", "to_view": "mv_other"})),
    )
    assert any("mv_other" in e and "not a metric view of the domain" in e for e in rel.validate(bad, mvs))


def test_cli_validate(capsys):
    assert rel.main(["validate", str(TPCH_FILE), "--metric-views", str(TPCH_MV_DIR)]) == 0
    assert "0 errors" in capsys.readouterr().out
