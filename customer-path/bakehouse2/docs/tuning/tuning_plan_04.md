# Tuning Plan 04

**Baseline:** tuning 69.3% (70/101), holdout 72.7% (24/33)
**After iteration 01:** tuning 77.2% (78/101), holdout 84.8% (28/33)
**After iteration 02:** tuning 80.2% (81/101), holdout 81.8% (27/33)
**After iteration 03:** tuning 88.1% (89/101), holdout 84.8% (28/33), eval run `01f1fbf32a9b17a6b2ed79e54ea83ac2`
**Delta (iteration 03):** +7.9pp tuning (+8 net: 13 fixed, 5 regressed), +3.0pp holdout (+1)

**Remaining tuning-split failures:** 12

**Follow-up chains:** 0/8 (0/24 turns); expected_sql tokens are not rendered (`PARSE_SYNTAX_ERROR` at `$`), benchmark infrastructure issue, owner request open. Not tuned against.

**Asymptote:** not reached (3 plans applied, window [2.97, 7.92] pp; each must be < 1.0). Holdout gap 0.0pp (healthy).

**Status:** planned


## Cross-view regressions from the CTE-join instruction (5 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage, mv_bakehouse_retail_sales_customer_activity

**Category:** Join issue (the step-9 CTE-join instruction may have changed behaviour on previously-correct cross-view questions)

**Ladder step:** 1 (comment refinement on the views involved), then re-evaluate; if still failing, step 5 (expression or filter)

**Question IDs:** b-024, x-004, x-018, x-040, x-047

**Expected effect:** the regressions are side effects of the new cross-view instruction interacting with existing view comments; targeted comments should restore correctness without losing the gains from the instruction

**Status:** planned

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

**Status:** planned

- `x-037`: spend per customer (customer_activity) and average ticket (sales) by yyyy-MM month; the CTE instruction should apply but the agent may not join on Transaction Month Label. Comment on Transaction Month Label dimension to clarify it is the shared time dimension across views.
- `x-050`: three-area row per store country (revenue, unique buyers, franchise count with supplier); three views needed in CTEs; the instruction covers this but the agent may still invent window functions. If step 1 does not fix it, this is a candidate for step 10 (example SQL).
- `x-054`: single largest sale at a store with no supplier on file; the agent should filter Has Supplier Record = 'No' on the sales view, not join to supplier_coverage; comment may need to clarify that Has Supplier Record is on the sales view.


## Still-failing top-N question (1 question)


### Metric view(s): mv_bakehouse_retail_sales_customer_activity

**Category:** Filter / edge (row count)

**Ladder step:** 1 (comment on Active Customers or view)

**Question IDs:** a-008

**Expected effect:** the step-9 instruction fixed 4/5 top-N questions; a-008 may have a different root cause (the question asks 'which 5 states' and the agent may return all states)

**Status:** planned

- `a-008`: "Which 5 customer states have the most active customers?" — check if the agent uses ORDER BY + LIMIT 5. If it does but the rows don't match, the issue may be a column mismatch (Customer State vs State).


## Ratio reporting columns still failing (3 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage

**Category:** Ambiguity (denominator columns the question does not ask for)

**Ladder step:** 1 (comment refinement); if still failing, candidates for `benchmark_defect` review

**Question IDs:** b-014, b-015, b-054

**Expected effect:** the 'usually reported next to' comment fixed b-013 but not b-014, b-015, b-054; the expectations carry denominator columns (All Products totals, Franchise Count) that the question text does not explicitly request. If step 1 refinement does not fix them, tag as `benchmark_defect` for owner review.

**Status:** planned

- `b-014`: "What percentage of revenue comes from each product?" — expects Product Sales Mix (Revenue) + Gross Sales Revenue + Gross Sales Revenue All Products; the comment says 'usually reported next to' but the agent may still omit the denominators.
- `b-015`: "What share of units sold is each product?" — expects Product Sales Mix (Units) + Units Sold + Units Sold All Products; same pattern.
- `b-054`: "What is franchises-per-supplier for franchises that have no supplier record?" — Supplier Coverage is NULL for no-supplier groups by definition; the expectation may be testing the NULL handling. Check if the agent returns the correct answer (NULL or 0) and whether the column set matches.
