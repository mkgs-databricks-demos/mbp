"""Tests for wikis.py (build-2 B25): drafts, sensitive lint, idempotent upsert, disabled feature.

Mocked only: a fake ``WikisClient`` and a fake ``WorkspaceClient`` stand in for
the wikis REST API (B17 C13 shapes). The live check on TPC-H is session 76.
"""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from genie_ontology_modeled_knowledge_sdk import pages, wikis

SDK_ROOT = Path(__file__).resolve().parents[1]
TPCH = SDK_ROOT / "examples" / "tpch"
PROFILES_DIR = TPCH / "docs" / "data_profiles"
MV_DIR = TPCH / "ontology-metric-views" / "metric_views"
GLOSSARY_DIR = TPCH / "docs" / "semantics"

PROFILE = """# Profile: main.sales.orders

* Rows: 1,000 | Size: 10 bytes | Files: 1 | Figures: exact
* Grain: one row per order | Primary key: order_id (verified by pattern C: 0 duplicate rows) | Role: fact
* Update cadence: batch daily (last data write 2026-12-01)

## Columns
| column | type | null_rate | distinct | uniqueness_ratio | role | comment |
|---|---|---|---|---|---|---|
| order_id | bigint | 0.0 | 1,000 | 1.0 | key |  |

## Keys and joins
| column | references | orphan_rate | verified_cardinality |
|---|---|---|---|
| customer_id | main.sales.customers.(customer_id) | 0.0 | many_to_one |

## Wiki inputs
* Description: Sales order headers, one row per order.
* Caveat: Cancelled orders stay in the table; filter on status for booked revenue.

## Data quality flags
* none
"""

MV_DOC = {
    "version": 1.1,
    "comment": "Order metrics at order grain. Excludes test orders.",
    "source": "${source_catalog}.${source_schema}.orders",
    "joins": [
        {"name": "customer", "source": "${source_catalog}.${source_schema}.customers", "cardinality": "many_to_one"}
    ],
    "dimensions": [{"name": "Order Date", "expr": "source.order_date"}],
    "measures": [{"name": "Order Count", "expr": "COUNT(1)"}],
    "subdomain": "sales",
}

PAGES = [
    {"term": "Order", "source_tables": ["main.sales.orders"]},
    {"term": "Order Count", "data_usage": "Measure `Order Count` in mv_sales_orders."},
    {"term": "Unrelated", "source_tables": ["main.hr.people"]},
]


class FakeWikis:
    """In-memory wikis API: ``wikis`` maps a table full name to its wiki."""

    def __init__(self, manage: bool | set[str] = True, get_error: Exception | None = None) -> None:
        self.wikis: dict[str, dict[str, Any]] = {}
        self.manage = manage
        self.get_error = get_error
        self.updates: list[tuple[str, dict[str, Any], list[str]]] = []

    def get(self, full_name: str) -> dict[str, Any] | None:
        if self.get_error is not None:
            raise self.get_error
        return dict(self.wikis[full_name]) if full_name in self.wikis else None

    def update(self, full_name: str, payload: dict[str, Any], update_mask: list[str]) -> dict[str, Any]:
        assert update_mask, "update_mask is required (C13)"
        assert set(payload) == set(update_mask)
        self.updates.append((full_name, payload, update_mask))
        wiki = self.wikis.setdefault(full_name, {"name": f"tables/{full_name}/page", "state": "DRAFT"})
        wiki.update(payload)
        return dict(wiki)

    def has_manage(self, full_name: str) -> bool:
        return self.manage if isinstance(self.manage, bool) else full_name in self.manage


@pytest.fixture
def drafts() -> dict[str, str]:
    return wikis.draft_wikis({"orders": PROFILE}, {"mv_sales_orders": MV_DOC}, PAGES)


# --------------------------------------------------------------------------- drafts


def test_draft_per_table_and_metric_view(drafts):
    assert sorted(drafts) == ["main.sales.orders", "mv_sales_orders"]
    table = wikis.parse_draft(drafts["main.sales.orders"])
    assert table.kind == "table"
    assert table.description == "Sales order headers, one row per order."
    assert "One row per order." in table.body and "`order_id`" in table.body
    assert "Cancelled orders stay in the table" in table.body
    assert "main.sales.customers" in table.body and "many_to_one" in table.body
    assert table.sources == ("Order",)
    mv = wikis.parse_draft(drafts["mv_sales_orders"])
    assert mv.kind == "metric_view"
    assert mv.description == "Order metrics at order grain."
    assert "Source table: `orders` (one row per order)." in mv.body
    assert "Excludes test orders." in mv.body and "`Order Count`" in mv.body
    assert "${" not in drafts["mv_sales_orders"]
    assert mv.sources == ("Order", "Order Count")


