# TPC-H follow-up chain notes (build-2 session 69, B38)

Checked 2026-12-18. Method: each turn's tokenized `expected_sql` rendered with `examples/tpch/docs/registration/resolved_target.json` (`hls_fde_dev.dev_matthew_giglia_ontology`) and run read-only on warehouse `24087b85239cacac` through the Statement Execution API. Chains were written from the metric views and `docs/evaluation/personas.md`, not from the report ground-truth SQL.

## Chains per persona report theme

| Chain | Theme (personas.md) | Turns | What it reproduces |
|---|---|---|---|
| c001 | exec_quarterly_review | 3 | a year total, then "break that down by quarter" (quarter label), then a cross-view turn on orders |
| c002 | regional_sales_europe | 3 | report failure theme 4, filter carry-over: a France turn, then "all European customers" must replace the nation filter with the region filter (regional_sales_europe turn 8) |
| c003 | procurement_supplier_profit | 3 | top supplier nation, then margin by supplier region (session 66 dimension), then a region filter with a brand slice |
| c004 | fulfillment_quality | 3 | on-time shipping, then the return rate and a ship mode slice that must stay on the returned-quantity basis (report failure theme 5) |

Chains are `type:followup`, scored per turn and per chain by `benchmark.run_chains` / `score_chains`, outside the gate and outside the coverage totals. The live run is session 77.

## Statement states

| Turn | State | Rows |
|---|---|---|
| c001.t1 | SUCCEEDED | 1 |
| c001.t2 | SUCCEEDED | 4 |
| c001.t3 | SUCCEEDED | 1 |
| c002.t1 | SUCCEEDED | 1 |
| c002.t2 | SUCCEEDED | 1 |
| c002.t3 | SUCCEEDED | 5 |
| c003.t1 | SUCCEEDED | 1 |
| c003.t2 | SUCCEEDED | 5 |
| c003.t3 | SUCCEEDED | 5 |
| c004.t1 | SUCCEEDED | 1 |
| c004.t2 | SUCCEEDED | 1 |
| c004.t3 | SUCCEEDED | 7 |

c002 check: the France turn returns 6,697,505,824.88 and the Europe turn 33,303,516,564.73 (five nations, France one of them), so an answer that keeps the France filter on turn 2 is graded wrong.
