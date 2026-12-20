# Tuning Plan 05

**Baseline:** tuning 69.3% (70/101), holdout 72.7% (24/33)
**After iteration 01:** tuning 77.2% (78/101), holdout 84.8% (28/33)
**After iteration 02:** tuning 80.2% (81/101), holdout 81.8% (27/33)
**After iteration 03:** tuning 88.1% (89/101), holdout 84.8% (28/33)
**After iteration 04:** tuning 94.1% (95/101), holdout 78.8% (26/33), eval run `01f1fbfac0781551b375c7ae5c231f41`
**Delta (iteration 04):** +5.9pp tuning (+6 net), -6.1pp holdout (-2). Holdout gap 6.06pp.

**Remaining tuning-split failures:** 6

**Follow-up chains:** 0/8 (0/24 turns); expected_sql tokens are not rendered (`PARSE_SYNTAX_ERROR` at `$`), benchmark infrastructure issue, owner request open. Not tuned against.

**Asymptote:** not reached (4 plans applied, window [7.92, 5.94] pp; each must be < 1.0). Holdout gap 6.06pp (warning: exceeds 0.0pp from iteration 3; possible overfitting signal).

**Status:** applied (iteration 5, session 16, eval run 01f1fc28c2661ffaa2ed39033cfcb258)

**Outcome:** Holdout recovered to 84.8% (28/33, +6.1pp from 78.8%), confirming overfitting hypothesis. Tuning held at 94.1% (95/101, 0.0pp delta). Revert fixed b-015 and b-013 but regressed b-014 and x-036 (net zero). Asymptote not reached (deltas [5.94, 0.0] pp; 5.94 still in window).


## Holdout regression analysis

The holdout dropped from 28/33 (84.8%, iterations 1 and 3) to 26/33 (78.8%). Per the ontology-tuning skill: "A falling holdout while the tuning split rises is overfitting: revert the latest agent-layer changes first."

The only agent-layer change in iteration 4 was step 9 (top-N instruction wording: "LIMIT only when the question names N"). This fixed b-024 (tuning) but may have changed holdout questions that previously benefited from the LIMIT. **Action:** revert the step-9 instruction to the iteration-3 wording ("For 'top N', 'which N' or 'the most' questions, ORDER BY the measure DESC and LIMIT N; do not use RANK, DENSE_RANK or other window functions.") and re-evaluate. Keep all step-1 MV comment changes.

**Ladder step:** revert step 9 (agent instruction)

**Question IDs:** holdout questions (blind; not listed)

**Expected effect:** holdout recovers toward 84.8%; b-024 may regress (acceptable if holdout improves)


## Still-failing tuning questions (6)

### Group 1: Likely benchmark defects (3 questions)

**Category:** Column mismatch (the agent returns correct data but the expected SQL has extra columns the question does not ask for, or the expectation uses a subquery pattern the agent cannot replicate)

**Ladder step:** tag as `benchmark_defect` for owner review

**Question IDs:** b-015, b-054, x-054

- `b-015`: "What share of units sold is each product?" — expects Units Sold All Products column; the question does not ask for the denominator. Agent returns Product Sales Mix (Units) + Units Sold (correct semantics).
- `b-054`: "What is franchises-per-supplier for franchises that have no supplier record?" — Supplier Coverage is NULL by definition for no-supplier groups; the agent returns Supplier Coverage + Supplied Franchise Count + Supplier Count, expectation has Supplier Coverage + Franchise Count.
- `x-054`: "What was the single largest sale at a store with no supplier on file?" — expects Franchise ID column; the question does not ask for it. Agent returns Transaction ID + amount (correct semantics).

**Status:** planned


### Group 2: Still-failing after step 1 (2 questions)

**Category:** Cross-view / edge

**Ladder step:** 5 (expression or filter) if applicable, otherwise benchmark_defect review

**Question IDs:** a-008, x-016

- `a-008`: "Which 5 customer states have the most active customers?" — agent returns correct 5 rows with correct values, but column alias/order differs from expectation. Likely a scoring edge case; candidate for benchmark_defect.
- `x-016`: "For each store country, compare revenue with the share of franchises that have a supplier" — new failure (not in plan 04); cross-view join between sales and supplier_coverage. Needs triage.

**Status:** planned


### Group 3: Ratio reporting regression (1 question)

**Category:** Ratio (denominator columns)

**Ladder step:** review whether the existing 'usually reported next to' comment is sufficient; if not, step 5

**Question IDs:** b-013

- `b-013`: "What share of sales dollars was paid by each payment method?" — was fixed in iteration 2, now regressed. The agent returns Payment Method Mix (Value) but may be omitting the denominator columns. Needs triage.

**Status:** planned
