# Benchmark Coverage Gaps

Open `benchmark.coverage` problems over `docs/tuning/benchmark/*.yml` and `ontology-metric-views/metric_views/*.yml`, updated in iteration 2 (session 13, wave 9, run 781914527918389, SDK 0.2.3) after benchmark version 8 added `a-029` to `a-038` and `b-074` to `b-080`. Re-opened in iteration 7 (session 17, wave 13, run 780404945425020): the owner-planned Customer Gender dimension was added to `mv_bakehouse_retail_sales_customer_activity` (decision 8) but the benchmark is frozen and the existing gender questions (`a-007`, `a-017`, `a-025`, `x-032`, `x-051`) do not tag `dimension:Customer Gender`. Closed by the owner on 2026-12-23 (`benchmark_review.md` decision 8): tags are not edits (decision 1), so the six gender questions (`a-007`, `a-017`, `a-025`, `x-032`, `x-051`, and holdout `x-023`) were retagged from `unmodeled:customer_gender` to the `Customer Gender` dimension with no new benchmark version. `benchmark.frozen_changes` over the 180 questions before and after the retag is `[]`; `benchmark.coverage` returns no problems (Customer Gender asked 6 times).

## Open gaps

None.

Close these during tuning under the coverage rule in `docs/tuning/benchmark_review.md`. The final tuning iteration must leave this list empty.

## Problems

None. `benchmark.coverage` over the 180 version 8 questions returns `ok: True` with no problems; every measure and dimension of the three metric views is asked at least once.
