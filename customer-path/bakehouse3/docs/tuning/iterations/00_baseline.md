# Tuning iteration 0: baseline

| Metric | Value |
|---|---|
| Eval run | 01f1fdbcbbfa1f639a5e08e712206190 |
| Started | 2026-12-22T04:04:07+00:00 |
| Tuning accuracy | 58.8% (67/114) |
| Holdout accuracy | 70.7% (29/41) |
| Cross-view accuracy, tuning (scored separately) | 46.7% (21/45) |
| Cross-view accuracy, holdout (scored separately) | 62.5% (5/8) |
| Next plan | docs/tuning/tuning_plan_01.md |

## Changes

_None._

## Follow-up chains

Own category, outside the tuning gate: not in the tuning or holdout accuracy above.

| Metric | Value |
|---|---|
| Chains correct | 0.0% (0/8) |
| Turns correct | 33.3% (8/24) |

| Chain | Turn | Question | Matches expected | Error |
|---|---|---|---|---|
| x-c01 | x-c01.t2 | Focus on the top one. Which products sold best there? | no |  |
| x-c01 | x-c01.t3 | And what share of that country's revenue did each of those products make up? | no |  |
| x-c01 | x-c01.t4 | Now show the same product shares for the whole network, without the country filter. | no |  |
| x-c02 | x-c02.t1 | Show revenue by week. | no |  |
| x-c02 | x-c02.t2 | In the strongest of those weeks, how did the payment methods split by number of transactions? | no |  |
| x-c03 | x-c03.t3 | How does that compare with the average ticket for all stores of the same size? | no |  |
| x-c04 | x-c04.t2 | How many different customers bought there? | no |  |
| x-c04 | x-c04.t3 | And how often did each of them come back on average? | no |  |
| x-c05 | x-c05.t1 | What share of franchises in each country have a supplier on file? | no |  |
| x-c05 | x-c05.t2 | List the franchises in Japan that have no supplier record. | no |  |
| x-c06 | x-c06.t2 | How many of all those suppliers are approved, and what share is that? | no |  |
| x-c07 | x-c07.t2 | For the USA, which five states had the most buyers? | no |  |
| x-c07 | x-c07.t3 | What was spend per customer in those same states? | no |  |
| x-c08 | x-c08.t1 | How do purchases split between female and male customers? | no |  |
| x-c08 | x-c08.t2 | Which of those groups comes back more often? | no |  |
| x-c08 | x-c08.t3 | Show the daily number of buyers for that group. | no |  |

## Tuning failures

Holdout failures are not listed.

| Failure class | Count |
|---|---|
| unit_mismatch | 1 |
| needs_review | 0 |
| no_sql | 4 |
| sql_failed | 0 |
| wrong_answer | 40 |

