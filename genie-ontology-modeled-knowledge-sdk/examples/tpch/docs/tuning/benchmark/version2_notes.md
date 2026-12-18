# TPC-H benchmark version 2 notes (build-2 session 69, B39)

Checked 2026-12-18. Method: each tokenized `expected_sql` rendered with `examples/tpch/docs/registration/resolved_target.json` (`hls_fde_dev.dev_matthew_giglia_ontology`) and run read-only on warehouse `24087b85239cacac` through the Statement Execution API.

## What changed in version 2

* `benchmark.benchmark_version` of the set is 2 (was 1: no question carried a version).
* **Corrected (owner acceptance 2026-12-15): x032 and x062** in `cross_view.yml`, each with `benchmark_version: 2` and its `version_reason`. Their wording and `expected_sql` were already corrected in build 1; version 2 records the version and reason.
* **Added: v001-v018** in `version2_coverage.yml`, each `benchmark_version: 2` with a reason. Session 66 added time-label and slice dimensions (and the market share `Order Count` and revenue `Discount Share` measures were never asked), so version 1 failed `benchmark.coverage` on the current metric views with 7 problems. Version 2 passes.
* **Tagged, not corrected:** f029, f030, f031 (percent asked, fraction graded), x042, x045, x078, x101 (expected SQL adds columns not asked for), x070 (grading strictness, `ROUND`) carry `benchmark_defect: <reason>`. They are never tuned against and are reported apart by `write_iteration_md(..., questions=qs)`. 8 tagged defects do not make a version review due (`defect_review_due` false at `DEFECT_REVIEW_SHARE` 5% of the tuning split).
* **Follow-up chains:** `followups.yml` (4 chains, 12 turns, one per persona report theme); see `followups_notes.md`.
* Scores: build-1 iterations are version-1 entries in `accuracy_history.json`; `benchmark.asymptote` restarts its window on version 2. The new evaluation on version 2 (including x032 and x062) is the live run of session 77.

## Coverage

`python -m genie_ontology_modeled_knowledge_sdk.benchmark coverage examples/tpch/docs/tuning/benchmark examples/tpch/ontology-metric-views/metric_views`: exit 0, `coverage: ok`. 251 questions, 105 cross-view (41.8%), types breakdown 24, cross_view 105, edge 19, filter 20, ratio 20, simple 19, synonym 16, time 28; follow-up chains 4 (12 turns, outside the totals). Per view: fulfillment 44, market_share 48, orders 66, profit 50, returns 54, revenue 73, supply_cost 37. Before version 2: 233 questions, exit 1, 7 problems.

## Statement states

| Id | State | Rows |
|---|---|---|
| x032 | SUCCEEDED | 25 |
| x062 | SUCCEEDED | 14 |
| v001 | SUCCEEDED | 5 |
| v002 | SUCCEEDED | 1 |
| v003 | SUCCEEDED | 4 |
| v004 | SUCCEEDED | 6 |
| v005 | SUCCEEDED | 1 |
| v006 | SUCCEEDED | 4 |
| v007 | SUCCEEDED | 12 |
| v008 | SUCCEEDED | 12 |
| v009 | SUCCEEDED | 12 |
| v010 | SUCCEEDED | 4 |
| v011 | SUCCEEDED | 1 |
| v012 | SUCCEEDED | 4 |
| v013 | SUCCEEDED | 3 |
| v014 | SUCCEEDED | 5 |
| v015 | SUCCEEDED | 4 |
| v016 | SUCCEEDED | 12 |
| v017 | SUCCEEDED | 12 |
| v018 | SUCCEEDED | 5 |

Note: the returns view has no returned lines for orders after mid-1995, so return questions use 1993-1994 or all years.
