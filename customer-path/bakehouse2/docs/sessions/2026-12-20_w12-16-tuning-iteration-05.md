# Session 16 — Tuning Iteration 05 (Wave 12)

**Date:** 2026-12-20T04:22:00+00:00
**Run ID:** 557758343291315
**Branch:** genie-build-bakehouse2
**Mode:** edit (allow_execute, allow_deploy)
**Skills:** workspace fallback for both genie-build-session-runner and ontology-tuning (UC skills did not load)

## Summary

Applied tuning plan 05 (1 action: reverted step-9 top-N agent instruction to iteration-3 wording to test holdout recovery). Holdout recovered from 78.8% to 84.8% (+6.1pp, +2 questions), confirming the overfitting hypothesis. Tuning held at 94.1% (95/101, 0.0pp delta). The revert fixed b-015 and b-013 but regressed b-014 and x-036 (net zero on tuning count). Asymptote not reached (deltas [5.94, 0.0] pp; 5.94 still in window).

## Accuracy curve

| Iteration | Tuning | Holdout | Eval run |
|---|---|---|---|
| 0 (baseline) | 69.3% (70/101) | 72.7% (24/33) | — |
| 1 | 77.2% (78/101) | 84.8% (28/33) | — |
| 2 | 80.2% (81/101) | 81.8% (27/33) | — |
| 3 | 88.1% (89/101) | 84.8% (28/33) | 01f1fbf32a9b17a6b2ed79e54ea83ac2 |
| 4 | 94.1% (95/101) | 78.8% (26/33) | 01f1fbfac0781551b375c7ae5c231f41 |
| 5 | 94.1% (95/101) | 84.8% (28/33) | 01f1fc28c2661ffaa2ed39033cfcb258 |

## Changes applied

### Agent instruction revert (step 9)

1. **bakehouse_retail_sales_agent** top-N instruction: reverted to iteration-3 wording (removed "When it names no number, return every group ordered by the measure with no LIMIT")

## Deployment

* ontology-genie-agents (dev): deployed (version 5, genie_spaces.bakehouse_retail_sales_agent updated)
* ontology-metric-views: no changes, not redeployed

## Remaining tuning failures (6)

| ID | Question | Category | Status |
|---|---|---|---|
| b-054 | What is franchises-per-supplier for franchises with no supplier record? | benchmark_defect candidate | carried from plan 05 |
| x-054 | What was the single largest sale at a store with no supplier on file? | benchmark_defect candidate | carried from plan 05 |
| a-008 | Which 5 customer states have the most active customers? | benchmark_defect candidate | carried from plan 05 |
| b-014 | What percentage of revenue comes from each product? | regression from revert | new |
| x-036 | Month by month, how did revenue compare with buying customers? | regression from revert | new |
| x-016 | For each store country, compare revenue with supplier share | cross-view | carried from plan 05 |

## Holdout recovery

Holdout recovered from 26/33 (78.8%) to 28/33 (84.8%), matching its best (iterations 1 and 3). Holdout gap 0.0pp. The overfitting hypothesis from plan 05 was confirmed: the iteration-4 step-9 instruction change caused the holdout regression.

## Checks

* `geniespace render --check`: exit 0 (target schema and 3 identifiers resolve)
* `bundle validate --strict`: exit 0 for ontology-genie-agents
* `deploy_guard`: [] for ontology-genie-agents (1 update to own resource, 1 skip)
* `frozen_changes`: [] (benchmark unchanged)
* `benchmark.asymptote`: not reached (fix_iterations=5, last_deltas=[5.94, 0.0] pp, holdout_gap=0.0 pp)
* `mv_yaml validate`: not run (no MV YAML changes)

## Owner requests (carried forward)

1. UC skills do not load by id (workspace fallback used)
2. Follow-up chain expected_sql tokens not rendered (chains always score 0)
3. Review b-054, x-054, a-008 expectations (benchmark_defect candidates)

## Files changed

* `ontology-genie-agents/agents/bakehouse_retail_sales_agent.geniespace.json`
* `docs/tuning/accuracy_history.json`
* `docs/tuning/iterations/05.md`
* `docs/tuning/tuning_plan_05.md` (marked applied with outcome)
* `docs/tuning/tuning_plan_06.md` (new)
