# Session 16 — Wave 12: Tuning Iteration 5 (Conditional, MV-First)

| Field | Value |
|---|---|
| Session | 16 |
| Wave | 12 |
| Run ID | 781914527918389 |
| Job ID | 570254609566374 |
| Mode | edit (allow_execute, allow_deploy) |
| Branch | genie-build-bakehouse3 |
| Status | pass |
| Skills | genie-build-session-runner (fallback workspace), ontology-tuning (fallback workspace) |

## Summary

Tuning iteration 5 applied two MV comment edits from tuning_plan_05.md to `mv_bakehouse_retail_sales_sales.yml`. The Revenue comment was strengthened: "ten"/"five"/"top N" always means LIMIT N (never RANK/DENSE_RANK), and "what they sold" keeps only the named grouping and never adds Product unless the question names a product. The synonym "what stores sold" was added.

**Result:** x-042 was fixed (the Product breakdown is gone). However, the broader wording ("keep only the grouping the question names") caused 3 regressions: x-040 (null Supplier Continent filtered out), b-044 (vendor/supplier synonym issue), and b-060 (DoD * 100 unit mismatch resurfaced). Net: -2 tuning questions. The comment was too aggressive.

Asymptote is not reached: the v8 window has deltas [2.29, -1.53] pp; the first is still above the 1.0 pp threshold.

## Accuracy

| Iteration | Tuning | Holdout | Cross-view (tuning) | Cross-view (holdout) | Chains (turns) |
|---|---|---|---|---|---|
| 4 (prior) | 93.9% (123/131) | 85.4% (35/41) | 88.9% (40/45) | 75.0% (6/8) | 1/8 (13/24) |
| 5 (this) | 92.4% (121/131) | 85.4% (35/41) | 88.9% (40/45) | 75.0% (6/8) | 1/8 (10/24) |
| Delta | -1.5 pp (-2) | 0.0 pp (0) | 0.0 pp (0) | 0.0 pp (0) | -3 turns |

## Changes applied

1. **Revenue comment** (x-039, x-042, x-015): Added explicit wording that "ten"/"five"/"top N" always means LIMIT N, never RANK() or DENSE_RANK(). Added wording that "what they sold" keeps only the named grouping and never adds Product unless the question names a product or says "by product".
2. **Revenue synonym** (x-042, x-015): Added "what stores sold".

## Deploy and registration

* `bundle deploy --target dev --var enable_mv_relationships=true`: 0 created, 0 changed, 0 deleted, 3 unchanged (source-linked).
* `bundle run register_metric_views --target dev`: run 548758402272246 (job 743583952930182), TERMINATED SUCCESS at 2026-12-23T00:38:33Z.
* 2 RELATIONSHIP constraints verified in information_schema.table_constraints.
* Eval run: 01f1fe694edf16898a0a12c34d73248d, started 2026-12-23T00:32:47Z, 172 questions, execution_mode=chat.

## Regressions (3)

* **b-044** (vendor = supplier synonym): agent picked Supplied Franchise Count (1 per supplier) instead of grouping franchises by supplier. Possibly related to broadened Revenue comment.
* **b-060** (DoD unit mismatch): agent multiplied Revenue Growth (Day over Day) by 100 again despite existing comment.
* **x-040** (null Supplier Continent): agent added IS NOT NULL filter on Supplier Continent, contradicting the keep-null-group comment. The new Revenue wording "keep only the grouping the question names" may have overridden the Supplier Continent null rule.

## Fixed (1)

* **x-042**: "By store country, how many approved suppliers are there and what did those stores sell?" — now returns Revenue per country without Product breakdown.

## Still failing (non-gender, 2)

* **x-039**: RANK vs LIMIT — comment not effective after 2 iterations. Exhaustion record written; plan 06 proposes step 9 (agent instruction).
* **x-015**: Product breakdown in multi-measure context — comment that fixed x-042 did not fix x-015. Exhaustion record written; plan 06 proposes step 9 (agent instruction).

## Gender-blocked (5 tuning + 1 holdout)

a-007, a-017, a-025, x-032, x-051 (tuning), x-023 (holdout). Waiting on owner decision from session 14.

## Gate checks

| Check | Result |
|---|---|
| iteration_05 | pass: full iteration recorded in docs/tuning/iterations/05.md |
| mv_first | pass: no agent instruction or example SQL changes (all edits are MV YAML comments + synonym, ladder steps 1-2) |
| benchmark_frozen | pass: benchmark.frozen_changes returns [] |
| mv_yaml_validate | pass: 3 files, 0 errors, 0 warnings |
| register_metric_views | pass: SUCCESS run started 2026-12-23T00:36:10Z, after YAML edits; 2 RELATIONSHIP constraints verified |
| validate_bundles (ontology-metric-views dev) | pass: Validation OK |
| validate_bundles (ontology-genie-agents dev) | pass: Validation OK |
| deploy_guard | pass: MV bundle plan all skip, deploy_guard returns [] |

## Files changed

* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_sales.yml`
* `docs/tuning/accuracy_history.json`
* `docs/tuning/iterations/05.md`
* `docs/tuning/tuning_plan_05.md`
* `docs/tuning/tuning_plan_06.md`

## Requests

| From | To | Path | Change | Why | Priority |
|---|---|---|---|---|---|
| session 16 | owner | - | Decision on Customer Gender dimension | 5 tuning + 1 holdout questions blocked; cannot improve further without it | high |
