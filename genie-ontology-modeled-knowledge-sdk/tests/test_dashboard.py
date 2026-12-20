"""Companion AI/BI dashboard generation (B20): build, validate, render, seed layout, local metric views."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from genie_ontology_modeled_knowledge_sdk import dashboard, relationships
from genie_ontology_modeled_knowledge_sdk.bi_seed import Seed, SeedDashboard, SeedDataset, SeedWidget

SDK_ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).parent / "fixtures" / "dashboard"
FIX_MVS = FIXTURES / "metric_views"
FIX_RELS = FIXTURES / "relationships" / "shop.yml"
EXPECTED = FIXTURES / "expected_dashboard.json"
TPCH_MVS = SDK_ROOT / "examples" / "tpch" / "ontology-metric-views" / "metric_views"
TPCH_DASHBOARDS = SDK_ROOT / "examples" / "tpch" / "ontology-genie-agents" / "dashboards"
TPCH_FILE = TPCH_DASHBOARDS / "tpch_supply_chain.lvdash.json"
SDK_NAMES = {"mv_shop_costs", "mv_shop_orders", "mv_shop_shipments"}


def _build(**kwargs):
    return dashboard.build(FIX_MVS, relationships.load(FIX_RELS), **kwargs)


def _query(d, name):
    return "".join(next(ds for ds in d["datasets"] if ds["name"] == name)["queryLines"])


def _with_query(d, name, query):
    d = copy.deepcopy(d)
    next(ds for ds in d["datasets"] if ds["name"] == name)["queryLines"] = [query]
    return d


# --------------------------------------------------------------------------- fixture build


def test_fixture_builds_one_valid_dashboard_per_domain():
    result = _build()
    d = result.dashboard
    assert result.domain == "shop"
    assert dashboard.validate_dashboard(d, metric_views=FIX_MVS) == []
    grouped = {"ds_shop_costs", "ds_shop_orders", "ds_shop_shipments"}
    assert {ds["name"] for ds in d["datasets"]} == grouped | {f"{n}_kpi" for n in grouped}
    assert [p["name"] for p in d["pages"]] == [dashboard.KPI_PAGE, "fulfillment", "procurement", "sales"]


def test_fixture_round_trip_matches_expected_file(tmp_path):
    d = dashboard.build_dashboard(FIX_MVS, relationships.load(FIX_RELS))
    path = dashboard.write(d, tmp_path / "shop.lvdash.json")
    assert json.loads(path.read_text(encoding="utf-8")) == d
    assert path.read_text(encoding="utf-8") == dashboard.dumps(d)
    assert json.loads(EXPECTED.read_text(encoding="utf-8")) == d
    assert dashboard.validate_dashboard(json.loads(EXPECTED.read_text(encoding="utf-8")), metric_views=FIX_MVS) == []


def test_kpi_page_has_one_counter_per_view_on_an_ungrouped_dataset():
    from genie_ontology_modeled_knowledge_sdk import benchmark as bm

    d = _build().dashboard
    page = d["pages"][0]
    assert (page["name"], page["displayName"]) == (dashboard.KPI_PAGE, "Overview")
    widgets = [item["widget"] for item in page["layout"]]
    assert [w["name"] for w in widgets] == ["kpi_shop_costs", "kpi_shop_orders", "kpi_shop_shipments"]
    assert {w["spec"]["widgetType"] for w in widgets} == {"counter"}
    assert dashboard.kpi_widget_name("mv_shop_orders") == "kpi_shop_orders"
    kpi = {ds["name"]: "".join(ds["queryLines"]) for ds in d["datasets"] if ds["name"].endswith("_kpi")}
    assert all("GROUP BY" not in q for q in kpi.values())  # a ratio measure is the view's own total
    assert kpi["ds_shop_orders_kpi"].startswith("SELECT MEASURE(`Order Count`) AS order_count")
    assert "mv_shop_costs(min_cost => :min_cost)" in kpi["ds_shop_costs_kpi"]  # parameters stay bound
    tiles = bm.kpi_tiles(d, {"target_catalog": "cat", "target_schema": "sch"})
    assert [t.name for t in tiles] == [w["name"] for w in widgets]
    assert tiles[1].sql.startswith("SELECT `order_count` AS `value` FROM (")
    assert "cat.sch.mv_shop_orders" in tiles[1].sql
    assert dashboard.validate_dashboard(d, metric_views=FIX_MVS) == []


def test_kpi_counters_skip_a_measure_an_earlier_counter_shows():
    import dataclasses

    specs = dashboard.load_domain(FIX_MVS)
    orders = next(s for s in specs if s.name == "mv_shop_orders")
    twin = dataclasses.replace(orders, name="mv_shop_orders_twin")
    d = dashboard.build([*specs, twin], kpi_tiles=True).dashboard
    counters = {
        item["widget"]["name"]: item["widget"]["spec"]["encodings"]["value"]["displayName"]
        for item in d["pages"][0]["layout"]
    }
    assert counters["kpi_shop_orders"] == "Order Count"
    assert counters["kpi_shop_orders_twin"] == "Order Value"  # Order Count is already shown
    assert len(set(counters.values())) == len(counters)


def test_kpi_tiles_off_builds_no_overview_page():
    d = _build(kpi_tiles=False).dashboard
    assert [p["name"] for p in d["pages"]] == ["fulfillment", "procurement", "sales"]
    assert not [ds for ds in d["datasets"] if ds["name"].endswith(dashboard.KPI_DATASET_SUFFIX)]


def test_build_is_deterministic():
    a = dashboard.dumps(dashboard.build_dashboard(FIX_MVS, relationships.load(FIX_RELS)))
    b = dashboard.dumps(dashboard.build_dashboard(FIX_MVS, relationships.load(FIX_RELS)))
    assert a == b


def test_every_measure_is_wrapped_and_views_are_tokenized():
    d = _build().dashboard
    q = _query(d, "ds_shop_orders")
    assert "MEASURE(`Order Count`) AS order_count" in q
    assert "FROM ${target_catalog}.${target_schema}.mv_shop_orders" in q
    for ds in d["datasets"]:
        assert "samples" not in "".join(ds["queryLines"])


def test_relationship_target_is_grouped_by_join_field_and_graph_rendered():
    result = _build()
    q = _query(result.dashboard, "ds_shop_orders")
    assert q.startswith("SELECT `Order Year` AS order_year, MEASURE(")
    graph = result.dashboard["relationshipGraphs"][0]
    assert [r["name"] for r in graph["relationships"]] == ["shipments_to_orders_by_order_year"]
    assert graph["relationships"][0]["cardinality"] == "CARDINALITY_MANY_TO_ONE"
    assert {s["datasetName"] for s in graph["sources"]} == {"ds_shop_orders", "ds_shop_shipments"}
    assert [s["name"] for s in result.skipped_relationships] == ["shipments_to_orders_by_mode_and_year"]


def test_relationships_flag_off_drops_graph():
    d = _build(include_relationships=False).dashboard
    assert "relationshipGraphs" not in d
    assert _build(relationship_mode="off").semantic_model is None


def test_cross_subdomain_relationship_is_rendered():
    """B22: the semantic model comes only from the relationship file, across subdomains."""
    rs = relationships.load(FIX_RELS)
    graph = _build().dashboard["relationshipGraphs"][0]
    rendered = {r["name"] for r in graph["relationships"]}
    cross = [r for r in rs.relationships if r.name in rendered and r.from_subdomain != r.to_subdomain]
    assert [r.name for r in cross] == ["shipments_to_orders_by_order_year"]
    assert rendered <= set(rs.names)


def test_unsupported_cardinality_is_reported(tmp_path, capsys):
    text = FIX_RELS.read_text(encoding="utf-8").replace("cardinality: many_to_many", "cardinality: one_to_one", 1)
    rel_file = tmp_path / "shop.yml"
    rel_file.write_text(text, encoding="utf-8")
    result = dashboard.build(FIX_MVS, relationships.load(rel_file))
    assert "relationshipGraphs" not in result.dashboard
    reasons = {s["name"]: s["reason"] for s in result.skipped_relationships}
    assert "one_to_one" in reasons["shipments_to_orders_by_order_year"]
    assert "single equality" in reasons["shipments_to_orders_by_mode_and_year"]
    out = tmp_path / "dashboards"
    rc = dashboard.main(["build", "--metric-views", str(FIX_MVS), "--relationships", str(rel_file), "--out", str(out)])
    assert rc == 0
    assert "SKIPPED relationship shipments_to_orders_by_order_year" in capsys.readouterr().out


def test_relationship_mode_suggest_writes_semantic_model_notes(tmp_path):
    """B22 fallback: suggest leaves relationshipGraphs out of the file and writes docs/dashboards/."""
    applied = _build()
    assert applied.relationship_mode == "apply"
    assert dashboard.write_semantic_model_notes(applied, tmp_path) is None
    result = _build(relationship_mode="suggest")
    assert "relationshipGraphs" not in result.dashboard
    assert result.semantic_model == applied.dashboard["relationshipGraphs"][0]
    notes = dashboard.write_semantic_model_notes(result, tmp_path)
    assert notes == tmp_path / "docs" / "dashboards" / "shop_semantic_model.md"
    text = notes.read_text(encoding="utf-8")
    assert "shipments_to_orders_by_order_year" in text and "Genie Code" in text
    assert "shipments_to_orders_by_mode_and_year" in text  # skipped, reported
    with pytest.raises(ValueError, match="relationship_mode"):
        _build(relationship_mode="bogus")


def test_render_params_from_resolved_target_file(tmp_path):
    resolved = {"catalog": "cat", "schema": "sch", "warehouse_id": "w", "source": "x"}
    assert dashboard.render_params(resolved) == {"target_catalog": "cat", "target_schema": "sch"}
    assert dashboard.render_params({"target_catalog": "a", "catalog": "b"}) == {"target_catalog": "a"}
    src = dashboard.write(_build().dashboard, tmp_path / "dashboards" / "shop.lvdash.json")
    params = tmp_path / "resolved_target.json"
    params.write_text(json.dumps(resolved), encoding="utf-8")
    assert dashboard.main(["render", str(src.parent), "--params", str(params)]) == 0
    rendered = (tmp_path / ".rendered" / "shop.lvdash.json").read_text(encoding="utf-8")
    assert "cat.sch.mv_shop_orders" in rendered and "${target_" not in rendered


def test_bundle_resource_uses_bundle_variables():
    """B21: data access, grants, warehouse and names come from bundle variables; no publish key (D5)."""
    entry = dashboard.bundle_resource("shop", "Shop Dashboard")
    assert entry == {
        "shop": {
            "display_name": "Shop Dashboard",
            "file_path": "../.rendered/shop.lvdash.json",
            "warehouse_id": "${var.warehouse_id}",
            "dataset_catalog": "${var.catalog}",
            "dataset_schema": "${var.schema}",
            "embed_credentials": "${var.dashboard_data_access.embed_credentials}",
            "permissions": "${var.dashboard_permissions}",
        }
    }


def test_metric_view_parameters_bound_to_dashboard_parameters():
    d = _build().dashboard
    q = _query(d, "ds_shop_costs")
    assert "mv_shop_costs(min_cost => :min_cost)" in q
    ds = next(ds for ds in d["datasets"] if ds["name"] == "ds_shop_costs")
    assert ds["parameters"][0]["keyword"] == "min_cost"
    assert ds["parameters"][0]["dataType"] == "DECIMAL"
    unbound = _with_query(d, "ds_shop_costs", q.replace("(min_cost => :min_cost)", ""))
    assert any("not bound" in e for e in dashboard.validate_dashboard(unbound, metric_views=FIX_MVS))
    undeclared = copy.deepcopy(d)
    next(x for x in undeclared["datasets"] if x["name"] == "ds_shop_costs").pop("parameters")
    assert any(":min_cost is not declared" in e for e in dashboard.validate_dashboard(undeclared))


def test_unqualified_style_validates():
    d = _build(style=dashboard.UNQUALIFIED_STYLE).dashboard
    assert "FROM mv_shop_orders\n" in _query(d, "ds_shop_orders")
    assert dashboard.validate_dashboard(d, metric_views=FIX_MVS) == []


def test_more_than_one_domain_is_refused():
    specs = [
        dashboard.MetricViewSpec("mv_a", "one", "x", (dashboard.FileDimension("D"),), (dashboard.FileMeasure("M"),)),
        dashboard.MetricViewSpec("mv_b", "two", "y", (dashboard.FileDimension("D"),), (dashboard.FileMeasure("M"),)),
    ]
    with pytest.raises(ValueError, match="one dashboard per domain"):
        dashboard.build(specs)
    assert dashboard.build(specs, domain="one").domain == "one"


# --------------------------------------------------------------------------- validator rejections


def test_validator_rejects_measure_outside_measure_call():
    d = _build().dashboard
    bad = _with_query(
        d,
        "ds_shop_orders",
        "SELECT `Order Year` AS order_year, SUM(amount) AS v "
        "FROM ${target_catalog}.${target_schema}.mv_shop_orders GROUP BY ALL",
    )
    assert any("outside MEASURE()" in e for e in dashboard.validate_dashboard(bad))
    bare = _with_query(
        d,
        "ds_shop_orders",
        "SELECT `Order Year` AS order_year, `Order Count` AS order_count "
        "FROM ${target_catalog}.${target_schema}.mv_shop_orders GROUP BY ALL",
    )
    errors = dashboard.validate_dashboard(bare, metric_views=FIX_MVS)
    assert any("'Order Count' must be wrapped in MEASURE()" in e for e in errors)


@pytest.mark.parametrize(
    ("ref", "message"),
    [
        ("main.shop.mv_shop_orders", "literal catalog"),
        ("`main`.`shop`.mv_shop_orders", "literal catalog"),
        ("shop.mv_shop_orders", "literal schema"),
        ("${source_catalog}.${source_schema}.orders", "SDK metric views"),
    ],
)
def test_validator_rejects_literal_catalog_and_source_tokens(ref, message):
    d = _build().dashboard
    bad = _with_query(d, "ds_shop_orders", f"SELECT MEASURE(`Order Count`) AS order_count FROM {ref} GROUP BY ALL")
    assert any(message in e for e in dashboard.validate_dashboard(bad))


def test_validator_rejects_non_sdk_views_and_joins():
    d = _build().dashboard
    other = _with_query(
        d,
        "ds_shop_orders",
        "SELECT MEASURE(`Order Count`) AS order_count FROM ${target_catalog}.${target_schema}.seed_sales",
    )
    assert any("not an SDK metric view" in e for e in dashboard.validate_dashboard(other, metric_views=SDK_NAMES))
    joined = _with_query(
        d,
        "ds_shop_orders",
        "SELECT 1 AS x FROM ${target_catalog}.${target_schema}.mv_shop_orders a "
        "JOIN ${target_catalog}.${target_schema}.mv_shop_costs b ON a.x = b.x",
    )
    assert any("exactly one SDK metric view" in e for e in dashboard.validate_dashboard(joined))


@pytest.mark.parametrize(
    "key",
    ["embed_credentials", "publish", "run_as", "dataAccessMode", "warehouse_id", "genie_space_id", "enableGenie"],
)
def test_validator_rejects_publish_run_as_and_genie_settings(key):
    d = _build().dashboard
    d["uiSettings"] = {key: True}
    assert any("D5, D6" in e for e in dashboard.validate_dashboard(d))


def test_generated_file_has_no_forbidden_settings():
    d = _build().dashboard
    text = json.dumps(d).lower()
    for word in ("publish", "run_as", "runas", "embed", "genie", "warehouse"):
        assert word not in text


def test_validator_rejects_unknown_widget_column_and_dataset():
    d = _build().dashboard
    widget = d["pages"][0]["layout"][0]["widget"]
    widget["queries"][0]["query"]["fields"][0]["expression"] = "`nope`"
    assert any("column nope" in e for e in dashboard.validate_dashboard(d))
    widget["queries"][0]["query"]["datasetName"] = "missing"
    assert any("unknown dataset missing" in e for e in dashboard.validate_dashboard(d))


# --------------------------------------------------------------------------- seed layout (B31, D9)


def _seed():
    ds = SeedDataset("s1", "pbi:sales.json#s1", metric_view="main.seed.seed_sales", columns={"amt": "Amount"})
    widget = SeedWidget(
        "w1",
        "pbi:sales.json#w1",
        page="Executive Overview",
        title="Orders per Year",
        widget_type="line",
        datasets=("s1",),
        position={"x": 0, "y": 0, "width": 6, "height": 4},
    )
    return Seed(dashboards=(SeedDashboard("Sales", "pbi", "pbi:sales.json", "sales.json", (ds,), (widget,)),))


def test_seed_layout_is_followed_but_datasets_read_sdk_views_only():
    result = _build(seed=_seed(), seed_rename={"seed_sales": "mv_shop_orders"})
    d = result.dashboard
    assert result.seed_hints == {"mv_shop_orders": "w1"}
    assert d["pages"][0]["name"] == dashboard.KPI_PAGE  # generated KPI page first, then the seed's pages
    page = d["pages"][1]
    assert page["displayName"] == "Executive Overview"
    first = page["layout"][0]
    assert first["position"] == {"x": 0, "y": 0, "width": 6, "height": 4}
    assert first["widget"]["spec"]["frame"]["title"] == "Orders per Year"
    assert first["widget"]["spec"]["widgetType"] == "line"
    assert page["layout"][1]["position"]["y"] >= 4
    text = json.dumps(d)
    assert "seed_sales" not in text and "main.seed" not in text
    assert dashboard.validate_dashboard(d, metric_views=SDK_NAMES) == []


def test_seed_without_mapping_gives_no_hints():
    result = _build(seed=_seed())
    assert result.seed_hints == {}
    assert result.dashboard == _build().dashboard


# --------------------------------------------------------------------------- local metric views (D7)


GOOD_LOCAL = {
    "name": "orders_by_region",
    "base": "mv_shop_orders",
    "fields": ["Region"],
    "measures": {"dash_value_per_order": "MEASURE(`Order Value`) / MEASURE(`Order Count`)"},
}


@pytest.mark.parametrize("mode", ["off", "suggest"])
def test_no_local_metric_views_outside_apply_extend(mode):
    result = _build(local_mv_mode=mode, local_metric_views=[GOOD_LOCAL])
    assert not any(ds["name"].startswith(dashboard.LOCAL_PREFIX) for ds in result.dashboard["datasets"])
    assert dashboard.validate_dashboard(result.dashboard, local_mv_mode=mode) == []


def test_apply_extend_renders_local_metric_view():
    result = _build(local_mv_mode="apply_extend", local_metric_views=[GOOD_LOCAL])
    d = result.dashboard
    q = _query(d, "local_orders_by_region")
    assert "MEASURE(`Order Value`) / MEASURE(`Order Count`) AS dash_value_per_order" in q
    assert dashboard.validate_dashboard(d, metric_views=FIX_MVS, local_mv_mode="apply_extend") == []
    errors = dashboard.validate_dashboard(d, metric_views=FIX_MVS, local_mv_mode="suggest")
    assert any("only with local_mv_mode apply_extend" in e for e in errors)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"source": "${source_catalog}.${source_schema}.orders"}, "adds no sources, joins or filters"),
        ({"joins": [{"name": "x"}]}, "adds no sources, joins or filters"),
        ({"filter": "region = 'EU'"}, "adds no sources, joins or filters"),
        ({"measures": {"value_per_order": "MEASURE(`Order Value`)"}}, "must be an identifier starting with 'dash_'"),
        ({"measures": {"dash_x": "SUM(amount)"}}, "MEASURE() of base measures only"),
        ({"base": "mv_shop_costs", "fields": ["Part Type"]}, "cannot be extended"),
        ({"base": "seed_sales"}, "not an SDK metric view"),
    ],
)
def test_local_metric_view_rules(change, message):
    spec = {**GOOD_LOCAL, **change}
    if change.get("base") == "mv_shop_costs":
        spec["measures"] = {"dash_cost": "MEASURE(`Total Cost`)"}
    specs = {s.name: s for s in dashboard.load_domain(FIX_MVS)}
    errors = dashboard.validate_local_metric_view(dashboard.LocalMetricView.from_dict(spec), specs)
    assert any(message in e for e in errors), errors
    with pytest.raises(ValueError):
        _build(local_mv_mode="apply_extend", local_metric_views=[spec])


def test_local_measure_colliding_with_uc_measure_is_rejected():
    specs = {s.name: s for s in dashboard.load_domain(FIX_MVS)}
    dup = dashboard.LocalMetricView.from_dict(GOOD_LOCAL)
    assert dashboard.validate_local_metric_view(dup, specs, taken_measures=["dash_value_per_order"])
    d = _build(local_mv_mode="apply_extend", local_metric_views=[GOOD_LOCAL]).dashboard
    bad = _with_query(
        d,
        "local_orders_by_region",
        "SELECT `Region` AS region, MEASURE(`Order Value`) AS order_value "
        "FROM ${target_catalog}.${target_schema}.mv_shop_orders GROUP BY ALL",
    )
    errors = dashboard.validate_dashboard(bad, metric_views=FIX_MVS, local_mv_mode="apply_extend")
    assert any("must start with 'dash_'" in e for e in errors)
    assert any("collides with a UC measure" in e for e in errors)
    filtered = _with_query(
        d,
        "local_orders_by_region",
        "SELECT `Region` AS region, MEASURE(`Order Value`) AS dash_v "
        "FROM ${target_catalog}.${target_schema}.mv_shop_orders WHERE `Region` = 'EU' GROUP BY ALL",
    )
    errors = dashboard.validate_dashboard(filtered, metric_views=FIX_MVS, local_mv_mode="apply_extend")
    assert any("adds no joins or filters" in e for e in errors)
    param = _with_query(
        d,
        "local_orders_by_region",
        "SELECT `Part Type` AS part_type, MEASURE(`Total Cost`) AS dash_c "
        "FROM ${target_catalog}.${target_schema}.mv_shop_costs(min_cost => 0) GROUP BY ALL",
    )
    errors = dashboard.validate_dashboard(param, metric_views=FIX_MVS, local_mv_mode="apply_extend")
    assert any("parameterized" in e for e in errors)


@pytest.mark.parametrize(
    ("mode", "path"),
    [("apply_extend", dashboard.LOCAL_MV_BACKLOG), ("suggest", dashboard.LOCAL_MV_PREVIEW), ("off", None)],
)
def test_local_mv_notes_by_mode(tmp_path, mode, path):
    result = _build(local_mv_mode=mode, local_metric_views=[GOOD_LOCAL])
    written = dashboard.write_local_mv_notes(result, tmp_path)
    if path is None:
        assert written is None
        assert not (tmp_path / "docs").exists()
    else:
        assert written == tmp_path / path
        assert "dash_value_per_order" in written.read_text(encoding="utf-8")


# --------------------------------------------------------------------------- render and CLI


def test_render_substitutes_tokens_and_rejects_unsafe_values():
    d = _build().dashboard
    out = dashboard.render(d, {"target_catalog": "dev_cat", "target_schema": "sch"})
    assert "FROM dev_cat.sch.mv_shop_orders" in _query(out, "ds_shop_orders")
    assert "${" in _query(d, "ds_shop_orders")  # input untouched
    with pytest.raises(ValueError):
        dashboard.render(d, {"target_catalog": "x; DROP", "target_schema": "s"})
    queries = dict(dashboard.dataset_queries(d, {"target_catalog": "c", "target_schema": "s"}))
    assert "mv_shop_costs(min_cost => '0')" in queries["ds_shop_costs"]


def test_cli_build_validate_render(tmp_path, capsys):
    out = tmp_path / "ontology-genie-agents" / "dashboards"
    args = ["build", "--metric-views", str(FIX_MVS), "--relationships", str(FIX_RELS), "--out", str(out)]
    assert dashboard.main(args) == 0
    file = out / "shop.lvdash.json"
    assert file.is_file()
    assert dashboard.main(["validate", str(file), "--metric-views", str(FIX_MVS)]) == 0
    params = json.dumps({"target_catalog": "c", "target_schema": "s"})
    assert dashboard.main(["render", str(out), "--params", params]) == 0
    rendered = tmp_path / "ontology-genie-agents" / ".rendered" / "shop.lvdash.json"
    assert "FROM c.s.mv_shop_orders" in rendered.read_text(encoding="utf-8")
    bad = tmp_path / "bad.lvdash.json"
    bad.write_text(json.dumps(_with_query(json.loads(file.read_text()), "ds_shop_orders", "SELECT 1 FROM a.b.c")))
    assert dashboard.main(["validate", str(bad)]) == 1
    assert "literal catalog" in capsys.readouterr().out


# --------------------------------------------------------------------------- TPC-H (gate check dashboard_file)


def test_tpch_has_exactly_one_dashboard_file():
    assert sorted(p.name for p in TPCH_DASHBOARDS.glob("*.lvdash.json")) == ["tpch_supply_chain.lvdash.json"]


def test_tpch_dashboard_file_validates_against_sdk_metric_views():
    d = json.loads(TPCH_FILE.read_text(encoding="utf-8"))
    assert dashboard.validate_dashboard(d) == []
    assert dashboard.validate_dashboard(d, metric_views=TPCH_MVS) == []


def test_tpch_dashboard_covers_every_subdomain():
    d = json.loads(TPCH_FILE.read_text(encoding="utf-8"))
    specs = {s.name: s for s in dashboard.load_domain(TPCH_MVS, "tpch_supply_chain")}
    read = set()
    for _, sql in dashboard.dataset_queries(d):
        read |= {name for name in specs if f".{name}\n" in sql or f".{name}(" in sql}
    assert read == set(specs)
    assert {specs[n].subdomain for n in read} == {"sales", "fulfillment", "procurement"}
    assert {p["name"] for p in d["pages"]} == {dashboard.KPI_PAGE, "sales", "fulfillment", "procurement"}


def test_tpch_dashboard_relationships_come_from_the_relationship_file():
    d = json.loads(TPCH_FILE.read_text(encoding="utf-8"))
    rel_file = SDK_ROOT / "examples" / "tpch" / "ontology-metric-views" / "relationships" / "tpch_supply_chain.yml"
    rs = relationships.load(rel_file)
    names = {r["name"] for g in d.get("relationshipGraphs", []) for r in g["relationships"]}
    assert names and names <= set(rs.names)


# --------------------------------------------------------------------------- 0.2.1: names and queryName

LONG_A = "ds_bakehouse_retail_sales_customer_activity_customer_transaction_count"  # 70 chars
LONG_B = "ds_bakehouse_retail_sales_customer_activity_customer_transaction_value"  # same 54-char prefix


def test_widget_names_are_capped_at_63_with_a_stable_hash_suffix():
    assert dashboard.MAX_WIDGET_NAME == 63
    assert dashboard._widget_name("ds_shop_orders_order_count") == "ds_shop_orders_order_count"
    a, b = dashboard._widget_name(LONG_A), dashboard._widget_name(LONG_B)
    assert len(a) <= 63 and len(b) <= 63
    assert a != b  # same readable prefix, different full names
    assert a == dashboard._widget_name(LONG_A)  # deterministic across builds
    assert a.startswith(LONG_A[:40]) and dashboard._NAME_RE.match(a)
    exactly = "x" * 63
    assert dashboard._widget_name(exactly) == exactly


def test_kpi_widget_name_stays_equal_to_the_counter_name_when_long():
    mv = "mv_" + "bakehouse_retail_sales_customer_activity_by_franchise_and_month"
    name = dashboard.kpi_widget_name(mv)
    assert len(name) <= 63
    w = dashboard._counter_widget("kpi_" + mv[3:], "ds_x_kpi", "a", "A")
    assert w["name"] == name  # benchmark tile:<name> tags keep matching the widget


def test_counter_widgets_name_their_query():
    d = _build().dashboard
    widgets = [it["widget"] for p in d["pages"] for it in p["layout"]]
    counters = [w for w in widgets if w["spec"]["widgetType"] == "counter"]
    assert counters
    for w in counters:
        assert w["spec"]["data"] == {"queryName": w["queries"][0]["name"]}


def test_validate_flags_long_widget_names_and_a_missing_query_name():
    d = copy.deepcopy(_build().dashboard)
    counter = d["pages"][0]["layout"][0]["widget"]
    del counter["spec"]["data"]
    chart = d["pages"][1]["layout"][0]["widget"]
    chart["name"] = LONG_A
    errors = dashboard.validate_dashboard(d)
    assert any(counter["name"] in e and "spec.data.queryName" in e for e in errors)
    assert any(LONG_A in e and "limit is 63" in e for e in errors)
    chart["spec"]["data"] = {"queryName": "other"}  # names a query the widget does not have
    assert any("spec.data.queryName" in e and LONG_A in e for e in dashboard.validate_dashboard(d))
