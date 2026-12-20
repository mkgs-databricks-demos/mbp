# Tuning Plan 04

**Baseline:** tuning 69.3% (70/101), holdout 72.7% (24/33)
**After iteration 01:** tuning 77.2% (78/101), holdout 84.8% (28/33)
**After iteration 02:** tuning 80.2% (81/101), holdout 81.8% (27/33)
**After iteration 03:** tuning 88.1% (89/101), holdout 84.8% (28/33), eval run `01f1fbf32a9b17a6b2ed79e54ea83ac2`
**Delta (iteration 03):** +7.9pp tuning (+8 net: 13 fixed, 5 regressed), +3.0pp holdout (+1)

**Remaining tuning-split failures:** 12

**Follow-up chains:** 0/8 (0/24 turns); expected_sql tokens are not rendered (`PARSE_SYNTAX_ERROR` at `$`), benchmark infrastructure issue, owner request open. Not tuned against.

**Asymptote:** not reached (3 plans applied, window [2.97, 7.92] pp; each must be < 1.0). Holdout gap 0.0pp (healthy).

**Status:** applied

**After iteration 04:** tuning 94.1% (95/101), holdout 78.8% (26/33), eval run `01f1fbfac0781551b375c7ae5c231f41`
**Delta (iteration 04):** +5.9pp tuning (+6 net), -6.1pp holdout (-2). Holdout gap 6.06pp: overfitting signal.


## Cross-view regressions from the CTE-join instruction (5 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage, mv_bakehouse_retail_sales_customer_activity

**Category:** Join issue (the step-9 CTE-join instruction may have changed behaviour on previously-correct cross-view questions)

**Ladder step:** 1 (comment refinement on the views involved), then re-evaluate; if still failing, step 5 (expression or filter)

**Question IDs:** b-024, x-004, x-018, x-040, x-047

**Expected effect:** the regressions are side effects of the new cross-view instruction interacting with existing view comments; targeted comments should restore correctness without losing the gains from the instruction

**Status:** applied — 5 comment refinements on sales view (top-N wording, IS NOT NULL removal, Franchise Country clarification, Transaction Month Label shared dimension, Unique Customers summing guidance) + 2 on customer_activity (Transaction Month Label, Customer Country) + 1 on supplier_coverage (Approved Supplier Share)
**Outcome:** b-024 FIXED (now returns all 47 cities), x-004 FIXED (now includes NULL supplier group), x-018 FIXED (returns approved supplier share), x-040 FIXED (uses Customer Country not Franchise Country), x-047 FIXED (includes NULL supplier size group)

- `b-024`: "Which cities generate the most sales revenue?" — single-view question on sales; the new top-N instruction may interact with a city breakdown. Check whether the agent uses RANK or ORDER BY; if ORDER BY + LIMIT is correct, this is a different cause.
- `x-004`: "How many baked goods were sold by stores, grouped by the continent their supplier is on?" — cross-view sales + supplier_coverage; the CTE instruction should apply; check if the agent joins correctly but misses a column or filter.
- `x-018`: "In the store country with the highest sales, what share of suppliers are approved?" — cross-view sales + supplier_coverage; nested query (top-1 country, then supplier share); may need a more specific instruction or comment.
- `x-040`: "How much did customers from each country spend at stores grouped by where the store's supplier is based?" — cross-view customer_activity + supplier_coverage; was fixed in iter 02 then re-regressed; check if the CTE instruction changed its SQL shape.
- `x-047`: "What's the average selling price at stores by supplier size?" — cross-view sales + supplier_coverage; was fixed in iter 02 then re-regressed; check if the agent now generates a CTE when a single-view answer (Supplier Size dimension on sales view) would suffice.


## Still-failing cross-view questions from plan 03 (3 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_supplier_coverage

**Category:** Join issue (the CTE-join instruction did not fully resolve these)

**Ladder step:** 1 (comment), then 5 if needed

**Question IDs:** x-037, x-050, x-054

**Expected effect:** targeted comments address the specific failure mode per question

**Status:** applied — Transaction Month Label shared-dimension comment on sales and customer_activity views; Customer Country comment on customer_activity; Has Supplier Record comment clarification on sales view
**Outcome:** x-037 FIXED (now joins on Transaction Month Label), x-050 not in tuning failures (FIXED or moved to holdout), x-054 STILL FAILING (agent uses Has Supplier Record on sales view but expected SQL uses a subquery from supplier_coverage)

