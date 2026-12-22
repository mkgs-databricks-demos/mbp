# Session 12: Tuning Iteration 1 (MV-First)

**Wave:** 8 | **Mode:** edit | **Date:** 2026-12-22 | **Run:** 781914527918389 (continuation 1)

## Summary

Applied tuning_plan_01.md (MV-first: synonyms, comments, dimensions, measures, format changes across all 3 metric views). Deployed ontology-metric-views bundle, re-registered via register_metric_views job (run 1101797399295259 SUCCESS). Re-evaluated with eval run 01f1fdc59255138cbccfa9679243a123 and re-ran follow-up chains.

**Results:**
- Tuning accuracy: 58.8% → 80.7% (+21.9pp, 92/114)
- Holdout accuracy: 70.7% → 85.4% (+14.6pp, 35/41)
- Cross-view tuning: 46.7% → 75.6% (+28.9pp, 34/45)
- Follow-up chains: 0.0% → 12.5% (1/8 chains), 33.3% → 50.0% (12/24 turns)
- Benchmark version: 7 (unchanged)

## Changes (iteration 1)

- **sales**: added Supplier Size, Has Supplier Record, Customer State dimensions; added Active Customers, Revenue per Customer, Units per Customer, Purchase Frequency measures; synonyms on DoD growth, Payment Mix Share (Revenue), Product Mix Share (Units); comments for exact equality guidance on Franchise Country/Size, keep null group on Supplier Continent, fraction-not-percentage on mix shares; Transaction Week/Month/Quarter expr changed to TIMESTAMP
- **supplier_coverage**: added Approved Supplier Count, Approved Supplier Share, Franchises per Supplier measures; Supplier Size synonym+comment
- **customer_activity**: added franchise→supplier nested join, Transaction Week dim, Franchise Size/Has Supplier Record/Supplier Name dims; Purchase Frequency synonyms

## Remaining failures (20 actionable + 2 benchmark defects)

- 5 no_sql failures from unmodeled Customer Gender dimension (a-007, a-017, a-025, x-032, x-051)
- 9 cross-view join issues (x-047, x-005, x-048, x-008, x-039, x-040, x-030, x-015, x-051)
- 4 single-view wrong answers (a-028, b-014, b-063, b-023)
- 1 no_sql regression: b-046 (Supplier Count by continent), x-007 (spend per customer cross-view)
- 1 unit_mismatch: b-060 (DoD growth format)
- 2 benchmark defects: b-069, b-070

4 regressions from iteration 1: a-028, b-046, x-007, x-030.

## Coverage gaps (updated)

5 coverage problems from measures/dims added in iteration 1 that lack benchmark questions. All addressed in tuning_plan_02.md.

## Checks

| Check | Result |
|---|---|
| branch_check | pass: genie-build-bakehouse3, clean |
| mv_yaml_validate | pass: 3 files, 0 errors, 0 warnings |
| deploy_guard_ontology_metric_views | pass |
| register_metric_views | pass: run 1101797399295259 SUCCESS |
| bundle validate --strict (ontology-metric-views) | pass |
| bundle validate --strict (ontology-genie-agents) | pass |
| frozen_changes | pass: [] |
| iteration_01 eval | pass: eval 01f1fdc59255138cbccfa9679243a123, accuracy_history.json updated |
| next_plan | pass: tuning_plan_02.md written |

## Files modified

- `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_sales.yml`
- `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_supplier_coverage.yml`
- `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_customer_activity.yml`
- `docs/tuning/accuracy_history.json`
- `docs/tuning/iterations/01.md`
- `docs/tuning/tuning_plan_01.md` (marked applied)
- `docs/tuning/tuning_plan_02.md` (new)
- `docs/tuning/coverage_gaps.md` (updated)

## Assets changed

- job register_metric_views 743583952930182 (bundle deploy dev, run 1101797399295259 SUCCESS)
- metric views hls_fde_dev.dev_matthew_giglia_bakehouse3_ontology.mv_bakehouse_retail_sales_{sales,supplier_coverage,customer_activity} re-registered
