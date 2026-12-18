# TPC-H Metric View Registration Results

Bundle: `examples/tpch/ontology-metric-views`, target `dev`. Job: `register_metric_views` (generate_manifest -> register_each_mv forEach -> smoke_test + cardinality_test). Target schema: the one recorded in [resolved_target.json](resolved_target.json) (resolved from `bundle summary`). Run ids are in the session summaries under `docs/sessions/` (session 12 for build 0, session 30 for build 1).

## Build 2 (session 73): relationships task and display names

Deployed job adds the `check_mv_relationships` condition task and `register_relationships` (job parameter `enable_mv_relationships`, default `false`). Pinned wheel: `genie_ontology_modeled_knowledge_sdk-0.1.2`. Relationship mode: `suggest` (see [../previews/mv_relationships.md](../previews/mv_relationships.md) and [../previews/capabilities.json](../previews/capabilities.json)), so the job ran with `enable_mv_relationships` = `false`.

* Pre-registration checks: `mv_yaml` validate 7 files, 0 findings; `EXPLAIN` of each rendered `CREATE OR REPLACE VIEW` passed 7/7. The scratch-schema dry run (`gos-mv-dry-run`) was not run: it needs DDL in the SDK schema, which this session had no owner approval for. Registration itself is the platform check.
* `bundle plan` + `deploy_guard`: 0 problems (1 job update, schema and grants unchanged). Deploy: 1 changed, 0 created, 0 deleted.
* Registration run: SUCCESS on the first attempt.

| Task | Result | Output |
|---|---|---|
| generate_manifest | SUCCESS | 7 metric views, 0 warnings |
| register_each_mv | SUCCESS | 7 of 7 iterations succeeded, 0 failed |
| smoke_test | SUCCESS | 7 checked, 7 passed |
| cardinality_test | SUCCESS | 7 checked, 0 failed |
| check_mv_relationships | SUCCESS | condition false (suggest mode) |
| register_relationships | EXCLUDED | skipped by the condition; the run still ends SUCCESS |

Independent checks: `information_schema.tables` lists all 7 views as `METRIC_VIEW`, each `last_altered` during this run. The registered view text of `mv_tpch_supply_chain_returns` carries the session 66 display name `Return Rate (Quantity)` (display names with parentheses register), and `MEASURE(Return Rate)` returns 0.247. `information_schema.table_constraints` has 0 rows for the schema, as expected in suggest mode.

Re-run (session 73, second build run, after the session 57 test fix): `bundle validate --strict` OK; `bundle plan` showed every resource `skip` and `deploy_guard` found 0 problems; deploy: 0 created, 0 changed, 0 deleted, 3 unchanged. The registration run (`enable_mv_relationships` = `false`) ended SUCCESS. generate_manifest, register_each_mv, smoke_test, cardinality_test and check_mv_relationships all ended SUCCESS; register_relationships was EXCLUDED. Independent check: all 7 views are `METRIC_VIEW` with `last_altered` during the run, and `table_constraints` has 0 rows (suggest mode).

## Build 1 (session 30): SDK wheel and ratio units

SDK source: every job task installs the pinned wheel `genie_ontology_modeled_knowledge_sdk-0.1.0` from the SDK bundle's `sdk_wheels` volume through the job environment `sdk`. There is no vendored copy under `examples/tpch/`. Each `register_single_mv` iteration reported `sdk_source = wheel`, `sdk_version = 0.1.0`, with the module file under `site-packages`.

1. **Move to the wheel (YAML unchanged):** deploy, then a registration run. All 7 views were registered, and smoke and cardinality passed. The tokenized DDL of the YAML the job registered ([ddl_after_wheel.sql](ddl_after_wheel.sql)) is byte for byte equal to the DDL captured before the move ([ddl_before_wheel.sql](ddl_before_wheel.sql)).
2. **Observation 30 (ratio units):** the `Return Rate` and `Return Line Rate` comments in `mv_tpch_supply_chain_returns` now say the value is a fraction 0-1 (both already had `format: percentage`, which affects display only). `gos-validate-mv validate`: 7 files, 0 errors, 0 warnings. Deploy and re-registration passed on the first attempt. The registered view text carries both comments, and `MEASURE(Return Rate)` still returns a 0-1 value.

| MV name | Registered | Smoke pass | Cardinality pass | Attempts (build 1, after obs 30) |
|---|---|---|---|---|
| mv_tpch_supply_chain_fulfillment | yes | pass | pass | 1 |
| mv_tpch_supply_chain_market_share | yes | pass | pass | 1 |
| mv_tpch_supply_chain_orders | yes | pass | pass | 1 |
| mv_tpch_supply_chain_profit | yes | pass | pass | 1 |
| mv_tpch_supply_chain_returns | yes | pass | pass | 1 |
| mv_tpch_supply_chain_revenue | yes | pass | pass | 1 |
| mv_tpch_supply_chain_supply_cost | yes | pass | pass | 1 |

Independent checks: `information_schema.schemata` has the resolved schema, and `information_schema.tables` lists all 7 views with `table_type = METRIC_VIEW`. The `DESCRIBE TABLE EXTENDED ... AS JSON` view text of all 7 parses to the same `version`, `source`, `comment`, `dimensions`, `measures` and `joins` as the YAML. The platform only normalizes: comments are stripped and the `on` key is quoted.

## Build 0 (session 12)

Result: all 7 `manifest.json` entries registered, passed the smoke test (`MEASURE()` query) and passed the cardinality test, on the first deploy/run attempt (SDK from a vendored copy, since removed).

### Job task results (build 0; build 1 runs had the same counts)
| Task | Result | Output |
|---|---|---|
| generate_manifest | SUCCESS | 7 metric views, 0 warnings |
| register_each_mv | SUCCESS | 7 of 7 iterations succeeded, 0 failed |
| smoke_test | SUCCESS | 7 checked, 7 passed, 0 failed |
| cardinality_test | SUCCESS | 7 checked, 0 failed |

### Independent check (outside the job)
* `information_schema.tables` for the target schema lists all 7 views with `table_type = METRIC_VIEW`.
* A `SELECT <first dimension>, MEASURE(<first measure>) ... GROUP BY ALL LIMIT 3` against each view returned rows for all 7.
* Each view's `materialization:` block created its materialized views (and their pipeline event log tables) in the target schema.

### Platform features confirmed
The session 11 hand-over asked to confirm these at registration. All registered without changes:
* Nested (snowflake) joins up to 4 levels (`orders -> customer -> nation -> region`).
* `FILTER (WHERE ...)` measures.
* `materialization:` blocks with `type: aggregated`.

### Defects fixed
None in build 0. No change to the bundle, notebooks or YAMLs was needed.
