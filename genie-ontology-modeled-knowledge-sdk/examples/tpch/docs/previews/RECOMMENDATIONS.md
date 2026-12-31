# TPC-H preview recommendations (B27)

Build 2, wave 2-16, session 79 (run kit plan 19 on `tpch_supply_chain`). Files only: no deploy, no preview writes (no relationship DDL, page publish, wiki upsert, domain creation or sub-agent attach), and no local metric view was created.

Modes come from [capabilities.json](capabilities.json) (`features.<name>`, the stored `resolve_modes` result written by `previews.check_previews` in session 73) over `examples/tpch/sdk_config.json` (`features.previews`, all `suggest`). Nothing was re-probed. The file index is in [README.md](README.md).

## Feature modes

| Feature | Requested | Effective | Probe status | Probe detail | Preview file |
|---|---|---|---|---|---|
| `mv_relationships` | suggest | suggest | unknown | DDL probe not run (`allow_ddl=False`); the pinned wheel 0.1.2 has no `relationships.py` | [mv_relationships.md](mv_relationships.md) |
| `query_time_joins` | suggest | suggest | enabled | warehouse DBSQL 2026.48 (meets 2026.47) | none in `docs/previews/` (session 77 wrote `examples/tpch/docs/tuning/query_time_joins.md`: 5 relationships, 0 problems, `EXPLAIN` 5/5) |
| `wikis` | suggest | suggest | enabled | wikis API answers (no wiki on the probe table yet) | [wikis/README.md](wikis/README.md) and 7 drafts (below) |
| `pages_publish` | suggest | suggest | unknown in `capabilities.json`; `enabled` at session 75's `probe_manage_pages` | no `pages_domain_id` at probe time; MANAGE PAGES listable at session 75 | [pages_publish.md](pages_publish.md) |
| `domain_creation` | suggest | suggest | unknown | no probe: B17 did not check domain creation | none (no domain proposal was written) |
| `subagents_mode` | suggest | suggest | disabled | no API or bundle path attaches sub-agents yet (B17 C21) | [subagents.md](subagents.md) (0 router plans) |
| `local_mv_mode` | suggest | suggest | not_required | GA, opt-in; not probe-gated (D7) | none (no `local_metric_views.md`; backlog in [local_mv_backlog.md](../recommendations/local_mv_backlog.md)) |

Companion dashboard (from `capabilities.json` `companion_dashboard`): enabled, relationships on, deployed and published by sessions 74 and 77 with viewer credentials.

## Downgraded features

none. No feature was requested as `apply`, so no probe could drop one to `suggest`. Every feature is at its requested mode.