def test_draft_falls_back_to_quality_flags_without_wiki_inputs():
    text = PROFILE.split("## Wiki inputs")[0] + "## Data quality flags\n* Some orders have no customer.\n"
    d = wikis.parse_draft(wikis.draft_wikis({"o": text}, {}, [])["main.sales.orders"])
    assert d.description == "Fact table: one row per order."
    assert "Some orders have no customer." in d.body


def test_drafts_are_deterministic_and_round_trip(drafts):
    again = wikis.draft_wikis({"orders": PROFILE}, {"mv_sales_orders": MV_DOC}, list(reversed(PAGES)))
    assert again == drafts
    for text in drafts.values():
        assert wikis.render_draft(wikis.parse_draft(text)) == text


def test_one_to_many_join_is_a_caveat():
    doc = dict(MV_DOC, joins=[{"name": "lines", "source": "x.y.lines", "cardinality": "one_to_many"}])
    body = wikis.parse_draft(wikis.draft_wikis({}, {"mv": doc}, [])["mv"]).body
    assert "one_to_many" in body and "not a query-time join input" in body


def test_tpch_drafts_every_source_table_and_metric_view_and_lint_clean():
    profiles = wikis.load_profiles(PROFILES_DIR)
    views = wikis.load_metric_views(MV_DIR)
    drafts = wikis.draft_wikis(profiles, views, pages.parse_glossary(GLOSSARY_DIR))
    tables = {p.split("Profile:")[1].split()[0] for p in profiles.values()}
    assert len(tables) >= 8 and len(views) == 7
    assert set(drafts) == tables | set(views)
    assert wikis.lint_drafts(drafts) == {}
    for text in drafts.values():
        d = wikis.parse_draft(text)
        assert d.description and len(d.description) <= wikis.MAX_DESCRIPTION
        assert "## Grain" in d.body


def test_write_drafts(tmp_path, drafts):
    paths = wikis.write_drafts(drafts, tmp_path)
    assert paths == [f"{wikis.WIKIS_DIR}/main.sales.orders.md", f"{wikis.WIKIS_DIR}/mv_sales_orders.md"]
    assert (tmp_path / paths[0]).read_text() == drafts["main.sales.orders"]
    with pytest.raises(ValueError):
        wikis.write_drafts({"../escape": "x"}, tmp_path)


def test_parse_draft_rejects_bad_files():
    with pytest.raises(ValueError):
        wikis.parse_draft("no front matter")
    with pytest.raises(ValueError):
        wikis.parse_draft("---\nobject: a.b.c\nkind: schema\n---\nbody\n")


# --------------------------------------------------------------------------- lint


@pytest.mark.parametrize(
    "line, rule",
    [
        ("Contact jane.doe@example.com for access.", "email address"),
        ("SSN 123-45-6789 appears in notes.", "US social security number"),
        ("Call 25-989-741-2988 for the customer.", "phone number"),
        ("Card 4111 1111 1111 1111 was used.", "payment card number"),
        ("Seen from 10.0.0.12 only.", "IP address"),
        ("Account 123456789012 is the largest.", "long numeric identifier"),
        ("Example: Customer#000000001 has the most orders.", "record identifier value"),
        ("member id: M12345 is duplicated.", "personal identifier value"),
        ("patient_id = 99812 has two visits.", "personal identifier value"),
        ("DOB 1980-01-02 for the oldest member.", "date of birth value"),
        ("Sample values: ACME, Globex, Initech.", "sample values"),
        ("Top values: BUILDING (20%), FURNITURE (20%).", "sample values"),
    ],
)
def test_lint_blocks_sample_values_and_identifiers(line, rule):
    findings = wikis.lint_sensitive(f"Clean first line.\n{line}")
    assert f"line 2: {rule}" in findings


@pytest.mark.parametrize(
    "line",
    [
        "250,011 of 750,000 customers (33.3%) have no orders.",
        "Primary key: `c_custkey` (verified in deep EDA).",
        "Update cadence: batch daily, last write 2026-12-01.",
        "Joins `samples.tpch.orders` on `o_custkey = c_custkey` (many_to_one).",
        "Orphan rate 0.0; DBSQL 2026.47.",
    ],
)
def test_lint_allows_counts_keys_and_dates(line):
    assert wikis.lint_sensitive(line) == []


