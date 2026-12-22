# Tuning Plan 01

**Date:** 2026-12-22
**Baseline:** tuning 58.8% (67/114), holdout 70.7% (29/41)
**Cross-view tuning:** 46.7% (21/45)
**Benchmark version:** 7
**Status:** applied (iteration 1, eval 01f1fdc59255138cbccfa9679243a123)
**Follow-up chains:** 0.0% chains, 33.3% turns

## Benchmark defects (not tuned against)

| ID | Question | Reason |
|---|---|---|
| b-069 | Which cities have the most franchise locations? Show the top | Owner review 2026-12-21: below the top city every city has Franchise Count 1, so |
| b-070 | How many franchises does each supplier id serve? Show the to | Owner review 2026-12-21: every supplier id serves exactly one franchise, so the  |

## Unit / format failures

| ID | Question | Ladder step |
|---|---|---|
| b-060 | For each day, show sales, the previous day's sales and the d | 4: format |

## Actions by metric view

### mv_bakehouse_retail_sales_sales

**Missing measure** (ladder step 6)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| x-032 | How did customer spend split by gender at stores in Japan? | cross_view | applied | still failing |

**Synonym gap** (ladder step 1)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| b-017 | How many transactions did we have each week? | time | applied | fixed |
| b-057 | Break down revenue by supplier continent and size for stores | breakdown | applied | fixed |
| b-029 | What were sales in US stores? | filter | applied | fixed |
| b-018 | What were monthly units sold, by month start date? | time | applied | fixed |
| b-020 | What was the average ticket per quarter? | time | applied | fixed |
| b-063 | Which weekdays are busiest by number of orders? | breakdown | applied | still failing |
| b-023 | Which 10 stores had the highest sales? Show store id and nam | breakdown | applied | still failing |
| b-030 | How many transactions did XL-size stores record? | filter | applied | fixed |

**Ambiguity** (ladder step 1)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| b-012 | What is the tender mix by number of transactions? | ratio | applied | fixed |
| b-013 | What share of sales dollars was paid by each payment method? | ratio | applied | fixed |
| b-014 | What percentage of revenue comes from each product? | ratio | applied | still failing |
| b-015 | What share of units sold is each product? | ratio | applied | fixed |
| b-061 | Which day saw the biggest jump in sales versus the day befor | ratio | applied | fixed |

**Join issue** (ladder step 7)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| x-047 | What's the average selling price at stores by supplier size? | cross_view | applied | still failing |
| x-005 | What is the average ticket at stores grouped by the size of  | cross_view | applied | still failing |
| x-054 | What was the largest single sale amount at a store with no s | cross_view | applied | fixed |
| x-011 | How many units did each buying customer take home per week o | cross_view | applied | fixed |
| x-004 | How many baked goods were sold by stores, grouped by the con | cross_view | applied | fixed |
| x-016 | For each store country, compare revenue with the share of fr | cross_view | applied | fixed |
| x-025 | By store country, how many franchises does each supplier ser | cross_view | applied | fixed |
| x-028 | Show weekly revenue for stores that have a supplier record. | cross_view | applied | fixed |
| x-035 | Show units sold and customer transactions for each quarter s | cross_view | applied | fixed |
| x-008 | Which store had the most unique buyers, and in which city is | cross_view | applied | still failing |
| x-021 | What share of transactions used each card type at stores wit | cross_view | applied | fixed |
| x-039 | Which ten cities have the most sales among stores that have  | cross_view | applied | still failing |
| x-010 | Week by week, how many items did we sell and how many differ | cross_view | applied | fixed |
| x-043 | What share of sales value was paid with each card type, grou | cross_view | applied | fixed |
| x-036 | Month by month, how did revenue compare with the number of b | cross_view | applied | fixed |
| x-042 | By store country, how many approved suppliers are there and  | cross_view | applied | fixed |
| x-033 | Which five stores get the most repeat visits per customer, a | cross_view | applied | fixed |
| x-015 | By store country, how many franchises are there, how many so | cross_view | applied | still failing |
| x-018 | In the store country with the highest sales, what share of s | cross_view | applied | fixed |