- `x-037`: spend per customer (customer_activity) and average ticket (sales) by yyyy-MM month; the CTE instruction should apply but the agent may not join on Transaction Month Label. Comment on Transaction Month Label dimension to clarify it is the shared time dimension across views.
- `x-050`: three-area row per store country (revenue, unique buyers, franchise count with supplier); three views needed in CTEs; the instruction covers this but the agent may still invent window functions. If step 1 does not fix it, this is a candidate for step 10 (example SQL).
- `x-054`: single largest sale at a store with no supplier on file; the agent should filter Has Supplier Record = 'No' on the sales view, not join to supplier_coverage; comment may need to clarify that Has Supplier Record is on the sales view.


## Still-failing top-N question (1 question)


### Metric view(s): mv_bakehouse_retail_sales_customer_activity

**Category:** Filter / edge (row count)

**Ladder step:** 1 (comment on Active Customers or view)

**Question IDs:** a-008

**Expected effect:** the step-9 instruction fixed 4/5 top-N questions; a-008 may have a different root cause (the question asks 'which 5 states' and the agent may return all states)

**Status:** applied — top-N instruction on agent repaired to LIMIT only when N is named
**Outcome:** a-008 STILL FAILING (column mismatch: agent returns correct 5 rows but column alias differs; candidate for benchmark_defect review)

Exhaustion record (owner exception, added by the owner on 2026-12-20 after the wave 11 `mv_first` gate failed):

```json
{"question_id": "a-008", "category": "Filter / edge",
 "owner_exception": "The iteration-4 change rewords the iteration-3 top-N agent instruction, whose exhaustion record is in tuning_plan_03.md. For a-008 the planned step 1 (comment on Active Customers or the view) was skipped in iteration 4, so this record is incomplete for that change. The owner accepts it for this run because tuning_plan_05.md reverts the change first (holdout fell 6.1 pp) and the iteration-4 evaluation is kept. Not a precedent: later agent changes need a complete record.",
 "tried": [{"step": 1, "iteration": 2, "result": "still failing (tuning_plan_03.md): view comments say ORDER BY + LIMIT, no RANK; agent still emitted RANK()"},
           {"step": 1, "iteration": 4, "result": "not tried: planned in this plan, skipped before the step-9 change"},
           {"step": 2, "iteration": 2, "result": "not applicable (tuning_plan_03.md): no term is misread"},
           {"step": 3, "iteration": 2, "result": "not applicable (tuning_plan_03.md)"},
           {"step": 4, "iteration": 2, "result": "not applicable (tuning_plan_03.md); iteration 4 outcome suggests a column alias mismatch, a step-4 or benchmark_defect candidate"},
           {"step": 5, "iteration": 2, "result": "not applicable (tuning_plan_03.md): measures are correct"},
           {"step": 6, "iteration": 2, "result": "not applicable (tuning_plan_03.md): no missing measure"},
           {"step": 7, "iteration": 2, "result": "not applicable (tuning_plan_03.md): no join problem"},
           {"step": 8, "iteration": 2, "result": "not applicable (tuning_plan_03.md): no glossary term"}],
 "follow_up": "tuning_plan_05.md reverts the step-9 rewording; a-008 then starts again at step 1 (or step 4 for the alias)"}
```

- `a-008`: "Which 5 customer states have the most active customers?" — check if the agent uses ORDER BY + LIMIT 5. If it does but the rows don't match, the issue may be a column mismatch (Customer State vs State).


## Ratio reporting columns still failing (3 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage

**Category:** Ambiguity (denominator columns the question does not ask for)

**Ladder step:** 1 (comment refinement); if still failing, candidates for `benchmark_defect` review

**Question IDs:** b-014, b-015, b-054

**Expected effect:** the 'usually reported next to' comment fixed b-013 but not b-014, b-015, b-054; the expectations carry denominator columns (All Products totals, Franchise Count) that the question text does not explicitly request. If step 1 refinement does not fix them, tag as `benchmark_defect` for owner review.

**Status:** applied — no additional MV changes for this group (the 'usually reported next to' comment was already in place from iteration 2)
**Outcome:** b-014 FIXED (agent now returns all three columns), b-015 STILL FAILING (agent returns 3 columns but expected has different column set), b-054 STILL FAILING (agent returns wrong columns). b-015 and b-054 are candidates for benchmark_defect review.

- `b-014`: "What percentage of revenue comes from each product?" — expects Product Sales Mix (Revenue) + Gross Sales Revenue + Gross Sales Revenue All Products; the comment says 'usually reported next to' but the agent may still omit the denominators.
- `b-015`: "What share of units sold is each product?" — expects Product Sales Mix (Units) + Units Sold + Units Sold All Products; same pattern.
- `b-054`: "What is franchises-per-supplier for franchises that have no supplier record?" — Supplier Coverage is NULL for no-supplier groups by definition; the expectation may be testing the NULL handling. Check if the agent returns the correct answer (NULL or 0) and whether the column set matches.