def test_lint_findings_do_not_echo_the_value():
    findings = wikis.lint_sensitive("mail jane.doe@example.com")
    assert findings and all("jane" not in f for f in findings)


def test_lint_blocks_a_fixture_with_identifiers_from_upsert(drafts):
    leak = "* Caveat: customer id: 4521 placed most orders; mail jane@example.com\n"
    leaky = PROFILE.replace("* Caveat: Cancelled", leak + "* Caveat: Cancelled")
    bad = wikis.draft_wikis({"o": leaky}, {}, [])
    assert wikis.lint_drafts(bad)
    client = FakeWikis()
    result = wikis.upsert_wikis(client, bad)
    assert [r["action"] for r in result["results"]] == ["blocked"]
    assert "4521" not in result["results"][0]["reason"] and "jane" not in result["results"][0]["reason"]
    assert client.updates == [] and result["changes"] == 0


# --------------------------------------------------------------------------- upsert


def test_apply_upsert_creates_drafts_and_second_run_makes_no_changes(drafts):
    client = FakeWikis()
    first = wikis.upsert_wikis(client, drafts, catalog="dev_cat", schema="mv_schema")
    assert first["mode"] == "apply" and first["changes"] == 2
    assert {r["full_name"] for r in first["results"]} == {"main.sales.orders", "dev_cat.mv_schema.mv_sales_orders"}
    assert all(r["action"] == "created" and r["state"] == "DRAFT" for r in first["results"])
    assert all(mask == ["body", "description", "state"] for _, _, mask in client.updates)
    n = len(client.updates)
    second = wikis.upsert_wikis(client, drafts, catalog="dev_cat", schema="mv_schema")
    assert second["changes"] == 0 and len(client.updates) == n
    assert all(r["action"] == "unchanged" for r in second["results"])


def test_changed_body_updates_only_that_field(drafts):
    client = FakeWikis()
    wikis.upsert_wikis(client, drafts, catalog="c", schema="s")
    client.wikis["main.sales.orders"]["body"] = "edited by hand"
    result = wikis.upsert_wikis(client, drafts, catalog="c", schema="s")
    assert result["changes"] == 1
    assert client.updates[-1][2] == ["body"]


def test_publish_is_opt_in_and_never_unpublishes(drafts):
    client = FakeWikis()
    wikis.upsert_wikis(client, drafts, publish=True, catalog="c", schema="s")
    assert {w["state"] for w in client.wikis.values()} == {"PUBLISHED"}
    again = wikis.upsert_wikis(client, drafts, catalog="c", schema="s")
    assert again["changes"] == 0
    assert {w["state"] for w in client.wikis.values()} == {"PUBLISHED"}


def test_publish_promotes_existing_drafts(drafts):
    client = FakeWikis()
    wikis.upsert_wikis(client, drafts, catalog="c", schema="s")
    result = wikis.upsert_wikis(client, drafts, publish=True, catalog="c", schema="s")
    assert result["changes"] == 2 and all(u[2] == ["state"] for u in client.updates[-2:])


def test_dry_run_reads_only(drafts):
    client = FakeWikis()
    result = wikis.upsert_wikis(client, drafts, catalog="c", schema="s", dry_run=True)
    assert client.updates == [] and result["changes"] == 0
    assert {r["action"] for r in result["results"]} == {"would_create"}


def test_metric_view_without_catalog_is_skipped(drafts):
    result = wikis.upsert_wikis(FakeWikis(), drafts)
    by_obj = {r["object"]: r for r in result["results"]}
    assert by_obj["mv_sales_orders"]["action"] == "skipped"
    assert by_obj["main.sales.orders"]["action"] == "created"


def test_missing_manage_skips_with_owner_request(drafts):
    client = FakeWikis(manage={"c.s.mv_sales_orders"})
    result = wikis.upsert_wikis(client, drafts, catalog="c", schema="s")
    by_obj = {r["object"]: r for r in result["results"]}
    assert by_obj["main.sales.orders"]["action"] == "skipped" and "MANAGE" in by_obj["main.sales.orders"]["reason"]
    assert by_obj["mv_sales_orders"]["action"] == "created"
    assert result["mode"] == "apply"
    assert any("main.sales.orders" in r["change"] and r["to"] == "owner" for r in result["requests"])