| ID | Question | Class | Basis | SQL succeeded | Unit mismatch | Needs review | Error |
|---|---|---|---|---|---|---|---|
| x-047 | What's the average selling price at stores by supplier size? | wrong_answer | rerun | yes | no | no |  |
| b-053 | What's the approved supplier share for large suppliers? | wrong_answer | rerun | yes | no | no |  |
| x-005 | What is the average ticket at stores grouped by the size of their supplier? | wrong_answer | rerun | yes | no | no |  |
| b-017 | How many transactions did we have each week? | wrong_answer | rerun | yes | no | no |  |
| x-054 | What was the largest single sale amount at a store with no supplier on file, and how many sales were that amount? | wrong_answer | rerun | yes | no | no |  |
| x-011 | How many units did each buying customer take home per week on average? | wrong_answer | rerun | yes | no | no |  |
| b-012 | What is the tender mix by number of transactions? | wrong_answer | rerun | yes | no | no |  |
| x-004 | How many baked goods were sold by stores, grouped by the continent their supplier is on? | wrong_answer | rerun | yes | no | no |  |
| x-016 | For each store country, compare revenue with the share of franchises that have a supplier on file. | wrong_answer | rerun | yes | no | no |  |
| b-057 | Break down revenue by supplier continent and size for stores that have a supplier on file. | wrong_answer | rerun | yes | no | no |  |
| a-024 | Which customer state has the lowest revenue per customer, among states with at least 5 active customers? | wrong_answer | rerun | yes | no | no |  |
| b-029 | What were sales in US stores? | wrong_answer | rerun | yes | no | no |  |
| a-008 | Which 9 customer states have the most active customers? | wrong_answer | rerun | yes | no | no |  |
| x-051 | Which suppliers serve stores where female customers spent the most? Show the top three suppliers. | wrong_answer | rerun | yes | no | no |  |
| x-025 | By store country, how many franchises does each supplier serve on average, and what was the revenue? | wrong_answer | rerun | yes | no | no |  |
| x-028 | Show weekly revenue for stores that have a supplier record. | wrong_answer | rerun | yes | no | no |  |
| x-035 | Show units sold and customer transactions for each quarter start date. | wrong_answer | rerun | yes | no | no |  |
| x-048 | For each franchise size, how many unique customers shopped at the store with the most buyers? | wrong_answer | rerun | yes | no | no |  |
| x-008 | Which store had the most unique buyers, and in which city is it? | wrong_answer | rerun | yes | no | no |  |
| x-021 | What share of transactions used each card type at stores with and without a supplier record? | wrong_answer | rerun | yes | no | no |  |
| b-013 | What share of sales dollars was paid by each payment method? | wrong_answer | rerun | yes | no | no |  |
| b-018 | What were monthly units sold, by month start date? | wrong_answer | rerun | yes | no | no |  |
| x-039 | Which ten cities have the most sales among stores that have a supplier on file? | wrong_answer | rerun | yes | no | no |  |
| a-007 | Show customer revenue and revenue per customer by gender. | no_sql | none | no | no | no |  |
| b-014 | What percentage of revenue comes from each product? | wrong_answer | rerun | yes | no | no |  |
| x-024 | At stores without a supplier on file, how much did customers from each state spend? | wrong_answer | rerun | yes | no | no |  |
| x-010 | Week by week, how many items did we sell and how many different customers bought? | wrong_answer | rerun | yes | no | no |  |
| b-020 | What was the average ticket per quarter? | wrong_answer | rerun | yes | no | no |  |
| x-043 | What share of sales value was paid with each card type, grouped by the store's supplier continent? | wrong_answer | rerun | yes | no | no |  |
| x-040 | How much did customers from each country spend at stores grouped by where the store's supplier is based? | wrong_answer | rerun | yes | no | no |  |
| a-017 | What was the purchase frequency of female customers in Australia? | no_sql | none | no | no | no |  |
| b-015 | What share of units sold is each product? | wrong_answer | rerun | yes | no | no |  |
| b-061 | Which day saw the biggest jump in sales versus the day before? | wrong_answer | rerun | yes | no | no |  |
| x-036 | Month by month, how did revenue compare with the number of buying customers? | wrong_answer | rerun | yes | no | no |  |
| x-042 | By store country, how many approved suppliers are there and what did those stores sell? | wrong_answer | rerun | yes | no | no |  |
| x-033 | Which five stores get the most repeat visits per customer, and what are they called? | wrong_answer | rerun | yes | no | no |  |
| b-063 | Which weekdays are busiest by number of orders? | wrong_answer | rerun | yes | no | no |  |
| a-025 | Compare purchase frequency for male versus female customers in each country. | no_sql | none | no | no | no |  |
| x-032 | How did customer spend split by gender at stores in Japan? | no_sql | none | no | no | no |  |
| b-060 | For each day, show sales, the previous day's sales and the daily percentage change. | unit_mismatch | rerun | yes | yes | no |  |
| b-023 | Which 10 stores had the highest sales? Show store id and name. | wrong_answer | rerun | yes | no | no |  |
| b-040 | What is the supplier approval rate? | wrong_answer | rerun | yes | no | no |  |
| b-030 | How many transactions did XL-size stores record? | wrong_answer | rerun | yes | no | no |  |
| x-015 | By store country, how many franchises are there, how many sold something, and what did they sell? | wrong_answer | rerun | yes | no | no |  |
| x-018 | In the store country with the highest sales, what share of suppliers are approved? | wrong_answer | rerun | yes | no | no |  |

## Unit mismatches

Right number, wrong unit (a 0-1 ratio as a percentage, or the reverse): fix the measure `format` or comment (ladder step 4), not its semantics.

* b-060: For each day, show sales, the previous day's sales and the daily percentage change. (basis rerun)

## Suspected benchmark defects

Tagged `benchmark_defect`: never tuned against; corrections need a new benchmark version.

* b-069: Which cities have the most franchise locations? Show the top ten. (reason: Owner review 2026-12-21: below the top city every city has Franchise Count 1, so the rest of the top ten is an arbitrary pick among ties.)
* b-070: How many franchises does each supplier id serve? Show the top ten. (reason: Owner review 2026-12-21: every supplier id serves exactly one franchise, so the top ten is an arbitrary pick among ties.)
