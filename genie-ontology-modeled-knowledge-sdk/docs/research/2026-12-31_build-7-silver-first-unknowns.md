# Build 7 Silver-first Modeling: Unknowns

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: research notes for build 7

## Rule being built

The SDK models on the silver layer by default. Gold tables and their lineage are **evidence**: a gold aggregate validates the joins and measures of a silver metric view, materialized at the gold grain where useful. Field evidence: a large pre-aggregated gold source lost dimensions users asked for; hidden row filters caused orphan joins that looked like data quality defects.

## Unknowns

| # | Unknown | Proposed probe |
|---|---|---|
| 7-U1 | How to classify a table as silver or gold without naming conventions | Lineage counts (`system.access.table_lineage` upstream/downstream), aggregation signals (GROUP BY in the view or job text where readable), grain test results, tags; owner override list in `sdk_config.json` |
| 7-U2 | Gold-as-evidence check: does `SUM(measure)` over the silver metric view at the gold grain equal the gold column? | Row-equality query per gold table with a tolerance; result goes into `data_model_summary.md` |
| 7-U3 | Row-filter artifact vs real DQ issue | Orphan rate plus `INFORMATION_SCHEMA.ROW_FILTERS`; label `row_filter_artifact` and keep out of the DQ list |
| 7-U4 | Local keys and hierarchies (C12, observation 24) | Uniqueness of child key within parent vs globally |
| 7-U5 | DDL probe in wave 0 (C3) needs a scratch DDL authorization | Framework scratch-schema authorization (observations 59, 89) |
| 7-U6 | Agent composition session placement: wave 3 holds the registration session with `allow_deploy`, and deploy waves must be single-session | Place it in wave 2 (beside synthesis) or a new wave after registration |

## Sources

* [Agent composition research](2026-12-31_agent-composition-tables-vs-metric-views.md)
* `docs/plans/build-3/REQUESTS.md` C3, C12, C13
* genie-build-waves design rule 7 (deploys are single-writer)