### mv_bakehouse_retail_sales_supplier_coverage

**Synonym gap** (ladder step 1)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| b-053 | What's the approved supplier share for large suppliers? | filter | applied | fixed |

**Ambiguity** (ladder step 1)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| b-040 | What is the supplier approval rate? | ratio | applied | fixed |

**Join issue** (ladder step 7)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| x-047 | What's the average selling price at stores by supplier size? | cross_view | applied | still failing |
| x-005 | What is the average ticket at stores grouped by the size of  | cross_view | applied | still failing |
| x-054 | What was the largest single sale amount at a store with no s | cross_view | applied | fixed |
| x-004 | How many baked goods were sold by stores, grouped by the con | cross_view | applied | fixed |
| x-016 | For each store country, compare revenue with the share of fr | cross_view | applied | fixed |
| x-051 | Which suppliers serve stores where female customers spent th | cross_view | applied | still failing |
| x-025 | By store country, how many franchises does each supplier ser | cross_view | applied | fixed |
| x-028 | Show weekly revenue for stores that have a supplier record. | cross_view | applied | fixed |
| x-048 | For each franchise size, how many unique customers shopped a | cross_view | applied | still failing |
| x-021 | What share of transactions used each card type at stores wit | cross_view | applied | fixed |
| x-039 | Which ten cities have the most sales among stores that have  | cross_view | applied | still failing |
| x-024 | At stores without a supplier on file, how much did customers | cross_view | applied | fixed |
| x-043 | What share of sales value was paid with each card type, grou | cross_view | applied | fixed |
| x-040 | How much did customers from each country spend at stores gro | cross_view | applied | still failing |
| x-042 | By store country, how many approved suppliers are there and  | cross_view | applied | fixed |
| x-015 | By store country, how many franchises are there, how many so | cross_view | applied | still failing |
| x-018 | In the store country with the highest sales, what share of s | cross_view | applied | fixed |

### mv_bakehouse_retail_sales_customer_activity

**Missing measure** (ladder step 6)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| a-007 | Show customer revenue and revenue per customer by gender. | breakdown | applied | still failing |
| a-017 | What was the purchase frequency of female customers in Austr | filter | applied | still failing |
| a-025 | Compare purchase frequency for male versus female customers  | breakdown | applied | still failing |
| x-032 | How did customer spend split by gender at stores in Japan? | cross_view | applied | still failing |

**Synonym gap** (ladder step 1)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| a-008 | Which 9 customer states have the most active customers? | breakdown | applied | fixed |

**Filter / edge** (ladder step 5)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| a-024 | Which customer state has the lowest revenue per customer, am | edge | applied | fixed |

**Join issue** (ladder step 7)

| ID | Question | Type | Status | Outcome |
|---|---|---|---|---|
| x-011 | How many units did each buying customer take home per week o | cross_view | applied | fixed |
| x-051 | Which suppliers serve stores where female customers spent th | cross_view | applied | still failing |
| x-035 | Show units sold and customer transactions for each quarter s | cross_view | applied | fixed |
| x-048 | For each franchise size, how many unique customers shopped a | cross_view | applied | still failing |
| x-008 | Which store had the most unique buyers, and in which city is | cross_view | applied | still failing |
| x-024 | At stores without a supplier on file, how much did customers | cross_view | applied | fixed |
| x-010 | Week by week, how many items did we sell and how many differ | cross_view | applied | fixed |
| x-040 | How much did customers from each country spend at stores gro | cross_view | applied | still failing |
| x-036 | Month by month, how did revenue compare with the number of b | cross_view | applied | fixed |
| x-033 | Which five stores get the most repeat visits per customer, a | cross_view | applied | fixed |

## Summary

| Category | Count |
|---|---|
| Join issue | 23 |
| Synonym gap | 10 |
| Ambiguity | 6 |
| Missing measure | 4 |
| Benchmark defect | 2 |
| Filter / edge | 1 |
| Unit / format | 1 |

Total tuning failures: 47 (of 114 tuning questions)
Benchmark defects: 2 (not tuned against)
Actionable: 45
