# Session 75 (wave 2-14): TPC-H Pages Refresh: Data Usage, Publish Suggestions (B26, B40, B41)

Run `766096338990328`, branch `mg-genie-ontology-build-2-plan` (checked read-only through the Repos API), mode `edit` (allow_execute). Plan: `docs/plans/build-2/75_tpch_pages.md`. Status: **pass**. Approval used: `workspace.write` on the project's DRAFT TPC-H pages in the development domain. Nothing was published, created or deleted.

## Problem and root cause

The build-0 TPC-H term files had no `Source tables:` line (session 53 flagged this), so `link_metric_views` mapped no term to a metric view and "Data usage" never named the registered views.

## Changes

1. **Term files (`examples/tpch/docs/semantics/*.md`, 23 files):** one `Source tables:` line appended to the Data usage section of each, taken from the tables the existing Data usage text already names. 22 terms are mapped to `samples.tpch` tables. Perfect Order Rate is `Source tables: not yet mapped.`, because its Data usage says TPC-H has no columns for it. No other text changed.
2. **Table -> view map:** built from the **registered** view text of the 7 metric views (`DESCRIBE TABLE EXTENDED <view> AS JSON`, `source` plus every `joins[].source`), so it reflects what UC has, not the YAML tokens. All 7 are `METRIC_VIEW` in `information_schema.tables` (registered by session 73 in this run).
3. **Pages (live, 23 DRAFT pages from `pages_registration.md`):** preflight `title_collisions` returned `[]`. The dry run gave 23 `updated`, `body` only, each on a recorded id. The live upsert gave 23 `updated` (`body`). The second upsert gave 23 `unchanged` (0 changes). Every call passed `only_ids=<the 23 ids>` and the domain from `.local/build-2.json`.
4. **`examples/tpch/docs/previews/pages_publish.md` (new):** `pages.render_publish_preview(publish_plan(results, "suggest", probe=previews.probe_manage_pages(...)))`. The probe was `enabled` (domain listable). The mode was forced to `suggest` because the scope says never publish. It lists 23 drafts to publish, the grants needed and a certification suggestion. No domain id is in it. The text was written with the workspace file tools, not `write_publish_preview`.
5. **`examples/tpch/docs/pages/pages_registration.md`:** new "Build 2 refresh" section (passes, results, no domain id).

## Checks

| Check | Result |
|---|---|
| `parse_glossary` on the edited files | 23 terms, 0 errors. Payloads are identical to a `/tmp` simulation done before the edit |
| `title_collisions` (owned ids) | pass: `[]` |
| `pages_data_usage` | pass. Independent `GET /api/2.0/knowledge/pages/<id>` per page: 23 `DRAFT`, 23 in the development domain, titles unchanged. All 22 mapped terms have every expected metric view full name in the body (0 misses). The second upsert reported 0 changes |
| `pytest tests/test_pages.py` (in a `/tmp/gos-75` copy) | pass: 64 passed |
| Domain id leak scan (`examples/tpch/docs/**/*.md`) | pass: 0 files |

`tests/test_pages.py` was not changed. No Python source changed, so ruff and mypy were not rerun.

## Decisions and observations

* **Map breadth:** the SDK maps by table, and the map uses `source` + `joins` as the `link_metric_views` contract says. So a `lineitem` term lists all 5 views built on `lineitem` (fulfillment, market_share, profit, returns, revenue), and `orders` terms also get `mv_tpch_supply_chain_orders`. This is correct but broad. A per-term view hint, or ranking the base `source` before joins, would be an SDK change for a later session. This is recorded as a normal-priority owner request.
* `Source tables:` lists only the tables a term's values come from, not every join in its prose. For example, National Market Share lists `lineitem` and `orders`, not the 5 dimension tables. This keeps the linked view list from growing to all 7.
* 8 terms carry `collision_other_domain` notes on the dry run (Average Order Value, Customer, Line Item, Market Segment, Part, Return Rate, Revenue, Supplier; build 1 saw 7). They are pages in other domains, and they were never fetched for update or written.

## Files modified

* `examples/tpch/docs/semantics/*.md` (23 term files)
* `examples/tpch/docs/pages/pages_registration.md`
* `examples/tpch/docs/previews/pages_publish.md` (new)

## Assets changed

* 23 DRAFT UC Pages in the development domain (`body` field only; ids in `pages_registration.md`)

## Requests

* **Owner:** publish the 23 drafts when ready (see `pages_publish.md`). The SDK never publishes on a dev build.
* **Owner (normal):** consider a per-term metric view hint or base-source-first ordering in `link_metric_views` to narrow linked views.