@pytest.mark.parametrize(
    "error",
    [
        wikis.WikiFeatureError("FEATURE_DISABLED: wikis are not enabled for this account"),
        wikis.WikiFeatureError("403 PERMISSION_DENIED"),
    ],
)
def test_disabled_feature_response_drops_to_suggest(drafts, error):
    client = FakeWikis(get_error=error)
    result = wikis.upsert_wikis(client, drafts, catalog="c", schema="s")
    assert result["mode"] == "suggest"
    assert result["changes"] == 0 and client.updates == []
    assert all(r["action"] == "skipped" for r in result["results"])
    assert result["warnings"] and "using suggest" in result["warnings"][0]
    assert result["requests"] and all(r["priority"] == "normal" for r in result["requests"])


def test_wikis_mode_follows_resolve_modes(tpch_config):
    cfg = dict(tpch_config, features={"previews": {"wikis": "apply"}})
    assert wikis.wikis_mode(cfg, {"wikis": "enabled"}) == "apply"
    assert wikis.wikis_mode(cfg, {"wikis": "disabled"}) == "suggest"
    assert wikis.wikis_mode(dict(tpch_config, features={"previews": {"wikis": "off"}}), None) == "off"


# --------------------------------------------------------------------------- REST client


class FakeApi:
    def __init__(self, responses: dict[tuple[str, str], Any]) -> None:
        self.responses = responses
        self.calls: list[tuple[str, str, Any, Any]] = []

    def do(self, method: str, path: str, query: Any = None, body: Any = None) -> Any:
        self.calls.append((method, path, query, body))
        resp = self.responses.get((method, path))
        if isinstance(resp, Exception):
            raise resp
        return resp


def _ws(api: FakeApi, owner: str = "someone_else") -> Any:
    obj = SimpleNamespace(owner=owner)
    return SimpleNamespace(
        api_client=api,
        current_user=SimpleNamespace(me=lambda: SimpleNamespace(user_name="me@example.com")),
        tables=SimpleNamespace(get=lambda name: obj),
        schemas=SimpleNamespace(get=lambda name: obj),
        catalogs=SimpleNamespace(get=lambda name: obj),
    )


PAGE_PATH = "/api/2.0/knowledge/tables/c.s.t/page"
PERM_PATH = "/api/2.1/unity-catalog/effective-permissions/table/c.s.t"


def test_rest_client_get_404_is_no_wiki_and_other_errors_are_feature_errors():
    api = FakeApi({("GET", PAGE_PATH): RuntimeError("NOT_FOUND: No page found for table 'c.s.t'.")})
    assert wikis.RestWikisClient(_ws(api)).get("c.s.t") is None
    api = FakeApi({("GET", PAGE_PATH): RuntimeError("FEATURE_DISABLED: wikis are off")})
    with pytest.raises(wikis.WikiFeatureError):
        wikis.RestWikisClient(_ws(api)).get("c.s.t")


def test_rest_client_patch_sends_update_mask():
    api = FakeApi({("PATCH", PAGE_PATH): {"state": "DRAFT"}})
    out = wikis.RestWikisClient(_ws(api)).update("c.s.t", {"body": "b"}, ["body"])
    assert out == {"state": "DRAFT"}
    assert api.calls == [("PATCH", PAGE_PATH, {"update_mask": "body"}, {"body": "b"})]


def test_rest_client_rejects_unsafe_names():
    with pytest.raises(ValueError):
        wikis.RestWikisClient(_ws(FakeApi({}))).get("c.s.t/../../x")


def test_rest_client_has_manage_from_ownership_or_effective_privilege():
    assert wikis.RestWikisClient(_ws(FakeApi({}), owner="me@example.com")).has_manage("c.s.t")
    granted = {"privilege_assignments": [{"principal": "me@example.com", "privileges": [{"privilege": "MANAGE"}]}]}
    assert wikis.RestWikisClient(_ws(FakeApi({("GET", PERM_PATH): granted}))).has_manage("c.s.t")
    select_only = {"privilege_assignments": [{"privileges": [{"privilege": "SELECT"}]}]}
    assert not wikis.RestWikisClient(_ws(FakeApi({("GET", PERM_PATH): select_only}))).has_manage("c.s.t")
    denied = FakeApi({("GET", PERM_PATH): RuntimeError("403 PERMISSION_DENIED")})
    assert not wikis.RestWikisClient(_ws(denied)).has_manage("c.s.t")
