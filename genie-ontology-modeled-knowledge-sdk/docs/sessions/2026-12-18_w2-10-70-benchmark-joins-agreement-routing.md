# Session 70 (wave 2-10): Query-time joins, KPI agreement and routing benchmarks (B24, B28, B32)

Run 605072441871957, branch `mg-genie-ontology-build-2-plan` (read-only Git), mode edit, no deploy. Plan: `docs/plans/build-2/70_benchmark_joins_agreement_routing.md`.

## Problems

* B24: cross-view questions were scored only inside the overall accuracy; metric view relationships produced no example SQL for query-time joins and no preview file.
* B28: nothing compared a dashboard KPI tile with the SDK agent's answer to the same question.
* B32 item 9: sub-agent routers had no benchmark, so routing failures could not be told apart from SQL failures.

## Root causes

* `benchmark.Summary` had no per-category block; `Question` had no routing expectation or tile link.
* The relationships module (session 66) had no consumer that turned relationships into agent example SQL.

## Changes

* `src/genie_ontology_modeled_knowledge_sdk/benchmark.py`:
  * Cross-view: `is_cross_view(tags)` (`type:cross_view` or two or more `view:` tags), `Summary.cross_view` (`all`/`tuning`/`holdout`), "Cross-view accuracy" row in `write_results_md`, `history_entry` `cross_view`, tuning/holdout rows in `write_iteration_md`.
  * Query-time joins: `JoinExample`, `query_time_join_examples(rs, metric_views)` (one example per relationship, per-view `MEASURE()` subqueries joined on the relationship's equality keys, tokenized FQNs; skips `query_time_join: false`, unknown views, `one_to_many` views, non-equality `on`, views without measures), `check_query_time_join_sql`, `to_space_example_sqls` (raises on any `one_to_many` read; feeds `build_space(example_sqls=...)`), `render_query_time_joins_md` / `write_query_time_joins_md` (`docs/previews/query_time_joins.md`, always written, Beta DBR 19+ / `MEASURE()` note).
  * KPI agreement: `KpiTile`, `Mismatch`, `kpi_tiles` (counter widgets, SQL from `dashboard.dataset_queries`, local `dash_` measures), `kpi_agreement(dashboard, agent, ws, ...)` (runs the tile SQL, asks the SDK agent the `tile:<widget>` question, refuses the dashboard's Genie space id, D6; links local-measure mismatches to their `local_mv_backlog.md` row), `kpi_agreement_rate`, `KPI_AGREEMENT_TARGET` 0.95.
  * Routing: `expected_subagents` question key (`routing_kind` single/multi/negative), `routing_coverage`, `routed_subagents`, `run_routing` (Agent mode only; Chat mode refused), `RoutingResult` with `routing_failure` (`ROUTING_FAILURES`) apart from `sql_failure` (`FAILURE_CLASSES`), `score_routing`, `history_entry(routing=)`, "Routing (Agent mode)" section in `write_iteration_md`, `ROUTING_TUNING_ORDER`. Routing questions are excluded from `coverage`, `to_space_benchmarks`, `run_benchmark` and `defect_review_due`.
* `tests/test_benchmark.py` (+18 tests, 105 in the file, mocked) and fixtures `tests/fixtures/benchmark/{routing.yml, kpi_dashboard.json, local_mv_backlog.md, relationships.yml}`.
* `skills/ontology-agent-curation/SKILL.md`: query-time join example step for `apply`, preview always written, Beta/`MEASURE()`/`one_to_many` rules, checklist line.
* `skills/ontology-tuning/SKILL.md`: section 4b (cross-view scored separately; KPI mismatches as MV-first tuning inputs; routing in Agent mode, failure split, tuning order).
* `templates/run/plans/08_agent_curation.md`, `10_benchmark_authoring.md`, `13_report_simulation.md`: matching tasks, acceptance criteria and owned paths.

## Decisions

* A KPI tile is a `counter` widget; its question is the one tagged `tile:<widget name>`. The tile value is the first cell of the widget's aggregate over its dataset query.
* Routing questions live in their own file outside the gate; `not_observed` (the response does not name a subagent) is counted but not a miss, because the Genie API does not document where a parent response names its subagents.
* Plan 13 runs `kpi_agreement` with its own tile questions so it stays independent of tuning files.
* `dashboard.py` and `relationships.py` were not edited; `_equality_pairs` (private) is reused.

## Checks

Fresh `/tmp/gos-gate-2-10` copy: pytest 934 passed, 5 skipped, 1 failed (pre-existing `test_installed_sdk_meets_floor`, cluster databricks-sdk 0.122.0). Category tests `-k "cross_view or routing or kpi_agreement"`: 11 passed. `ruff check .` and `ruff format --check .` clean; `mypy src` only the pre-existing `skills_publish.py:326`.

## Files modified

See the status file `.build-status/605072441871957/70.json`.
