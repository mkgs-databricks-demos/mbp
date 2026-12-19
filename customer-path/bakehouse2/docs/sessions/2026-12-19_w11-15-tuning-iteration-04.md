# Session 15 — Tuning Iteration 04 (Wave 11)

**Date:** 2026-12-19T22:57:27+00:00
**Run ID:** 557758343291315
**Branch:** genie-build-bakehouse2
**Mode:** edit (allow_execute, allow_deploy)
**Skills:** workspace fallback for both genie-build-session-runner and ontology-tuning (UC skills did not load)

## Summary

Applied tuning plan 04 (all 4 action groups, 9 step-1 MV comment refinements + 1 step-9 agent instruction repair). Tuning accuracy rose from 88.1% to 94.1% (+5.9pp, +6 net questions). Holdout dropped from 84.8% to 78.8% (-6.1pp, -2 questions); holdout_gap_pp=6.06, overfitting signal noted. Asymptote not reached (deltas [7.92, 5.94] pp).

## Accuracy curve

| Iteration | Tuning | Holdout | Eval run |
|---|---|---|---|
| 0 (baseline) | 69.3% (70/101) | 72.7% (24/33) | — |
| 1 | 77.2% (78/101) | 84.8% (28/33) | — |
| 2 | 80.2% (81/101) | 81.8% (27/33) | — |
| 3 | 88.1% (89/101) | 84.8% (28/33) | 01f1fbf32a9b17a6b2ed79e54ea83ac2 |
| 4 | 94.1% (95/101) | 78.8% (26/33) | 01f1fbfac0781551b375c7ae5c231f41 |

## Changes applied

### Metric view comment refinements (step 1)

1. **mv_bakehouse_retail_sales_sales** view comment: top-N LIMIT only when N named; do not add IS NOT NULL to breakdowns
2. **mv_bakehouse_retail_sales_sales** Supplier Size comment: keep NULL group
3. **mv_bakehouse_retail_sales_sales** Supplier Continent comment: keep NULL group
4. **mv_bakehouse_retail_sales_sales** Transaction Month Label comment: shared time dimension with customer_activity
5. **mv_bakehouse_retail_sales_sales** Franchise Country comment: store country vs customer country
6. **mv_bakehouse_retail_sales_sales** Unique Customers comment: per-store summing guidance
7. **mv_bakehouse_retail_sales_customer_activity** Transaction Month Label comment: shared time dimension with sales view
8. **mv_bakehouse_retail_sales_customer_activity** Customer Country comment: customer spend by supplier continent join guidance
9. **mv_bakehouse_retail_sales_supplier_coverage** Approved Supplier Share comment: how to find the top-selling country first

### Agent instruction repair (step 9)

10. **bakehouse_retail_sales_agent** top-N instruction: LIMIT only when question names N; no LIMIT when it does not

## Deployment

* ontology-metric-views (dev): deployed, register_metric_views SUCCESS (3 views, smoke+cardinality pass)
* ontology-genie-agents (dev): deployed (genie_spaces.bakehouse_retail_sales_agent updated)

## Remaining tuning failures (6)

| ID | Question | Category |
|---|---|---|
| b-015 | What share of units sold is each product? | benchmark_defect candidate |
| b-054 | What is franchises-per-supplier for franchises with no supplier record? | benchmark_defect candidate |
| x-054 | What was the single largest sale at a store with no supplier on file? | benchmark_defect candidate |
| a-008 | Which 5 customer states have the most active customers? | benchmark_defect candidate |
| x-016 | For each store country, compare revenue with supplier share | cross-view, new failure |
| b-013 | What share of sales dollars was paid by each payment method? | ratio regression |

## Holdout regression

Holdout dropped from 28/33 to 26/33. The step-9 agent instruction change is the only agent-layer change. Plan 05 recommends reverting it and re-evaluating to test the overfitting hypothesis.

## Checks

* `mv_yaml validate`: exit 0 (3 files, 0 errors)
* `geniespace render --check`: exit 0 (target schema and 3 identifiers resolve)
* `bundle validate --strict`: exit 0 for both bundles
* `deploy_guard`: [] for both bundles
* `frozen_changes`: [] (benchmark unchanged)
* `benchmark.asymptote`: not reached (fix_iterations=4, last_deltas=[7.92, 5.94] pp, holdout_gap=6.06 pp)

## Owner requests (carried forward)

1. UC skills do not load by id (workspace fallback used)
2. Follow-up chain expected_sql tokens not rendered (chains always score 0)
3. Review b-015, b-054, x-054, a-008 expectations (benchmark_defect candidates)

## Files changed

* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_sales.yml`
* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_customer_activity.yml`
* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_supplier_coverage.yml`
* `ontology-genie-agents/agents/bakehouse_retail_sales_agent.geniespace.json`
* `docs/tuning/accuracy_history.json`
* `docs/tuning/iterations/04.md`
* `docs/tuning/tuning_plan_04.md` (marked applied with outcomes)
* `docs/tuning/tuning_plan_05.md` (new)
