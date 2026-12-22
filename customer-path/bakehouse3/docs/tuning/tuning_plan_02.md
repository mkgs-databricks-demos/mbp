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

Outcome (b-060): not changed in iteration 2 (DoD growth already has `format: percentage`; no comment edit in the iterations/02.md change list); still `unit_mismatch` in eval 01f1fdd1817c15969b17aa12fac1b793. Carried to tuning_plan_03.md.

Outcomes below are from eval run 01f1fdd1817c15969b17aa12fac1b793 (benchmark version 8). `pass` means the question is not in the tuning failure list of docs/tuning/iterations/02.md.

## Actions by metric view

### mv_bakehouse_retail_sales_customer_activity

**New dimension** (ladder step 6): Customer Gender

The source column `customer.gender` exists in `sales_customers` (already joined). The YAML comment says "Customer gender is not exposed: owner decision pending" — but 5 questions need it (`a-007`, `a-017`, `a-025`, `x-032`, `x-051`), all returning `no_sql`. Add the dimension with a comment noting the values in the data.

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| a-007 | Show customer revenue and revenue per customer by gender. | breakdown | deferred | not applied: Customer Gender dimension not added in iteration 2; still no_sql; carried to tuning_plan_03.md |
| a-017 | What was the purchase frequency of female customers in Austr | filter | deferred | not applied: Customer Gender dimension not added; still no_sql; carried to tuning_plan_03.md |
| a-025 | Compare purchase frequency for male versus female customers  | breakdown | deferred | not applied: Customer Gender dimension not added; still no_sql; carried to tuning_plan_03.md |
| x-032 | How did customer spend split by gender at stores in Japan? | cross_view | deferred | not applied: Customer Gender dimension not added; still no_sql; carried to tuning_plan_03.md |
| x-051 | Which suppliers serve stores where female customers spent th | cross_view | deferred | not applied: Customer Gender dimension not added; now wrong_answer (was no_sql); carried to tuning_plan_03.md |

**Comment / synonym** (ladder step 1)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| a-028 | Which franchise stores had more than 72 active customers? Li | filter | applied | pass: Active Customers comment (return value when filtering/ranking stores) fixed the regression |

**Coverage gap** (ladder step 6): add questions for Repeat Customers, Repeat Customer Rate measures and Transaction ID, Customer ID, Customer Continent, Transaction Year dimensions

Coverage gaps from `docs/tuning/coverage_gaps.md`:
- measures never asked about: Repeat Customers, Repeat Customer Rate
- dimensions never asked about: Transaction ID, Customer ID, Customer Continent, Transaction Year

Add questions under benchmark version 8 with `version_reason` naming each gap.

| Gap | Action | Status | Outcome |
|---|---|---|---|
| Repeat Customers measure | add 2 questions (1 filter, 1 breakdown) under v8 | applied | a-029, a-030 added under v8 (tuning split); both pass |
| Repeat Customer Rate measure | add 2 questions (1 ratio, 1 filter) under v8 | applied | a-031, a-032 added under v8 (tuning split); a-032 pass, a-031 wrong_answer (carried to tuning_plan_03.md) |
| Transaction ID dimension | add 1 question (edge: lookup by id) under v8 | applied | a-033 added under v8 (tuning split); pass |
| Customer ID dimension | add 1 question (filter: specific customer) under v8 | applied | a-034 added under v8 (tuning split); pass |
| Customer Continent dimension | add 1 question (breakdown by continent) under v8 | applied | covered by a-030 (repeat customers by continent, v8, tuning split); pass |
| Transaction Year dimension | skip: source data covers only 2024-05-01 to 2024-05-17 (single year); tag benchmark_defect if needed | applied (changed) | instead of skipping, a-038 added under v8 (well defined: 2024 count equals all-time count); pass; no benchmark_defect tag needed |

### mv_bakehouse_retail_sales_sales

**Comment / synonym** (ladder step 1)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| b-014 | What percentage of revenue comes from each product? | ratio | applied | pass |
| b-063 | Which weekdays are busiest by number of orders? | breakdown | applied | still wrong_answer; carried to tuning_plan_03.md |
| b-023 | Which 10 stores had the highest sales? Show store id and nam | breakdown | applied | pass: Revenue comment (return value when ranking stores) |

**Join issue** (ladder step 7): cross-view questions where the agent fails to combine views correctly. These need better join comments or relationship hints.

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| x-047 | What's the average selling price at stores by supplier size? | cross_view | applied | pass: Supplier Size comment (keep null group) |
| x-005 | What is the average ticket at stores grouped by the size of  | cross_view | applied | pass: Supplier Size comment (keep null group) |
| x-039 | Which ten cities have the most sales among stores that have  | cross_view | applied | still wrong_answer; carried to tuning_plan_03.md |
| x-030 | Who supplies the three top-selling stores, and which ingredie | cross_view | applied | pass: regression fixed (Supplier Name / Ingredient comments) |
| x-015 | By store country, how many franchises are there, how many so | cross_view | applied | still wrong_answer; carried to tuning_plan_03.md |
| x-008 | Which store had the most unique buyers, and in which city is | cross_view | applied | still wrong_answer; carried to tuning_plan_03.md |

### mv_bakehouse_retail_sales_supplier_coverage

**Missing measure / synonym** (ladder step 1, 6)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| b-046 | How many suppliers are on each continent? | breakdown | applied | still wrong_answer after Supplier Continent / Supplier Count comments and synonyms; carried to tuning_plan_03.md |

**Join issue** (ladder step 7)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| x-048 | For each franchise size, how many unique customers shopped a | cross_view | applied | still wrong_answer; carried to tuning_plan_03.md |
| x-040 | How much did customers from each country spend at stores gro | cross_view | applied | pass |

### Cross-view: no_sql regressions

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| x-007 | Which five stores have the highest spend per customer, and w | cross_view | applied | pass: no_sql regression fixed |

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
