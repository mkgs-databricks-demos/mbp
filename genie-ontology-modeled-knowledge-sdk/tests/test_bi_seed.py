"""Tests for bi_seed: native BI import output as a synthesis seed (B31, D9). Local files only, no API calls."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from genie_ontology_modeled_knowledge_sdk import bi_seed
from genie_ontology_modeled_knowledge_sdk.relationships import MetricViewInfo, RelationshipSet, merge_candidates

SDK_ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "bi_import"
PBI = FIXTURES / "pbi_sales"
TABLEAU = FIXTURES / "tableau_supply"
SKILL = SDK_ROOT / "skills" / "ontology-context-extraction" / "SKILL.md"
PLAN_03 = SDK_ROOT / "templates" / "run" / "plans" / "03_supplemental_context.md"


@pytest.fixture(scope="module")
def seed() -> bi_seed.Seed:
    return bi_seed.ingest([PBI, TABLEAU])


def _all_items(s: bi_seed.Seed) -> list:
    return [*s.metric_views, *s.dimensions, *s.measures, *s.relationships, *s.dashboards]


# --------------------------------------------------------------------------- ingestion


def test_power_bi_import_output(seed):
    src = next(s for s in seed.sources if s.name == "pbi_sales")
    assert src.tool == "power_bi" and src.status == "read"
    assert src.files == ("Sales.pbit", "customers.sql", "metric_views/sales_orders.yml", "sales_overview.json")
    assert dict(src.skipped)["Sales.pbit"].startswith("original BI file")
    part = seed.for_source("pbi_sales")
    mvs = {m.name: m for m in part.metric_views}
    assert set(mvs) == {"sales_orders", "customers"}
    assert mvs["sales_orders"].source_table == "sales_db.dbo.fact_sales"
    assert mvs["sales_orders"].joins == ("dim_date",)
    assert mvs["sales_orders"].measures == ("Total Sales", "Order Count")
    assert mvs["customers"].dimensions == ("Customer Key", "Region")
    total = next(m for m in part.measures if m.name == "Total Sales")
    assert total.expr == "SUM(sales_amount)" and "DAX" in (total.comment or "")
    cross = next(m for m in part.measures if m.name == "Sales per Customer")
    assert cross.metric_view is None and "cross-dataset" in (cross.comment or "")


def test_power_bi_relationships_from_ddl_and_dashboard(seed):
    rels = {r.name: r for r in seed.for_source("pbi_sales").relationships}
    ddl = rels["orders_to_customers"]
    assert (ddl.origin, ddl.status, ddl.cardinality) == ("uc_ddl", "translated", "many_to_one")
    assert (ddl.from_view, ddl.to_view, ddl.using, ddl.on) == ("sales_orders", "customers", ("Customer Key",), None)
    dash = rels["orders_by_customer"]
    assert (dash.origin, dash.status, dash.cardinality) == ("dashboard", "translated", "many_to_one")
    # dataset alias customer_key -> metric view field `Customer Key`; asset dataset keeps field names
    assert dash.on == "sales_orders.`Customer Key` = customers.`Customer Key`"
    assert dash.original == "`orders`.`customer_key` = `customers`.`Customer Key`"


def test_tableau_import_output(seed):
    src = next(s for s in seed.sources if s.name == "tableau_supply")
    assert src.tool == "tableau" and src.status == "read"
    reasons = dict(src.skipped)
    assert reasons["Supply.twb"].startswith("original BI file")
    assert reasons["notes.txt"].startswith("unsupported file type")
    part = seed.for_source("tableau_supply")
    assert [m.name for m in part.metric_views] == ["shipments"]
    assert part.metric_views[0].filter == "status <> 'CANCELLED'"
    rels = {r.name: r for r in part.relationships}
    # reversed equality is normalised to from -> to
    assert rels["ship_to_supplier"].on == "shipments.`Supplier Id` = suppliers.`Supplier Id`"
    assert rels["ship_to_supplier"].status == "translated"
    review = rels["ship_to_supplier_active"]
    assert review.status == "needs_review" and review.on is None
    assert "single equality" in (review.note or "") and "IS NOT NULL" in (review.original or "")


def test_dashboard_layout_hints(seed):
    dash = next(d for d in seed.dashboards if d.source == "tableau_supply")
    assert dash.name == "Supply Review"
    ds = {d.name: d for d in dash.datasets}
    assert ds["ds_ship"].metric_view == "shipments"
    assert ds["ds_ship"].columns["shipped_units"] == "Shipped Units"
    assert ds["ds_suppliers"].metric_view == "suppliers"
    widgets = {w.name: w for w in dash.widgets}
    units = widgets["units_by_month"]
    assert (units.page, units.widget_type, units.title) == ("Supply", "bar", "Units by Ship Month")
    assert units.datasets == ("ds_ship",) and units.fields == ("ship_month", "sum(shipped_units)")
    assert units.position == {"x": 0, "y": 0, "width": 4, "height": 5}
    assert widgets["intro_text"].datasets == ()


def test_every_candidate_is_traced_to_its_bi_object(seed):
    """B31 acceptance: every candidate carries its source BI import object."""
    roots = {"pbi_sales": PBI, "tableau_supply": TABLEAU}
    items = _all_items(seed)
    assert len(items) >= 15
    for item in items:
        source, _, rest = item.source_object.partition(":")
        assert source == item.source, item
        file_part = rest.split("#", 1)[0]
        assert (roots[source] / file_part).is_file(), item.source_object
    for dash in seed.dashboards:
        for sub in (*dash.datasets, *dash.widgets):
            assert sub.source_object.startswith(dash.source_object + "#"), sub


def test_ingest_is_deterministic():
    assert bi_seed.ingest([PBI, TABLEAU]) == bi_seed.ingest([PBI, TABLEAU])


def test_missing_dir_is_reported_not_raised(tmp_path):
    s = bi_seed.ingest(["exports/missing", tmp_path], base_dir=tmp_path)
    assert s.sources[0].status.startswith("error:") and s.sources[0].path == "exports/missing"
    assert s.sources[1].status == "empty"
    assert s.problems and "exports/missing" in s.problems[0]
    assert s.is_empty


def test_duplicate_dir_names_get_unique_source_names(tmp_path):
    (tmp_path / "a" / "pbi").mkdir(parents=True)
    (tmp_path / "b" / "pbi").mkdir(parents=True)
    s = bi_seed.ingest([tmp_path / "a" / "pbi", tmp_path / "b" / "pbi"])
    assert [x.name for x in s.sources] == ["pbi", "pbi_2"]


def test_file_variants(tmp_path):
    d = tmp_path / "imp"
    d.mkdir()
    (d / "orders.lvdash.json").write_text(json.dumps({"datasets": [], "pages": []}), encoding="utf-8")
    (d / "other.lvdash.json").write_text(json.dumps({"x": 1}), encoding="utf-8")
    (d / "mv.json").write_text(json.dumps({"source": "t", "measures": [{"name": "N", "expr": "COUNT(1)"}]}))
    (d / "broken.yml").write_text("a: [", encoding="utf-8")
    (d / "plain.yml").write_text("just: config\n", encoding="utf-8")
    (d / "plain.sql").write_text("SELECT 1;\n", encoding="utf-8")
    (d / ".hidden.yml").write_text("measures: []\n", encoding="utf-8")
    s = bi_seed.ingest([d])
    reasons = dict(s.sources[0].skipped)
    assert reasons["other.lvdash.json"] == "not a dashboard export"
    assert reasons["broken.yml"].startswith("error:")
    assert reasons["plain.yml"].startswith("not a metric view YAML")
    assert reasons["plain.sql"].startswith("no metric view DDL")
    assert ".hidden.yml" not in s.sources[0].files
    assert [x.name for x in s.dashboards] == ["orders"]
    assert [m.name for m in s.metric_views] == ["mv"]


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("/Volumes/c/s/v/pbi", "/Volumes/c/s/v/pbi"),
        ("dbfs:/Volumes/c/s/v/pbi", "/Volumes/c/s/v/pbi"),
        ("/Workspace/Shared/imports", "/Workspace/Shared/imports"),
        ("/Shared/imports", "/Workspace/Shared/imports"),
        ("/Users/someone/imports", "/Workspace/Users/someone/imports"),
        ("/Repos/team/imports", "/Workspace/Repos/team/imports"),
        ("exports/bi", "/proj/exports/bi"),
    ],
)
def test_resolve_dir(raw, expected):
    assert bi_seed.resolve_dir(raw, "/proj") == Path(expected)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("CARDINALITY_MANY_TO_ONE", "many_to_one"),
        ("CARDINALITY_ONE_TO_MANY", "one_to_many"),
        ("MANY TO MANY", "many_to_many"),
        ("one  to one", "one_to_one"),
        ("SIDEWAYS", None),
        (None, None),
    ],
)
def test_cardinality_normalisation(raw, expected):
    assert bi_seed._cardinality(raw) == expected


# --------------------------------------------------------------------------- write / load


def test_write_seed_and_round_trip(seed, tmp_path):
    out = tmp_path / "docs" / "context" / "bi_import"
    written = bi_seed.write_seed(seed, out)
    assert [p.name for p in written] == ["seed.yml", "pbi_sales.md", "tableau_supply.md"]
    text = (out / "seed.yml").read_text(encoding="utf-8")
    assert text.startswith("# BI import SEED")
    assert "never registered as-is" in text
    loaded = bi_seed.load_seed(out / "seed.yml")
    assert loaded == seed
    # writing twice gives identical files
    bi_seed.write_seed(loaded, tmp_path / "again")
    for p in written:
        assert (tmp_path / "again" / p.name).read_text(encoding="utf-8") == p.read_text(encoding="utf-8")


def test_seed_yml_labels_everything_as_seed(seed, tmp_path):
    import yaml

    bi_seed.write_seed(seed, tmp_path)
    doc = yaml.safe_load((tmp_path / "seed.yml").read_text(encoding="utf-8"))
    assert doc["label"] == "seed" and doc["format_status"] == bi_seed.FORMAT_STATUS
    assert set(doc) >= {"metric_views", "dimensions", "measures", "relationships", "sources"}
    for key in ("metric_views", "dimensions", "measures", "relationships", "dashboards"):
        assert all(item["source_object"] for item in doc[key]), key


def test_source_markdown(seed, tmp_path):
    bi_seed.write_seed(seed, tmp_path)
    md = (tmp_path / "tableau_supply.md").read_text(encoding="utf-8")
    assert md.startswith("# BI import seed: tableau_supply")
    assert "Label: **seed**" in md and bi_seed.FORMAT_STATUS in md
    for section in (
        "## Candidate metric views",
        "## Candidate dimensions",
        "## Candidate measures",
        "## Candidate relationships",
        "## Dashboard layout hints",
        "## Skipped files",
    ):
        assert section in md
    assert "needs_review" in md and "tableau_supply:supply_dashboard.json#" in md
    empty = bi_seed.Seed(sources=(bi_seed.SeedSource(name="x", path="x", status="empty"),))
    bi_seed.write_seed(empty, tmp_path / "empty")
    assert (tmp_path / "empty" / "x.md").read_text(encoding="utf-8").count("| none found") == 6


def test_load_seed_rejects_other_yaml(tmp_path):
    p = tmp_path / "x.yml"
    p.write_text("version: 1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="not a BI import seed"):
        bi_seed.load_seed(p)


# --------------------------------------------------------------------------- relationships file merge


def _sdk_views() -> dict[str, MetricViewInfo]:
    return {
        "mv_sales_orders": MetricViewInfo(
            name="mv_sales_orders",
            subdomain="sales",
            fields=frozenset({"Order Date", "Customer Key"}),
            measures=frozenset({"Total Sales"}),
        ),
        "mv_customers": MetricViewInfo(
            name="mv_customers",
            subdomain="customers",
            fields=frozenset({"Customer Key", "Region"}),
            measures=frozenset({"Customer Count"}),
        ),
    }


def test_relationship_candidates_merge_only_through_relationships_file(seed):
    """Seed relationships reach relationships/<domain>.yml only through merge_candidates (validated)."""
    rename = {"sales_orders": "mv_sales_orders", "customers": "mv_customers"}
    subs = {"mv_sales_orders": "sales", "mv_customers": "customers"}
    cands = bi_seed.relationship_candidates(seed.for_source("pbi_sales"), rename=rename, subdomain_of=subs)
    assert {c["name"] for c in cands} == {"orders_to_customers", "orders_by_customer"}
    by_name = {c["name"]: c for c in cands}
    assert by_name["orders_by_customer"]["on"] == "mv_sales_orders.`Customer Key` = mv_customers.`Customer Key`"
    assert by_name["orders_to_customers"]["using"] == ["Customer Key"]
    assert all(c["evidence"].startswith("pbi_sales:") for c in cands)
    merged, messages = merge_candidates(RelationshipSet(domain="sales"), cands, _sdk_views())
    assert messages == []
    assert {r.name for r in merged.relationships} == {"orders_to_customers", "orders_by_customer"}
    assert {r.source for r in merged.relationships} == {"bi_import"}
    # without the rename the import view names are not SDK metric views: rejected with a reason
    raw = bi_seed.relationship_candidates(seed.for_source("pbi_sales"))
    merged2, messages2 = merge_candidates(RelationshipSet(domain="sales"), raw, _sdk_views())
    assert merged2.relationships == () and any("not a metric view of the domain" in m for m in messages2)


def test_needs_review_relationships_are_never_candidates(seed):
    names = {c["name"] for c in bi_seed.relationship_candidates(seed)}
    assert "ship_to_supplier_active" not in names
    assert "ship_to_supplier" in names


# --------------------------------------------------------------------------- run kit entry point


def test_no_inputs_writes_nothing(tmp_path):
    summary = bi_seed.ingest_from_config({"domain_name": "d"}, tmp_path)
    assert summary["status"] == "no_inputs" and summary["written"] == []
    assert not (tmp_path / "docs").exists()


def test_dashboard_inputs_without_import_output_writes_preview_and_owner_request(tmp_path):
    cfg = {"dashboard_inputs": ["/Volumes/c/s/v/bi/Sales.pbix", "/Volumes/c/s/v/bi/Supply.twbx"]}
    summary = bi_seed.ingest_from_config(cfg, tmp_path)
    assert summary["status"] == "import_needed"
    assert summary["written"] == [bi_seed.DEFAULT_PREVIEW_PATH]
    preview = (tmp_path / bi_seed.DEFAULT_PREVIEW_PATH).read_text(encoding="utf-8")
    assert "Sales.pbix" in preview and "Supply.twbx" in preview and "/importBI" in preview
    assert "does not fail" in preview
    (req,) = summary["requests"]
    assert set(req) == {"to", "path", "change", "why", "priority"}
    assert (req["to"], req["priority"], req["path"]) == ("owner", "normal", bi_seed.DEFAULT_PREVIEW_PATH)


def test_empty_import_dir_with_dashboard_inputs(tmp_path):
    (tmp_path / "imports").mkdir()
    cfg = {"bi_import_dirs": ["imports"], "dashboard_inputs": ["/Volumes/c/s/v/bi/Sales.pbix"]}
    summary = bi_seed.ingest_from_config(cfg, tmp_path)
    assert summary["status"] == "import_needed"
    assert "docs/context/bi_import/seed.yml" in summary["written"]
    preview = (tmp_path / bi_seed.DEFAULT_PREVIEW_PATH).read_text(encoding="utf-8")
    assert "`imports`" in preview


def test_seeded_from_config(tmp_path):
    summary = bi_seed.ingest_from_config({"bi_import_dirs": [str(PBI)], "dashboard_inputs": ["x.pbix"]}, tmp_path)
    assert summary["status"] == "seeded" and summary["requests"] == []
    assert summary["written"] == ["docs/context/bi_import/seed.yml", "docs/context/bi_import/pbi_sales.md"]
    assert summary["counts"]["metric_views"] == 2
    assert not (tmp_path / bi_seed.DEFAULT_PREVIEW_PATH).exists()


def test_all_dirs_unreadable_is_blocked(tmp_path):
    summary = bi_seed.ingest_from_config({"bi_import_dirs": ["nope"], "dashboard_inputs": ["x.pbix"]}, tmp_path)
    assert summary["status"] == "blocked" and summary["problems"]
    assert not (tmp_path / bi_seed.DEFAULT_PREVIEW_PATH).exists()


def test_accepts_sdk_config_object(tmp_path, tpch_config):
    from genie_ontology_modeled_knowledge_sdk.config import config_from_dict

    cfg = config_from_dict({**tpch_config, "bi_import_dirs": [str(TABLEAU)]})
    assert bi_seed.ingest_from_config(cfg, tmp_path)["status"] == "seeded"


def test_cli(tmp_path, capsys):
    (tmp_path / "sdk_config.json").write_text(json.dumps({"bi_import_dirs": [str(TABLEAU)]}), encoding="utf-8")
    assert bi_seed.main(["--project-dir", str(tmp_path)]) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "seeded"
    assert (tmp_path / "docs" / "context" / "bi_import" / "tableau_supply.md").is_file()
    assert bi_seed.main(["--project-dir", str(tmp_path), "missing_dir"]) == 1
    capsys.readouterr()
    assert bi_seed.main(["--project-dir", str(tmp_path / "none")]) == 2


# --------------------------------------------------------------------------- skill and run kit plan


def test_context_stage_no_longer_extracts_bi_files_itself():
    """B31 acceptance: the context-extraction skill ingests the seed instead of its own BI extraction."""
    text = SKILL.read_text(encoding="utf-8")
    for needle in ("bi_import_dirs", "bi_seed", "docs/context/bi_import/seed.yml", "docs/previews/bi_import.md"):
        assert needle in text, needle
    for old in ("## Dashboard export hints", "calculation formula", "model.relationships", "crossFilteringBehavior"):
        assert old not in text, old


def test_plan_03_reads_bi_import_dirs():
    text = PLAN_03.read_text(encoding="utf-8")
    for needle in ("bi_import_dirs", "docs/context/bi_import/seed.yml", "docs/previews/bi_import.md", "bi_seed"):
        assert needle in text, needle
