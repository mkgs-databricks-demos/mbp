# Session 17 — wave 13: Tuning Iterations 6 & 7 and Tuning Summary

| Field | Value |
|---|---|
| Session | 17 |
| Wave | 13 |
| Run | 780404945425020 (previous: 781914527918389) |
| Branch | genie-build-bakehouse3 |
| Mode | edit |
| Date | 2026-12-23 |
| Status | pass |

## Summary

**Run 781914527918389 (iteration 6):** Applied tuning_plan_06 (3 MV comment edits), re-registered metric views, ran benchmark evaluation and chains, wrote iterations/06.md and tuning_summary.md. The 3 targeted regressions (x-040, b-044, b-060) were all fixed. b-024 regressed (RANK on ambiguous "most"). Net: +1 tuning question (122/131 vs 121/131). Holdout unchanged at 85.4% (35/41). Cross-view tuning improved to 91.1% (41/45). Chains: 1/8 correct, 11/24 turns. Asymptote exhausted (6 plans, holdout gap 3.76 pp).

**Run 780404945425020 (iteration 7, owner-planned, decision 8):** Applied tuning_plan_07 (Customer Gender dimension, already in YAML as owner change). Corrected 4 errors in tuning_summary.md (action 0). Deployed ontology-metric-views bundle, re-registered metric views (run 1112704116265166 SUCCESS), ran eval (01f1fe9b685b120f8b22d9e9ca4f4726, 172q, 164 correct) and chains. All 5 gender-blocked tuning questions now pass, plus holdout x-023 and 2 collateral fixes (b-024, b-025). One regression: a-035. Net: +5 tuning (127/131 = 96.9%), +2 holdout (37/41 = 90.2%), new best on both splits. Cross-view: 95.6% / 87.5%. Chains: 1/8, 13/24 turns. v6 like-for-like: 95.7% (133/139).

Asymptote after iteration 7: exhausted, NOT reached (tuning delta +3.82 pp > 1.0, still improving; holdout gap 0.0 pp). Coverage gap opened: Customer Gender dimension added but benchmark questions don't tag it (frozen). Coverage_closed check fails for this reason. The session does not write owner_acceptance.md.

Note: Both UC skills (genie_build_session_runner, ontology_tuning) failed to load from UC; workspace fallback files were used. SDK 0.2.5 used from /mbp checkout.

## Problems

* Asymptote exhausted but not reached (tuning still improving +3.82 pp); no owner_acceptance.md.
* Coverage gap: Customer Gender dimension added by decision 8 but benchmark frozen; `benchmark.coverage` returns 1 problem.
* a-035 regressed (GOOD → BAD): "How many different shoppers bought at stores served by each supplier?" — may be a non-deterministic grading issue.

## Changes

### Files changed (this run)

* `docs/tuning/accuracy_history.json` — appended iteration 7 entry
* `docs/tuning/iterations/07.md` — iteration 7 results
* `docs/tuning/tuning_plan_07.md` — marked applied with outcomes for all 5 actions and 6 questions
* `docs/tuning/tuning_summary.md` — updated with iteration 7 row, corrected action 0 items, updated remaining failures, asymptote, and like-for-like
* `docs/tuning/coverage_gaps.md` — reopened with Customer Gender gap

### Files changed (inherited from run 781914527918389)

* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_sales.yml`
* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_supplier_coverage.yml`
* `docs/tuning/iterations/06.md`
* `docs/tuning/tuning_plan_06.md`

### Assets changed (this run)

* ontology-metric-views bundle deployed (dev), 1 resource changed (edit_mode); deploy_guard []
* register_metric_views run 1112704116265166 SUCCESS
* Eval run 01f1fe9b685b120f8b22d9e9ca4f4726 (172 questions, 164 correct)

## Decisions

* Kept all iteration 6 files as carried over (decision 8 amendment).
* Applied all 4 action-0 corrections to tuning_summary.md before iteration 7.
* Did NOT edit benchmark question tags for Customer Gender (benchmark frozen); recorded coverage gap.
* Did NOT write owner_acceptance.md (iteration 7 exceeds MAX_FIX_ITERATIONS; owner commits it).

## Requests

* **Owner:** Commit `docs/tuning/owner_acceptance.md` to accept the tuning curve after reading iteration 7 results.
* **Owner:** Close the Customer Gender coverage gap by adding `dimension:Customer Gender` tags to a-007, a-017, a-025, x-032, x-051 under a benchmark version 9.
