# TPC-H wiki drafts (B25)

Draft Unity Catalog wikis for the 7 TPC-H metric views, written by `wikis.draft_wikis` (session 76, plan build-2/76).

## Mode

* Resolved `features.previews.wikis` mode: **suggest** (`wikis.wikis_mode(examples/tpch/sdk_config.json, docs/previews/capabilities.json)`; requested `suggest`).
* In `suggest`, drafts are written here and nothing is written to Unity Catalog. No `upsert_wikis` call was made.
* To apply: set `features.previews.wikis` to `apply` in `examples/tpch/sdk_config.json`, then run `upsert_wikis(RestWikisClient(ws), drafts, publish=False, catalog=<target catalog>, schema=<target schema>)` after each metric view registration (`CREATE OR REPLACE VIEW` drops a metric view's wiki, B17 C14). New wikis are `DRAFT`; a second run reports 0 changes.

## Objects

Metric views only (drafted by name; the catalog is the environment discriminator). Source tables in `samples.tpch` are read-only and get no wiki.

| Draft | Source table | Subdomain |
|---|---|---|
| `mv_tpch_supply_chain_fulfillment.md` | `lineitem` | fulfillment |
| `mv_tpch_supply_chain_market_share.md` | `lineitem` | sales |
| `mv_tpch_supply_chain_orders.md` | `orders` | sales |
| `mv_tpch_supply_chain_profit.md` | `lineitem` | procurement |
| `mv_tpch_supply_chain_returns.md` | `lineitem` | fulfillment |
| `mv_tpch_supply_chain_revenue.md` | `lineitem` | sales |
| `mv_tpch_supply_chain_supply_cost.md` | `partsupp` | procurement |

Inputs: `ontology-metric-views/metric_views/manifest.json` + YAMLs (`wikis.load_metric_views`), glossary terms from `docs/semantics/` (`pages.parse_glossary`, 23 terms) for the `## Sources` section.

## Result

* 7 drafts; each file equals the `draft_wikis` output byte for byte and parses with `parse_draft` (`kind: metric_view`).
* `wikis.lint_drafts`: 0 findings (no data values or personal identifiers).
* Drafting is deterministic (two runs give identical text).
* Unity Catalog: no writes (mode `suggest`).