What each feature would need to move to `apply` later (not a downgrade, for the owner's planning):

* `mv_relationships`: owner approval for `check_previews(allow_ddl=True)` so the probe reports `enabled`, and an SDK wheel that ships `relationships.py` (0.2.0, session 80) pinned in the metric-views bundle; then deploy with `--var enable_mv_relationships=true` and re-run `register_metric_views` (relationships are re-applied after every registration, B17 C11). See [mv_relationships.md](mv_relationships.md).
* `query_time_joins`: probe already `enabled`; set the mode to `apply` so the 5 example SQLs are added to the agent's `example_question_sqls` (a tuning session, with a benchmark run).
* `wikis`: probe already `enabled`; set the mode to `apply` and run `upsert_wikis(publish=False)` after each metric view registration (`CREATE OR REPLACE VIEW` drops a view's wiki, B17 C14). See [wikis/README.md](wikis/README.md).
* `pages_publish`: `apply` is for promoted targets only (D5, D8); on dev the drafts stay DRAFT.
* `domain_creation`: needs a probe (none exists in B17) and a domain proposal.
* `subagents_mode`: needs the Genie sub-agents preview and an attach path; TPC-H has one agent, so no router is planned either way.

## Owner actions

1. **Publish the 23 DRAFT TPC-H pages** when ready, with MANAGE PAGES on the domain, or set `features.previews.pages_publish` to `apply` on a promoted target. Source: [pages_publish.md](pages_publish.md) and session 75. Owner request: R79-1.
2. **Approve the `check_previews` DDL probe** (`allow_ddl=True`, scratch DDL in the SDK schema) if `mv_relationships` should ever reach `apply`, and pin a wheel that ships `relationships.py`. Source: [mv_relationships.md](mv_relationships.md) and session 73. Owner request: R79-2.
3. **Approve the scratch DDL for `gos-mv-dry-run`** (CREATE/DROP VIEW in the SDK schema), still open from session 73 (low priority; real registration was the platform check). Source: session 73 summary. Owner request: R79-3.
4. **Decide on live wikis**: the probe is `enabled` and 7 drafts pass `lint_drafts` with 0 findings; set `features.previews.wikis` to `apply` and re-run the wikis session, or keep `suggest`. Source: [wikis/README.md](wikis/README.md) and session 76. Owner request: R79-4.
5. **Decide on query-time join examples in the agent**: the probe is `enabled` and the 5 examples planned cleanly; set `features.previews.query_time_joins` to `apply` in a build-3 tuning session, or keep `suggest`. Source: `examples/tpch/docs/tuning/query_time_joins.md` and session 77. Owner request: R79-5.
6. **Narrow Pages Data usage links** (SDK change): a per-term metric view hint or base-source-first ordering in `link_metric_views`, because a `lineitem` term now links all 5 lineitem views. Source: session 75 summary (pages refresh behind [pages_publish.md](pages_publish.md)). Owner request: R79-6.
7. **Update `examples/tpch/PROJECT_MEMORY.md` `## Preview features`** (plan 19 task 6): session 79 does not own that file (manifest scope wins over plan 19). Suggested body is in the session 79 summary. Owner request: R79-7.

No action for: sub-agents (0 router plans, [subagents.md](subagents.md) has no owner request), domain creation (no proposal), BI import (no `bi_import.md`), wiki lint (0 findings), local metric views (0 rows, 0 candidates).

## Local metric views

* Backlog rows (local metric views in the deployed dashboard file): **0**. `local_mv_mode` is `suggest`, and the dashboard `ontology-genie-agents/dashboards/tpch_supply_chain.lvdash.json` has 7 datasets, all `ds_tpch_supply_chain_*` ([dashboard_probe.md](../dashboards/dashboard_probe.md)); the deployed dashboard has no `local_` dataset or `dash_` measure.
* Suggest candidates: **0** (no `docs/previews/local_metric_views.md`).
* Backlog: [local_mv_backlog.md](../recommendations/local_mv_backlog.md).

## Files in `docs/previews/`

Every file in this folder, referenced from here:

* [README.md](README.md)
* [RECOMMENDATIONS.md](RECOMMENDATIONS.md) (this file)
* [capabilities.json](capabilities.json)
* [mv_relationships.md](mv_relationships.md)
* [pages_publish.md](pages_publish.md)
* [subagents.md](subagents.md)
* [wikis/README.md](wikis/README.md)
* [wikis/mv_tpch_supply_chain_fulfillment.md](wikis/mv_tpch_supply_chain_fulfillment.md)
* [wikis/mv_tpch_supply_chain_market_share.md](wikis/mv_tpch_supply_chain_market_share.md)
* [wikis/mv_tpch_supply_chain_orders.md](wikis/mv_tpch_supply_chain_orders.md)
* [wikis/mv_tpch_supply_chain_profit.md](wikis/mv_tpch_supply_chain_profit.md)
* [wikis/mv_tpch_supply_chain_returns.md](wikis/mv_tpch_supply_chain_returns.md)
* [wikis/mv_tpch_supply_chain_revenue.md](wikis/mv_tpch_supply_chain_revenue.md)
* [wikis/mv_tpch_supply_chain_supply_cost.md](wikis/mv_tpch_supply_chain_supply_cost.md)
