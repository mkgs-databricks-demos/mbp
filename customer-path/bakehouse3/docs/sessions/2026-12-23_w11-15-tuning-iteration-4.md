# Session 15 — Wave 11: Tuning Iteration 4 (Conditional, MV-First)

| Field | Value |
|---|---|
| Session | 15 |
| Wave | 11 |
| Run ID | 781914527918389 |
| Job ID | 570254609566374 |
| Mode | edit (allow_execute, allow_deploy) |
| Branch | genie-build-bakehouse3 |
| Status | pass |
| Skills | genie-build-session-runner (fallback workspace), ontology-tuning (fallback workspace) |

## Summary

Tuning iteration 4 applied four MV comment edits from tuning_plan_04.md to `mv_bakehouse_retail_sales_sales.yml`. All targeted regressions from iteration 3 (b-014, x-028, x-040) were fixed. The "what they sold" comment for x-042 and x-015 was added but those two questions still fail (the agent still adds a Product column). Asymptote is not reached: the version 8 window has 3 iterations with deltas [5.89, 2.29] pp, both above the 1.0 pp threshold.

## Accuracy

| Iteration | Tuning | Holdout | Cross-view (tuning) | Cross-view (holdout) | Chains (turns) |
|---|---|---|---|---|---|
| 3 (prior) | 91.6% (120/131) | 82.9% (34/41) | 86.7% (39/45) | 62.5% (5/8) | 1/8 (11/24) |
| 4 (this) | 93.9% (123/131) | 85.4% (35/41) | 88.9% (40/45) | 75.0% (6/8) | 1/8 (13/24) |
| Delta | +2.3 pp (+3) | +2.4 pp (+1) | +2.2 pp (+1) | +12.5 pp (+1) | +2 turns |

## Changes applied

1. **Product Mix Share (Revenue) comment** (b-014): Added explicit wording that the percentage format already displays 0.25 as 25%, so `100 * MEASURE(...)` double-scales it.
2. **Supplier Continent comment** (x-040): Added that "grouping by where the store's supplier is based" is not a limit to stores with a supplier on file; keep the null group.
3. **Has Supplier Record comment** (x-028): Added that filtering by Has Supplier Record = 'Yes' should not add Franchise ID or Franchise Name to the grouping.
4. **Revenue comment** (x-042, x-015): Added that "what did they sell" or "what they sold" means Revenue per group, not a Product breakdown.

## Deploy and registration

* `bundle deploy --target dev --var enable_mv_relationships=true`: 0 created, 0 changed, 0 deleted, 3 unchanged (source-linked).
* `bundle run register_metric_views --target dev`: run 24054154736406 (job 743583952930182), TERMINATED SUCCESS at 2026-12-22T23:29:38Z.
* 2 RELATIONSHIP constraints verified in information_schema.table_constraints.
* Eval run: 01f1fe5fa25c15d28cab03b3c332ad9e, started 2026-12-22T23:30:11Z, 172 questions, execution_mode=chat.

## Gate checks

| Check | Result |
|---|---|
| iteration_04 | pass: full iteration recorded in docs/tuning/iterations/04.md |
| mv_first | pass: no agent instruction or example SQL changes (all changes were MV YAML comments, ladder steps 1-2) |
| benchmark_frozen | pass: benchmark.frozen_changes returns [] |
| mv_yaml validate | pass: 3 files, 0 errors, 0 warnings |
| register_metric_views | pass: SUCCESS run started 2026-12-22T23:27:15Z, after YAML edits |
| validate_bundles (ontology-metric-views dev) | pass: Validation OK |
| validate_bundles (ontology-genie-agents dev) | pass: Validation OK |

## Remaining failures

* **Tuning (3 non-gender):** x-039 (RANK vs LIMIT), x-042 and x-015 (Product breakdown despite comment).
* **Gender-blocked (5 tuning + 1 holdout):** a-007, a-017, a-025, x-032, x-051 (tuning), x-023 (holdout). Waiting on owner decision from session 14.
* **Holdout (5 non-gender):** b-047, x-052, b-067, x-034, b-025. Not inspected (holdout is blind).

## Files changed

* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_sales.yml`
* `docs/tuning/accuracy_history.json`
* `docs/tuning/iterations/04.md`
* `docs/tuning/tuning_plan_05.md`

## Requests

| From | To | Path | Change | Why | Priority |
|---|---|---|---|---|---|
| session 15 | owner | - | Decision on Customer Gender dimension | 5 tuning + 1 holdout questions blocked; cannot improve further without it | high |
