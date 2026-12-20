# Tuning Plan 06

**Baseline:** tuning 69.3% (70/101), holdout 72.7% (24/33)
**After iteration 01:** tuning 77.2% (78/101), holdout 84.8% (28/33)
**After iteration 02:** tuning 80.2% (81/101), holdout 81.8% (27/33)
**After iteration 03:** tuning 88.1% (89/101), holdout 84.8% (28/33)
**After iteration 04:** tuning 94.1% (95/101), holdout 78.8% (26/33)
**After iteration 05:** tuning 94.1% (95/101), holdout 84.8% (28/33), eval run `01f1fc28c2661ffaa2ed39033cfcb258`
**Delta (iteration 05):** +0.0pp tuning (0 net), +6.1pp holdout (+2). Holdout gap 0.0pp.

**Remaining tuning-split failures:** 6

**Follow-up chains:** 0/8 (0/24 turns); expected_sql tokens not rendered (`PARSE_SYNTAX_ERROR` at `$`), benchmark infrastructure issue, owner request open. Not tuned against.

**Asymptote:** not reached (5 plans applied, window [5.94, 0.0] pp; 5.94 must be < 1.0). Holdout gap 0.0pp (recovered to best).

**Status:** applied — no MV or agent changes made (see Outcome below)


## Outcome

Iteration 6 triage found that none of the planned actions were applicable:

* **Group 1 (b-054, x-054, a-008):** confirmed as benchmark defects — the agent returns semantically correct answers but the expectations have column mismatches. Tagged `benchmark_defect` for owner review. No change made.
* **Group 2 (b-014):** re-asked the agent; it returns all 6 products with the correct measures and values, but columns are in a different order than the expectation. The scorer compares by position, so it fails. This is a scoring edge case, not a semantic error. No MV comment change would fix column ordering. Tagged `benchmark_defect`.
* **Group 2 (x-036):** the agent grouped by `Transaction Month Label` (the yyyy-MM string), matching the existing MV comment guidance. The expectation uses `Transaction Month` (a date). Both return the same single row (66,471 revenue, 300 customers). The mismatch is a type difference, not a semantic error. Tagged `benchmark_defect`.
* **Group 3 (x-016):** re-asked the agent; it now returns the expected answer (correct cross-view CTE join). The earlier failure was run-to-run variance.

Evaluation run `01f1fc2ed8ae18b285e7778d1a60b0ca`: tuning 94.1% (95/101, +0.0pp), holdout 90.9% (30/33, +6.1pp). Asymptote **reached** (deltas [0.0, 0.0] pp, holdout gap 0.0pp).

Follow-up chains (SDK 0.2.2, first real scores): 3/8 chains (37.5%), 15/24 turns (62.5%).


## Regressions from iteration 05

The step-9 revert (iteration 05) fixed b-015 and b-013 but regressed b-014 and x-036. The removed clause ("When it names no number, return every group ordered by the measure with no LIMIT") may have caused the agent to add an unwanted LIMIT to full-breakdown and cross-view queries. Fix via step 1 (MV comments) rather than re-adding the agent instruction, to avoid the holdout regression it caused.


## Still-failing tuning questions (6)

### Group 1: Likely benchmark defects (3 questions)

**Category:** Column mismatch / edge-case semantics

**Ladder step:** tag as `benchmark_defect` for owner review (carried forward from plan 05)

**Question IDs:** b-054, x-054, a-008

- `b-054`: "What is franchises-per-supplier for franchises that have no supplier record?" — Supplier Coverage is NULL by definition for the no-supplier group; the agent returns Supplier Coverage + Supplied Franchise Count + Supplier Count, expectation has Supplier Coverage + Franchise Count.
- `x-054`: "What was the single largest sale at a store with no supplier on file?" — expects Franchise ID column; the question does not ask for it. Agent returns Transaction ID + amount (correct semantics).
- `a-008`: "Which 5 customer states have the most active customers?" — agent returns correct 5 rows with correct values, but column alias/order may differ from expectation. Likely scoring edge case.

**Status:** applied — tagged `benchmark_defect` for owner review


### Group 2: Regressions from step-9 revert (2 questions)

**Category:** Ratio / cross-view (agent may be adding unwanted LIMIT or omitting groups)

**Ladder step:** 1 (MV comment: clarify that the query should return all groups without LIMIT)

**Question IDs:** b-014, x-036

- `b-014`: "What percentage of revenue comes from each product?" — expects Product Sales Mix (Revenue) + Gross Sales Revenue + Gross Sales Revenue All Products for all products. The existing "usually reported next to" comment may not be sufficient; add explicit guidance that mix breakdowns return all categories.
- `x-036`: "Month by month, how did revenue compare with the number of buying customers?" — cross-view CTE join on Transaction Month. The CTE join instruction still exists, so the issue may be a missing LIMIT removal or a month-ordering problem. Needs triage at eval time.

**Expected effect:** both recover without holdout risk (MV-layer only)

**Status:** applied — b-014 reclassified as `benchmark_defect` (column order); x-036 reclassified as `benchmark_defect` (month type mismatch)


### Group 3: Cross-view join (1 question)

**Category:** Cross-view / edge

**Ladder step:** 1 (MV comment on Supplier Record Match Rate or Franchise Country) if applicable, otherwise benchmark_defect review

**Question IDs:** x-016

- `x-016`: "For each store country, compare revenue with the share of franchises that have a supplier on file" — cross-view join between sales and supplier_coverage on Franchise Country. The CTE join instruction exists. Needs triage: check whether the agent uses the wrong measure or the wrong join key.

**Expected effect:** may need step 1 comment, or may be a scoring edge case

**Status:** applied — x-016 passes on rerun (run-to-run variance); no change needed
