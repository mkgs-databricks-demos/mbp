# Tuning Plan 02

**Date:** 2026-12-22
**After iteration 1:** tuning 80.7% (92/114), holdout 85.4% (35/41)
**Cross-view tuning:** 75.6% (34/45)
**Benchmark version:** 7
**Follow-up chains:** 12.5% chains (1/8), 50.0% turns (12/24)
**Status:** applied (session 13, wave 9, run 781914527918389; re-evaluated with eval run 01f1fdd1817c15969b17aa12fac1b793: tuning 85.7% (108/126), holdout 89.1% (41/46), cross-view tuning 77.8% (35/45), benchmark version 8)

## Benchmark defects (not tuned against)

| ID | Question | Reason |
|---|---|---|
| b-069 | Which cities have the most franchise locations? Show the top | Owner review 2026-12-21: below the top city every city has Franchise Count 1, so |
| b-070 | How many franchises does each supplier id serve? Show the to | Owner review 2026-12-21: every supplier id serves exactly one franchise, so the  |

## Unit / format failures

| ID | Question | Ladder step |
|---|---|---|
| b-060 | For each day, show sales, the previous day's sales and the d | 4: format (DoD growth comment: clarify the measure returns a fraction, not a percentage; add format: percent) |

## Actions by metric view

### mv_bakehouse_retail_sales_customer_activity

**New dimension** (ladder step 6): Customer Gender

The source column `customer.gender` exists in `sales_customers` (already joined). The YAML comment says "Customer gender is not exposed: owner decision pending" — but 5 questions need it (`a-007`, `a-017`, `a-025`, `x-032`, `x-051`), all returning `no_sql`. Add the dimension with a comment noting the values in the data.

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| a-007 | Show customer revenue and revenue per customer by gender. | breakdown | planned | |
| a-017 | What was the purchase frequency of female customers in Austr | filter | planned | |
| a-025 | Compare purchase frequency for male versus female customers  | breakdown | planned | |
| x-032 | How did customer spend split by gender at stores in Japan? | cross_view | planned | |
| x-051 | Which suppliers serve stores where female customers spent th | cross_view | planned | |

**Comment / synonym** (ladder step 1)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| a-028 | Which franchise stores had more than 72 active customers? Li | filter | planned | |

**Coverage gap** (ladder step 6): add questions for Repeat Customers, Repeat Customer Rate measures and Transaction ID, Customer ID, Customer Continent, Transaction Year dimensions

Coverage gaps from `docs/tuning/coverage_gaps.md`:
- measures never asked about: Repeat Customers, Repeat Customer Rate
- dimensions never asked about: Transaction ID, Customer ID, Customer Continent, Transaction Year

Add questions under benchmark version 8 with `version_reason` naming each gap.

| Gap | Action | Status | Outcome |
|---|---|---|---|
| Repeat Customers measure | add 2 questions (1 filter, 1 breakdown) under v8 | planned | |
| Repeat Customer Rate measure | add 2 questions (1 ratio, 1 filter) under v8 | planned | |
| Transaction ID dimension | add 1 question (edge: lookup by id) under v8 | planned | |
| Customer ID dimension | add 1 question (filter: specific customer) under v8 | planned | |
| Customer Continent dimension | add 1 question (breakdown by continent) under v8 | planned | |
| Transaction Year dimension | skip: source data covers only 2024-05-01 to 2024-05-17 (single year); tag benchmark_defect if needed | planned | |

### mv_bakehouse_retail_sales_sales

**Comment / synonym** (ladder step 1)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| b-014 | What percentage of revenue comes from each product? | ratio | planned | |
| b-063 | Which weekdays are busiest by number of orders? | breakdown | planned | |
| b-023 | Which 10 stores had the highest sales? Show store id and nam | breakdown | planned | |

**Join issue** (ladder step 7): cross-view questions where the agent fails to combine views correctly. These need better join comments or relationship hints.

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| x-047 | What's the average selling price at stores by supplier size? | cross_view | planned | |
| x-005 | What is the average ticket at stores grouped by the size of  | cross_view | planned | |
| x-039 | Which ten cities have the most sales among stores that have  | cross_view | planned | |
| x-030 | Who supplies the three top-selling stores, and which ingredie | cross_view | planned | |
| x-015 | By store country, how many franchises are there, how many so | cross_view | planned | |
| x-008 | Which store had the most unique buyers, and in which city is | cross_view | planned | |

### mv_bakehouse_retail_sales_supplier_coverage

**Missing measure / synonym** (ladder step 1, 6)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| b-046 | How many suppliers are on each continent? | breakdown | planned | |

**Join issue** (ladder step 7)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| x-048 | For each franchise size, how many unique customers shopped a | cross_view | planned | |
| x-040 | How much did customers from each country spend at stores gro | cross_view | planned | |

### Cross-view: no_sql regressions

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| x-007 | Which five stores have the highest spend per customer, and w | cross_view | planned | |

## Summary

| Category | Count |
|---|---|
| New dimension (Customer Gender) | 5 |
| Join issue (cross-view) | 9 |
| Comment / synonym | 4 |
| Missing measure / synonym | 1 |
| Unit / format | 1 |
| Coverage gap questions | ~7 new questions |
| Benchmark defect | 2 (not tuned against) |

Total actionable tuning failures: 20 (of 114 tuning questions)
Regressions from iteration 1: 4 (a-028, b-046, x-007, x-030)
Benchmark defects: 2 (not tuned against)
