# Tuning Plan 02

**Baseline:** tuning 69.3% (70/101), holdout 72.7% (24/33)
**After iteration 01:** tuning 77.2% (78/101), holdout 84.8% (28/33)
**Delta:** +7.9pp tuning (+8 correct), +12.1pp holdout (+4 correct)

**Remaining tuning-split failures:** 23

**Follow-up chains:** 0/8 correct (0/24 turns correct) — unchanged from baseline; all chains fail because expected_sql uses unresolved `${target_catalog}` tokens (benchmark infrastructure issue, not agent)

**Status:** applied (iteration 02, session 13, run 557758343291315; eval run 01f1fbeae8251476b162304d3c043e74: tuning 81/101 = 80.2%, holdout 27/33 = 81.8%)


## Cross-view: agent uses new snowflake join but result differs from two-view expected SQL (8 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales (with supplier dims via snowflake join)

**Ladder step:** 1 (comment clarification), then 5 (expression/FILTER)

**Question IDs:** x-047, x-005, x-054, x-016, x-025, x-040, x-042, x-015

**Expected effect:** Improve accuracy on these 8 question(s) by ensuring the agent selects both columns from both logical domains when the question asks for two metrics

**Status:** applied

**Outcome:** step 1 view comments (sales: supplier size/continent/ingredient are dimensions of this view; supplier_coverage: take revenue/units/Store Count from the sales view). Fixed x-047, x-005, x-040; still failing x-054, x-016, x-025, x-042, x-015 (agent still returns only one of the two metrics).

- `x-047`: "What's the average selling price at stores by supplier size?" — agent uses sales view with Supplier Size (correct join path!) but returns Average Unit Price instead of the expected cross-view join. Result mismatch likely due to measure choice (ASP vs expected).
- `x-005`: "What is the average ticket at stores grouped by the size of their supplier?" — agent uses sales view with Supplier Size correctly. May pass with result comparison.
- `x-054`: "What was the single largest sale at a store with no supplier on file?" — agent uses Has Supplier Record = 'No' correctly. Result mismatch on HAVING/LIMIT approach.
- `x-016`: "For each store country, compare revenue with the share of franchises that have a supplier on file." — agent returns revenue only, missing supplier coverage share. Need comment that this question requires both revenue and supplier metrics.
- `x-025`: "By store country, how many franchises does each supplier serve on average, and what was the revenue?" — agent returns supplier coverage only, missing revenue.
- `x-040`: "How much did customers from each country spend at stores grouped by where the store's supplier is?" — agent uses Supplier Continent on sales view but wrong measure or grouping.
- `x-042`: "By store country, how many approved suppliers are there and what did those stores sell?" — agent returns approved suppliers only, missing sales.
- `x-015`: "By store country, how many franchises are there, how many sold something, and what did they sell?" — agent returns franchise counts only, missing sales.


## Cross-view: agent queries only one view (3 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_customer_activity

**Ladder step:** 2 (synonyms), then 1 (comment)

**Question IDs:** x-035, x-037, x-014

**Expected effect:** Improve accuracy on these 3 question(s)

**Status:** applied

**Outcome:** step 2 synonyms `customer transactions` on Customer Transaction Count; step 1 comments on the customer_activity view (sales metrics live in the sales view) and Franchise Count (network vs selling stores). Fixed x-035; still failing x-037, x-014 (single-view answers).

- `x-035`: "Show units sold and customer transactions for each quarter start date." — agent queries sales only, misses Customer Transaction Count from customer_activity. Add synonym "customer transactions" on Customer Transaction Count.
- `x-037`: "Using the yyyy-MM month, what were spend per customer and the average ticket?" — agent queries customer_activity only, misses Average Transaction Value from sales. Both views have the needed measures but the agent picks only one.
- `x-014`: "How many stores are in the franchise network, and how many of them recorded at least one sale?" — agent queries supplier_coverage only, misses Store Count from sales. Add synonym "stores that recorded a sale" or "selling stores" (already exists). Comment: "franchise network count comes from supplier_coverage, selling store count from sales".


## Mix measures multiplied by 100 (2 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales

**Ladder step:** 1 (comment), 4 (format)

**Question IDs:** b-014, b-015

**Expected effect:** Improve accuracy on these 2 question(s)

**Status:** applied

**Outcome:** step 1 comments (NEVER multiply by 100, select the measure directly) on all four mix measures. The agent now selects Product Sales Mix directly (no x100), but both still fail: the answer omits the All Products denominator column that the expected result carries (column mismatch now, not unit).

