"""Nested-join table map for UC page Data usage links (build 2 observation 27).

In ``bakehouse3`` the sales metric view reached ``sales_suppliers`` only through a
nested join (``franchise.supplier``), so a top-level-only walk linked the supplier
terms to the supplier coverage view alone and gate check ``pages_data_usage`` failed.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from genie_ontology_modeled_knowledge_sdk.mv_yaml import load_mv_text, referenced_tables
from genie_ontology_modeled_knowledge_sdk.pages import Term, link_metric_views, registered_view_map

PLAN_07 = Path(__file__).resolve().parents[1] / "templates" / "run" / "plans" / "07_uc_pages.md"

SALES_MV = """\
version: 1.1
comment: Sales
source: ${source_catalog}.${source_schema}.sales_transactions
joins:
  - name: franchise
    source: ${source_catalog}.${source_schema}.sales_franchises
    on: source.franchiseID = franchise.franchiseID
    joins:
      - name: supplier
        source: ${source_catalog}.${source_schema}.sales_suppliers
        on: franchise.supplierID = supplier.supplierID
  - name: customer
    source: ${source_catalog}.${source_schema}.sales_customers
    on: source.customerID = customer.customerID
dimensions:
  - name: Supplier
    expr: supplier.name
measures:
  - name: Revenue
    expr: SUM(totalPrice)
    comment: Revenue
"""

COVERAGE_MV = """\
version: 1.1
comment: Supplier coverage
source: ${source_catalog}.${source_schema}.sales_suppliers
dimensions:
  - name: Ingredient
    expr: ingredient
measures:
  - name: Suppliers
    expr: COUNT(DISTINCT supplierID)
    comment: Suppliers
"""

PARAMS = {
    "source_catalog": "samples",
    "source_schema": "bakehouse",
    "target_catalog": "main",
    "target_schema": "ontology",
}


def _bundle(tmp_path: Path, *, manifest: bool = True) -> Path:
    root = tmp_path / "ontology-metric-views"
    folder = root / "metric_views" / "bakehouse"
    folder.mkdir(parents=True)
    (folder / "mv_sales.yml").write_text(SALES_MV, encoding="utf-8")
    (folder / "mv_supplier_coverage.yml").write_text(COVERAGE_MV, encoding="utf-8")
    if manifest:
        entries = [
            {"name": n, "yaml_path": f"metric_views/bakehouse/{n}.yml"} for n in ("mv_sales", "mv_supplier_coverage")
        ]
        (root / "metric_views" / "manifest.json").write_text(json.dumps(entries), encoding="utf-8")
    return root


def test_fixture_reaches_suppliers_only_through_a_nested_join():
    doc = load_mv_text(SALES_MV)
    top_level = [doc["source"], *(j["source"] for j in doc["joins"])]
    assert not any(s.endswith(".sales_suppliers") for s in top_level)


def test_referenced_tables_walks_nested_joins():
    assert referenced_tables(SALES_MV) == [
        "${source_catalog}.${source_schema}.sales_transactions",
        "${source_catalog}.${source_schema}.sales_franchises",
        "${source_catalog}.${source_schema}.sales_suppliers",
        "${source_catalog}.${source_schema}.sales_customers",
    ]
    assert referenced_tables(load_mv_text(SALES_MV), PARAMS)[2] == "samples.bakehouse.sales_suppliers"


def test_referenced_tables_sql_source_and_duplicates():
    mv = {
        "source": "WITH t AS (SELECT * FROM a.b.orders) SELECT * FROM t JOIN a.b.Lines l ON t.id = l.id",
        "joins": [{"name": "x", "source": "A.B.ORDERS", "joins": [{"name": "y", "source": "`a`.`b`.`lines`"}]}],
    }
    assert referenced_tables(mv) == ["a.b.orders", "a.b.Lines"]


def test_referenced_tables_unresolved_token_raises():
    with pytest.raises(ValueError, match="unresolved"):
        referenced_tables(SALES_MV, {"source_catalog": "samples"})


def test_registered_view_map_lists_both_views_for_nested_table(tmp_path):
    registered = registered_view_map(_bundle(tmp_path), PARAMS)
    assert registered["samples.bakehouse.sales_suppliers"] == [
        "main.ontology.mv_sales",
        "main.ontology.mv_supplier_coverage",
    ]
    assert registered["samples.bakehouse.sales_customers"] == ["main.ontology.mv_sales"]

    term = Term(
        term="Approved Supplier",
        definition="A supplier.",
        data_usage="Source tables: samples.bakehouse.sales_suppliers",
    )
    (linked,) = link_metric_views([term], registered)
    assert linked.metric_views == ["main.ontology.mv_sales", "main.ontology.mv_supplier_coverage"]


def test_registered_view_map_resolved_target_keys_filter_and_no_manifest(tmp_path):
    params = {"catalog": "main", "schema": "ontology", "warehouse_id": "abc-123", "source_catalog": "samples"}
    params["source_schema"] = "bakehouse"
    root = _bundle(tmp_path, manifest=False)
    full = registered_view_map(root, params)
    assert full["samples.bakehouse.sales_suppliers"] == [
        "main.ontology.mv_sales",
        "main.ontology.mv_supplier_coverage",
    ]
    only = registered_view_map(root, params, registered=["main.ontology.mv_supplier_coverage"])
    assert only == {"samples.bakehouse.sales_suppliers": ["main.ontology.mv_supplier_coverage"]}


def test_registered_view_map_needs_target(tmp_path):
    with pytest.raises(ValueError, match="target_catalog"):
        registered_view_map(_bundle(tmp_path), {"source_catalog": "samples", "source_schema": "bakehouse"})


def test_plan_07_uses_the_helper_and_names_nested_joins():
    text = PLAN_07.read_text(encoding="utf-8")
    task2 = next(line for line in text.splitlines() if line.startswith("2. Link metric views"))
    assert "registered_view_map(" in task2
    assert "nested" in task2 and "joins[].joins" in task2
    assert "Do not write your own YAML walk" in task2
