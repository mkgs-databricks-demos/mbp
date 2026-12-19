# Tuning Plan 03

**Baseline:** tuning 69.3% (70/101), holdout 72.7% (24/33)
**After iteration 01:** tuning 77.2% (78/101), holdout 84.8% (28/33)
**After iteration 02:** tuning 80.2% (81/101), holdout 81.8% (27/33), eval run `01f1fbeae8251476b162304d3c043e74`
**Delta (iteration 02):** +3.0pp tuning (+3 net: 6 fixed, 3 regressed), -3.0pp holdout (-1)

**Remaining tuning-split failures:** 20

**Follow-up chains:** 0/8 (0/24 turns); expected_sql tokens are not rendered (`PARSE_SYNTAX_ERROR` at `$`), benchmark infrastructure issue, owner request open. Not tuned against.

**Asymptote:** not reached (2 plans applied, 3 required). Last deltas [7.92, 2.97] pp; holdout gap 3.03pp (above the 2.0pp tolerance; watch for overfitting: if holdout falls again while tuning rises, revert the newest agent-layer change first).

**Status:** applied (iteration 03, eval `01f1fbf32a9b17a6b2ed79e54ea83ac2`)
**After iteration 03:** tuning 88.1% (89/101), holdout 84.8% (28/33)
**Delta (iteration 03):** +7.9pp tuning (+8 net: 13 fixed, 5 regressed), +3.0pp holdout (+1)


## Two metrics from two views, agent answers one (9 questions)


### Metric view(s): mv_bakehouse_retail_sales_supplier_coverage, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_customer_activity

**Category:** Join issue (cross-grain: franchise-grain network counts vs transaction-grain sales)

**Ladder step:** 9 (one agent text instruction), after the exhaustion record below

**Question IDs:** x-016, x-025, x-042, x-015, x-014, x-038, x-037, x-050, x-054

**Expected effect:** the agent returns every metric the question names, combining a CTE per view on the shared dimension (Franchise Country / Franchise ID / Transaction Month Label)

**Status:** applied — 6/9 fixed (x-016, x-025, x-042, x-015, x-014, x-038 now correct); x-037, x-050, x-054 still failing

- `x-016`, `x-025`, `x-042`, `x-015`, `x-014`, `x-038`: question asks for a supplier_coverage measure (franchise network count, supplier coverage, approved suppliers, match rate) and a sales measure; agent returns only one view's measure.
- `x-037`: spend per customer (customer_activity) and average ticket (sales); agent returns only spend per customer.
- `x-050` (regressed): three-area row per store country; agent invents `SUM(MEASURE(...)) OVER (...)` on the sales view and drops the supplier metric.
- `x-054`: single largest sale at a store with no supplier on file; answer omits Franchise ID (column mismatch).

Exhaustion record:

```json
{"question_id": "x-016,x-025,x-042,x-015,x-014,x-038,x-037,x-050", "category": "Join issue",
 "tried": [{"step": 1, "iteration": 1, "result": "still failing: exact-value comments"},
           {"step": 1, "iteration": 2, "result": "still failing: view comments name the other view's measures"},
           {"step": 2, "iteration": 2, "result": "still failing: Franchise Count / Customer Transaction Count synonyms"},
           {"step": 3, "iteration": 2, "result": "not applicable: display names already match the business terms"},
           {"step": 4, "iteration": 2, "result": "not applicable: no unit mismatch"},
           {"step": 5, "iteration": 2, "result": "not applicable: expressions are correct per view"},
           {"step": 6, "iteration": 2, "result": "not applicable: a franchise-network count at transaction grain would only count selling stores (wrong grain)"},
           {"step": 7, "iteration": 1, "result": "tried: snowflake supplier join on sales fixed supplier-attribute questions; joining sales into the franchise-grain view would fan out revenue"},
           {"step": 8, "iteration": 2, "result": "not applicable: no glossary term covers combining two grains"}]}
```

Instruction text (one): "When a question asks for metrics that live in different metric views (for example franchise network counts or supplier coverage and sales revenue), compute each in its own CTE from its own view grouped by the shared dimension, then join the CTEs on that dimension and return every metric the question asks for."


## Top N with RANK instead of ORDER BY LIMIT (5 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_customer_activity

**Category:** Filter / edge (row count of top-N answers)

**Ladder step:** 9 (one agent text instruction), after the exhaustion record below

**Question IDs:** a-008, x-008, x-039, b-023, x-048

**Expected effect:** exact N rows for 'top N' / 'which N' / 'the most' questions

**Status:** applied — 4/5 fixed (x-008, x-039, b-023, x-048 now correct); a-008 still failing

Exhaustion record:

```json
{"question_id": "a-008,x-008,x-039,b-023,x-048", "category": "Filter / edge",
 "tried": [{"step": 1, "iteration": 2, "result": "still failing: view comments on sales and customer_activity say ORDER BY + LIMIT, no RANK; agent still emits RANK()"},
           {"step": 2, "iteration": 2, "result": "not applicable: no term is misread; the SQL shape is wrong"},
           {"step": 3, "iteration": 2, "result": "not applicable"},
           {"step": 4, "iteration": 2, "result": "not applicable"},
           {"step": 5, "iteration": 2, "result": "not applicable: measures are correct"},
           {"step": 6, "iteration": 2, "result": "not applicable: no missing measure"},
           {"step": 7, "iteration": 2, "result": "not applicable: no join problem"},
           {"step": 8, "iteration": 2, "result": "not applicable: no glossary term"}]}
```

Instruction text (one): "For 'top N', 'which N' or 'the most' questions, ORDER BY the measure DESC and LIMIT N; do not use RANK, DENSE_RANK or other window functions."


## Ratio answers without their reporting columns (4 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage

**Category:** Ambiguity (which supporting columns a share answer carries)

**Ladder step:** 1 (comment)

**Question IDs:** b-013, b-014, b-015, b-054

**Expected effect:** the step-1 'usually reported next to' comment fixed b-012 in iteration 02; apply the same pattern to the remaining ratios

**Status:** applied — 1/4 fixed (b-013 now correct); b-014, b-015, b-054 still failing (candidates for benchmark_defect review)

- `b-013`: Payment Method Mix (Value): comment to name both Gross Sales Revenue and Gross Sales Revenue All Payment Methods as the usual companions.
- `b-014` / `b-015`: Product Sales Mix (Revenue) / (Units): comments "Usually reported next to Gross Sales Revenue and Gross Sales Revenue All Products" / "next to Units Sold and Units Sold All Products".
- `b-054` (regressed): Supplier Coverage: comment "Usually reported next to Franchise Count; NULL for franchises with no supplier record".
- Note for the owner: these expectations carry denominator columns the question text does not ask for. If step 1 does not fix them, they are candidates for `benchmark_defect` review (not tagged yet).


## Supplier ingredient breakdowns (2 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales

**Category:** Join issue

**Ladder step:** 1 (comment), then 5

**Question IDs:** x-020, x-046

**Expected effect:** the agent now uses Supplier Ingredient on the sales view (single view); compare the agent's rows with the expected two-view result (inner join on Franchise ID drops stores without a supplier record, so the NULL ingredient group is absent from the expectation). Comment on Supplier Ingredient: "to exclude stores with no supplier on file, filter Has Supplier Record = 'Yes'". Verify by re-running both SQLs before applying.

**Status:** applied — 2/2 fixed (x-020, x-046 now correct)