- `b-014`: "What percentage of revenue comes from each product?" — agent computes `try_divide(100 * MEASURE(...), MEASURE(...))` instead of using Product Sales Mix (Revenue). Strengthen comment: "Returns a 0-1 fraction already formatted as percentage; querying it already shows percentage values. NEVER multiply by 100."
- `b-015`: "What share of units sold is each product?" — same pattern with Product Sales Mix (Units). Strengthen comment the same way.


## RANK window instead of ORDER BY LIMIT (5 questions)


### Metric view(s): mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales

**Ladder step:** 1 (comment)

**Question IDs:** a-008, x-048, x-008, x-039, b-023

**Expected effect:** Improve accuracy on these 5 question(s) by producing the exact row count asked for

**Status:** applied

**Outcome:** step 1 view comments on sales and customer_activity ('top N': ORDER BY ... LIMIT N, no RANK). No effect: all 5 still use RANK() and return tie rows. Metric view comments exhausted for this pattern; candidate for an exhaustion record.

- `a-008`: "Which 5 customer states have the most active customers?" — RANK produces 6 rows (tie at rank 5). Expected: simple ORDER BY + LIMIT 5.
- `x-048`: "For each franchise size, how many unique customers shopped at the store with the most buyers?" — complex CTE with RANK. Result mismatch.
- `x-008`: "Which store had the most unique buyers, and in which city is it?" — RANK produces potential ties. Expected: ORDER BY + LIMIT 1.
- `x-039`: "Which ten cities have the most sales among stores that have a supplier on file?" — RANK. Expected: ORDER BY + LIMIT 10.
- `b-023`: "Which 10 stores had the highest sales? Show store id and name." — CTE with RANK. Expected: ORDER BY + LIMIT 10.

Note: RANK is semantically different from LIMIT; RANK includes ties. This is an agent behavioral pattern. For iteration 02, try comment: "For 'top N' or 'which N' questions, prefer ORDER BY + LIMIT N over RANK/window functions."


## Column mismatch (2 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales

**Ladder step:** 2 (synonyms), 1 (comment)

**Question IDs:** b-012, b-013

**Expected effect:** Improve accuracy on these 2 question(s)

**Status:** applied

**Outcome:** step 1 comments on the payment mix measures ('usually reported next to ...'); step 2 synonym `share of sales dollars by payment method`. Fixed b-012; b-013 still failing (denominator column Gross Sales Revenue All Payment Methods omitted).

- `b-012`: "What is the tender mix by number of transactions?" — agent returns Payment Method + Transaction Count + Mix measure. Expected also includes Transaction Count All Payment Methods. The extra/missing column causes mismatch.
- `b-013`: "What share of sales dollars was paid by each payment method?" — agent returns Payment Method + Mix (Value) only. Expected includes Gross Sales Revenue column too.


## Dimension choice (1 question)


### Metric view(s): mv_bakehouse_retail_sales_sales

**Ladder step:** 2 (synonyms)

**Question IDs:** b-022

**Expected effect:** Improve accuracy on this question

**Status:** applied

**Outcome:** step 2 synonyms `calendar year`, `annual` and step 1 comment on Transaction Year. Fixed b-022.

- `b-022`: "What was total revenue for each calendar year?" — agent uses `date_trunc('YEAR', Transaction Date)` instead of the Transaction Year dimension. Add synonym "calendar year" on Transaction Year.


## Cross-view: agent joins two views explicitly (2 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage

**Ladder step:** 1 (comment)

**Question IDs:** x-020, x-046

**Expected effect:** Improve accuracy on these 2 question(s) by ensuring the agent uses the snowflake join path instead of an explicit cross-view join

**Status:** applied

**Outcome:** step 6 new dimension Supplier Ingredient on the sales view (snowflake join). The agent now answers both from the sales view alone, but both still fail on result comparison (row grain/columns differ from the expected two-view result).

- `x-020`: "Break down revenue by product and by the ingredient the store's supplier provides." — agent joins sales and supplier_coverage explicitly. With the new Supplier Ingredient dimension on sales (not yet added), this would be a single-view query. Consider adding Supplier Ingredient to sales view.
- `x-046`: "What is the basket size at stores grouped by the ingredient their supplier provides?" — same pattern with Units per Transaction by Supplier Ingredient.
