# Session 17 — wave 13: Tuning Iteration 6 & Tuning Summary

| Field | Value |
|---|---|
| Session | 17 |
| Wave | 13 |
| Run | 781914527918389 |
| Branch | genie-build-bakehouse3 |
| Mode | edit |
| Date | 2026-12-23 |
| Status | fail |

## Summary

Applied tuning_plan_06 (3 MV comment edits), re-registered metric views, ran benchmark evaluation and chains, wrote iterations/06.md and tuning_summary.md. The 3 targeted regressions (x-040, b-044, b-060) were all fixed. x-039 and x-015 agent instructions were NOT applied because their exhaustion records only cover step 1 (steps 2–8 not all tried). b-024 regressed (RANK on ambiguous "most"). Net: +1 tuning question (122/131 vs 121/131). Holdout unchanged at 85.4% (35/41). Cross-view tuning improved to 91.1% (41/45). Chains: 1/8 correct, 11/24 turns.

The asymptote is exhausted (6 plans, holdout gap 3.76 pp). No owner_acceptance.md exists and this session does not write it. The asymptote check therefore fails.

Note: Both UC skills (genie_build_session_runner, ontology_tuning) failed to load from UC; workspace fallback files were used.

## Problems

* Asymptote exhausted but not reached; holdout gap 3.76 pp > 2.0 tolerance.
* No owner_acceptance.md; the asymptote check fails.
* b-024 regressed (GOOD → BAD): agent uses RANK on ambiguous "most" without a count.
* x-039 and x-015 agent instructions not applied: exhaustion records incomplete (only step 1 tried across iterations 4–6; steps 2–8 not all attempted).

## Changes

### Files changed

* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_sales.yml` — Revenue comment narrowed (removed "keep only the grouping"), Supplier Continent IS NOT NULL ban, DoD growth raw-decimal note
* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_supplier_coverage.yml` — Supplier Name null-filter comment for vendor-count queries
* `docs/tuning/accuracy_history.json` — appended iteration 6 entry
* `docs/tuning/iterations/06.md` — iteration 6 results
* `docs/tuning/tuning_plan_06.md` — marked applied with outcomes
* `docs/tuning/tuning_summary.md` — created

### Assets changed

* ontology-metric-views bundle deployed (dev), 0 resource changes (source-linked)
* register_metric_views run 926782281394639 SUCCESS (3 views, 2 relationships, smoke+cardinality pass)
* Eval run 01f1fe714faf1fbc83c9f394cd3f28fa (172 questions, 157 correct)

## Decisions

* Reverted the broad Revenue comment "keep only the grouping the question names" → narrowed to "never add Product to the grouping". This fixed x-040, b-044, b-060 but regressed b-024.
* Did NOT apply agent instructions for x-039 / x-015: the mv_first check requires exhaustion records for all applicable steps 1–8 before step 9.

## Requests

* **Owner:** Commit `docs/tuning/owner_acceptance.md` to accept the tuning curve (asymptote exhausted, holdout gap 3.76 pp), or authorize additional iterations.
* **Owner:** Decide on Customer Gender dimension (5 tuning + 1 holdout questions blocked).
