# Tuning Plan 03

**Date:** 2026-12-22
**After iteration 2:** tuning 85.7% (108/126), holdout 89.1% (41/46)
**Cross-view tuning:** 77.8% (35/45)
**Benchmark version:** 8
**Follow-up chains:** 12.5% chains (1/8), 41.7% turns (10/24)
**Status:** applied (session 14, 2026-12-22; eval run 01f1fe5752e31a28aca7b34c5240c99e)

## Benchmark defects (not tuned against)

| ID | Question | Reason |
|---|---|---|
| b-069 | Which cities have the most franchise locations? Show the top | Owner review 2026-12-21: below the top city every city has Franchise Count 1, so |
| b-070 | How many franchises does each supplier id serve? Show the to | Owner review 2026-12-21: every supplier id serves exactly one franchise, so the  |

## Unit / format failures

| ID | Question | Ladder step | Status / Outcome |
|---|---|---|---|
| b-060 | For each day, show sales, the previous day's sales and the d | 1: comment (DoD Revenue Growth already has format: percentage; add comment clarifying the measure already returns a percentage so the agent should not multiply by 100) | Status: applied. Outcome: pass (comment strengthened: format already shows 0.05 as 5%, * 100 double-scales) |

## Actions by metric view

### mv_bakehouse_retail_sales_customer_activity

**New dimension** (ladder step 6): Customer Gender

The source column `customer.gender` exists in `sales_customers` (already joined via the `customer` join group). Planned in tuning_plan_02 but not implemented in iteration 2. Add a dimension with values from the data and a descriptive comment. This addresses 4 no_sql failures directly.

Exhaustion record: no lower ladder step (1-5) can resolve a missing dimension; step 6 is the first applicable step.

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| a-007 | Show customer revenue and revenue per customer by gender. | breakdown | deferred | still no_sql: Customer Gender not added; owner decision on gender segmentation pending (docs/research/05_domain_subdomain_proposal.md); carried to tuning_plan_04.md |
| a-017 | What was the purchase frequency of female customers in Austr | filter | deferred | still no_sql: owner decision pending; carried to tuning_plan_04.md |
| a-025 | Compare purchase frequency for male versus female customers  | breakdown | deferred | still no_sql: owner decision pending; carried to tuning_plan_04.md |
| x-032 | How did customer spend split by gender at stores in Japan? | cross_view | deferred | still no_sql: owner decision pending; carried to tuning_plan_04.md |

**Comment** (ladder step 1): Repeat Customer Rate

a-031 asks "What share of our buyers made more than one purchase?" The agent returns `MEASURE(Repeat Customer Rate)` which is correct, but the expected SQL computes it from scratch. The generated SQL returns the right semantic answer. If the row values match, this is a grading issue (the expected_sql uses a subquery while the metric view pre-computes the same ratio). Check whether the result rows actually differ; if not, tag `benchmark_defect`.

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| a-031 | What share of our buyers made more than one purchase? | ratio | applied | rate matches (1.0 both); expected SQL adds 2 unrequested columns; tagged benchmark_defect (metadata only, frozen_changes []); not tuned against |

### mv_bakehouse_retail_sales_sales

**Comment** (ladder step 1)

b-063: the agent adds `RANK() OVER` and returns only the busiest weekday (rank=1), but the question asks for all weekdays ordered by volume. Add a comment: "When a question asks which weekdays are busiest, return all days of the week ordered by the measure, not just the top one."

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| b-063 | Which weekdays are busiest by number of orders? | breakdown | applied | pass: Day of Week comment (return every weekday ordered) |

### mv_bakehouse_retail_sales_supplier_coverage

**Comment** (ladder step 1)

b-046: the agent uses `Supplier Count` grouped by `Supplier Continent`, which looks correct. The expected SQL counts `DISTINCT supplierID` from the franchises→suppliers join. If the values match, this is a grading mismatch (the metric view measure should equal the raw query). Check row values; if they match, tag `benchmark_defect`.

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| b-046 | How many suppliers are on each continent? | breakdown | applied | pass: rows differed only by a null-continent row with 0 suppliers (not a defect); Supplier Count and Supplier Continent comments (leave out null group when counting suppliers) |

### Cross-view: join and query structure issues

These 9 cross-view failures involve the agent combining two metric views. Many produce correct SQL structure but wrong results due to join fan-out or incorrect filtering. Ladder: first try comments on the involved dimensions/measures (step 1), then join hints (step 7), then agent instructions (step 8) only after exhaustion.

**Comment / join hint** (ladder steps 1, 7)

| ID | Question | Type | Views | Status | Outcome |
|---|---|---|---|---|---|
| x-051 | Which suppliers serve stores where female customers spent the most? | cross_view | customer_activity, supplier_coverage | deferred | still wrong_answer: needs Customer Gender (owner decision pending); carried to tuning_plan_04.md |
| x-025 | By store country, how many franchises does each supplier serve on average, and what was the revenue? | cross_view | sales, supplier_coverage | applied | pass: Franchises per Supplier comment (group by Franchise Country only) |
| x-048 | For each franchise size, how many unique customers shopped at the store with the most buyers? | cross_view | customer_activity, supplier_coverage | applied | pass: customer_activity Active Customers comment (one row per group, MAX over stores) |
| x-008 | Which store had the most unique buyers, and in which city is it? | cross_view | sales, customer_activity | applied | pass: sales Active Customers comment (LIMIT 1, not RANK ties) |
| x-039 | Which ten cities have the most sales among stores that have a supplier on file? | cross_view | sales, supplier_coverage | applied | pass: Revenue comment (exactly N rows, LIMIT N) |
| x-020 | Break down revenue by product and by the ingredient the store's supplier provides. | cross_view | sales, supplier_coverage | applied | pass: Supplier Ingredient comment (leave out null group for per-ingredient breakdowns; fixes the iteration 2 regression) |
| x-002 | How many sales transactions happened at stores supplied with each ingredient? | cross_view | sales, supplier_coverage | applied | pass: Supplier Ingredient comment |
| x-046 | What is the basket size at stores grouped by the ingredient their supplier provides? | cross_view | sales, supplier_coverage | applied | pass: Supplier Ingredient comment |
| x-015 | By store country, how many franchises are there, how many sold something, and what did they sell? | cross_view | sales, supplier_coverage | not_applied | still wrong_answer: 'what did they sell' is read as a product breakdown; no lower-ladder fix chosen this iteration; carried to tuning_plan_04.md |

## Summary

| Category | Count |
|---|---|
| New dimension (Customer Gender, deferred from plan 02) | 4 |
| Cross-view join / query structure | 9 |
| Comment / synonym (single-view) | 3 |
| Unit / format | 1 |
| Benchmark defect | 2 (not tuned against) |

Total actionable tuning failures: 16 (of 126 tuning questions, excluding 2 benchmark defects)
Follow-up chains remain at 12.5% (1/8); chain improvements are a secondary target.
