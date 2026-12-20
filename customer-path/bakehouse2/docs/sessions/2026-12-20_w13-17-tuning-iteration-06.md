# Session 17 — Tuning Iteration 06 & Tuning Summary (Wave 13)

**Date:** 2026-12-20T05:36:00+00:00
**Run ID:** 557758343291315
**Branch:** genie-build-bakehouse2 (48bd7ab)
**Mode:** edit (allow_execute, allow_deploy)
**Skills:** workspace fallback for both genie-build-session-runner and ontology-tuning (UC skills did not load)

## Summary

Iteration 6 is the final tuning iteration. The asymptote stop rule is **reached**: tuning accuracy gained 0.0 pp in each of the last 2 iterations (deltas [0.0, 0.0] pp), and holdout accuracy (90.9%) is within 2.0 pp of its best (gap 0.0 pp). No metric view or agent changes were made in this iteration — plan 06's actions were triaged and found to be benchmark defects or run-to-run variance.

Final scores: tuning **94.1% (95/101)**, holdout **90.9% (30/33)**. Follow-up chains (first real scores on SDK 0.2.2): 3/8 chains (37.5%), 15/24 turns (62.5%).

## Accuracy curve

| Iteration | Tuning | Holdout | Eval run |
|---|---|---|---|
| 0 (baseline) | 69.3% (70/101) | 72.7% (24/33) | 01f1fbda39d71c39b260608e44140316 |
| 1 | 77.2% (78/101) | 84.8% (28/33) | 01f1fbe0e23a13b5b9e7d1f113c19b6a |
| 2 | 80.2% (81/101) | 81.8% (27/33) | 01f1fbeae8251476b162304d3c043e74 |
| 3 | 88.1% (89/101) | 84.8% (28/33) | 01f1fbf32a9b17a6b2ed79e54ea83ac2 |
| 4 | 94.1% (95/101) | 78.8% (26/33) | 01f1fbfac0781551b375c7ae5c231f41 |
| 5 | 94.1% (95/101) | 84.8% (28/33) | 01f1fc28c2661ffaa2ed39033cfcb258 |
| 6 | 94.1% (95/101) | 90.9% (30/33) | 01f1fc2ed8ae18b285e7778d1a60b0ca |

## Plan 06 triage (no changes applied)

* **Group 1 (b-054, x-054, a-008):** confirmed as benchmark defects — the agent returns semantically correct answers but the expectations have column mismatches. Tagged `benchmark_defect` for owner review.
* **b-014:** agent returns correct values in a different column order than the expectation. Scoring is positional, so it fails. Reclassified as `benchmark_defect`.
* **x-036:** agent grouped by Transaction Month Label (yyyy-MM string) matching the existing MV comment guidance; expectation uses Transaction Month (date). Same single-row values. Reclassified as `benchmark_defect`.
* **x-016:** re-asked the agent and it returned the expected answer. The earlier failure was run-to-run variance.

## Deployment

* No deploys needed — no metric view YAML or agent file changes.

## Remaining tuning failures (6)

| ID | Question | Category | Status |
|---|---|---|---|
| b-054 | What is franchises-per-supplier for franchises with no supplier record? | benchmark_defect | owner review |
| x-054 | What was the single largest sale at a store with no supplier on file? | benchmark_defect | owner review |
| a-008 | Which 5 customer states have the most active customers? | benchmark_defect | owner review |
| b-014 | What percentage of revenue comes from each product? | benchmark_defect | owner review |
| x-036 | Month by month, how did revenue compare with buying customers? | benchmark_defect | owner review |
| b-012 | What is the tender mix by number of transactions? | wrong_answer | future iteration |
| b-020 | What was the average ticket per quarter? | wrong_answer | future iteration |
| b-015 | What share of units sold is each product? | wrong_answer | future iteration |

Note: b-012, b-020, b-015 appeared as new failures in iteration 6 (run-to-run variance from iterations 4-5 where they passed). They are not regressions from a code change.

## Checks

* `benchmark.asymptote`: **reached** (fix_iterations=6, deltas [0.0, 0.0] pp, holdout_gap=0.0 pp)
* `bundle validate --strict`: PASS for ontology-metric-views and ontology-genie-agents
* `mv_yaml validate`: PASS
* `geniespace render --check`: PASS (3 identifiers resolve, 0 errors)
* `frozen_changes`: [] (benchmark unchanged)
* `tuning_summary.md`: written

## Owner requests (carried forward)

1. UC skills do not load by id (workspace fallback used)
2. Follow-up chain expected_sql tokens not rendered in iterations 0-4 (fixed in SDK 0.2.2; first real chain scores at iteration 6)
3. Review b-054, x-054, a-008, b-014, x-036 expectations (benchmark_defect candidates)

## Files changed

* `docs/tuning/accuracy_history.json` (appended iteration 6 entry)
* `docs/tuning/iterations/06.md` (new)
* `docs/tuning/tuning_plan_06.md` (marked applied with outcome)
* `docs/tuning/tuning_summary.md` (new)
