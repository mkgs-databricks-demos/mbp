# Tuning iteration 0: baseline

| Metric | Value |
|---|---|
| Eval run | 01f1fbda39d71c39b260608e44140316 |
| Started | 2026-12-19T18:30:11.643119+00:00 |
| Tuning accuracy | 69.3% (70/101) |
| Holdout accuracy | 72.7% (24/33) |
| Cross-view accuracy, tuning (scored separately) | 51.1% (23/45) |
| Cross-view accuracy, holdout (scored separately) | 44.4% (4/9) |
| Asymptote reached | no |
| Stop rule | 0 tuning plan(s) applied; the stop rule needs at least 3 |
| Last deltas (pp) | [] |
| Holdout gap (pp) | 0.0 |

## Changes

_None._

## Follow-up chains

Own category, outside the tuning gate: not in the tuning or holdout accuracy above.

| Metric | Value |
|---|---|
| Chains correct | 0.0% (0/8) |
| Turns correct | 0.0% (0/24) |

| Chain | Turn | Question | Matches expected | Error |
|---|---|---|---|---|
| x-c01 | x-c01.t1 | What was total revenue for each store country? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c01 | x-c01.t2 | Focus on the top one. Which products sold best there? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c01 | x-c01.t3 | And what share of that country's revenue did each of those products make up? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c01 | x-c01.t4 | Now show the same product shares for the whole network, without the country filter. | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c02 | x-c02.t1 | Show revenue by week. | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c02 | x-c02.t2 | In the strongest of those weeks, how did the payment methods split by number of transactions? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c03 | x-c03.t1 | Which five stores sold the most? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c03 | x-c03.t2 | For the first store on that list, what was its average ticket and basket size? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c03 | x-c03.t3 | How does that compare with the average ticket for all stores of the same size? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c04 | x-c04.t1 | Which store had the highest revenue? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c04 | x-c04.t2 | How many different customers bought there? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c04 | x-c04.t3 | And how often did each of them come back on average? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c05 | x-c05.t1 | What share of franchises in each country have a supplier on file? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c05 | x-c05.t2 | List the franchises in Japan that have no supplier record. | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c05 | x-c05.t3 | How much did those stores sell in total? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c06 | x-c06.t1 | How many suppliers do we have for each ingredient? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c06 | x-c06.t2 | How many of all those suppliers are approved, and what share is that? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c06 | x-c06.t3 | Break the supplier count down by continent instead. | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c07 | x-c07.t1 | How many customers bought from us, by customer country? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c07 | x-c07.t2 | For the USA, which five states had the most buyers? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c07 | x-c07.t3 | What was spend per customer in those same states? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c08 | x-c08.t1 | How do purchases split between female and male customers? | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |
| x-c08 | x-c08.t2 | Which of those groups comes back more often? | no |  |
| x-c08 | x-c08.t3 | Show the daily number of buyers for that group. | no | RuntimeError: expected_sql did not succeed (FAILED): [PARSE_SYNTAX_ERROR] Syntax error at or near '$'. SQLSTATE: 4260... |

## Tuning failures

Holdout failures are not listed.

| Failure class | Count |
|---|---|
| unit_mismatch | 0 |
| needs_review | 0 |
| no_sql | 0 |
| sql_failed | 0 |
| wrong_answer | 31 |

| ID | Question | Class | Basis | SQL succeeded | Unit mismatch | Needs review | Error |
|---|---|---|---|---|---|---|---|
| x-047 | What's the average selling price at stores by supplier size? | wrong_answer | rerun | yes | no | no |  |
| x-005 | What is the average ticket at stores grouped by the size of their supplier? | wrong_answer | rerun | yes | no | no |  |
| x-054 | What was the single largest sale (transaction id and amount) at a store with no supplier on file? | wrong_answer | rerun | yes | no | no |  |
| x-011 | How many units did each buying customer take home per week on average? | wrong_answer | rerun | yes | no | no |  |
| b-012 | What is the tender mix by number of transactions? | wrong_answer | rerun | yes | no | no |  |
| x-004 | How many baked goods were sold by stores, grouped by the continent their supplier is on? | wrong_answer | rerun | yes | no | no |  |
| x-016 | For each store country, compare revenue with the share of franchises that have a supplier on file. | wrong_answer | rerun | yes | no | no |  |
| x-013 | What are the average check and the average number of visits per customer across the whole chain? | wrong_answer | rerun | yes | no | no |  |
| x-031 | What is the product mix by revenue at stores with and without a supplier record? | wrong_answer | rerun | yes | no | no |  |
| b-029 | What were sales in US stores? | wrong_answer | rerun | yes | no | no |  |
| a-008 | Which 5 customer states have the most active customers? | wrong_answer | rerun | yes | no | no |  |
| x-025 | By store country, how many franchises does each supplier serve on average, and what was the revenue? | wrong_answer | rerun | yes | no | no |  |
| x-035 | Show units sold and customer transactions for each quarter start date. | wrong_answer | rerun | yes | no | no |  |
| x-048 | For each franchise size, how many unique customers shopped at the store with the most buyers? | wrong_answer | rerun | yes | no | no |  |
| x-008 | Which store had the most unique buyers, and in which city is it? | wrong_answer | rerun | yes | no | no |  |
| x-021 | What share of transactions used each card type at stores with and without a supplier record? | wrong_answer | rerun | yes | no | no |  |
| b-013 | What share of sales dollars was paid by each payment method? | wrong_answer | rerun | yes | no | no |  |
| x-039 | Which ten cities have the most sales among stores that have a supplier on file? | wrong_answer | rerun | yes | no | no |  |
| x-029 | What were daily transactions at stores with no supplier on file? | wrong_answer | rerun | yes | no | no |  |
| b-014 | What percentage of revenue comes from each product? | wrong_answer | rerun | yes | no | no |  |
| x-010 | Week by week, how many items did we sell and how many different customers bought? | wrong_answer | rerun | yes | no | no |  |
| b-020 | What was the average ticket per quarter? | wrong_answer | rerun | yes | no | no |  |
| x-043 | What share of sales value was paid with each card type, grouped by the store's supplier continent? | wrong_answer | rerun | yes | no | no |  |
| b-015 | What share of units sold is each product? | wrong_answer | rerun | yes | no | no |  |
| x-014 | How many stores are in the franchise network, and how many of them recorded at least one sale? | wrong_answer | rerun | yes | no | no |  |
| x-042 | By store country, how many approved suppliers are there and what did those stores sell? | wrong_answer | rerun | yes | no | no |  |
| x-032 | How did customer spend split by gender at stores in Japan? | wrong_answer | rerun | yes | no | no |  |
| b-023 | Which 10 stores had the highest sales? Show store id and name. | wrong_answer | rerun | yes | no | no |  |
| x-012 | Give me the headline numbers for the network: total revenue, number of transactions and number of unique customers. | wrong_answer | rerun | yes | no | no |  |
| b-030 | How many transactions did XL-size stores record? | wrong_answer | rerun | yes | no | no |  |
| x-015 | By store country, how many franchises are there, how many sold something, and what did they sell? | wrong_answer | rerun | yes | no | no |  |

## Unit mismatches

Right number, wrong unit (a 0-1 ratio as a percentage, or the reverse): fix the measure `format` or comment (ladder step 4), not its semantics.

_None._

## Suspected benchmark defects

Tagged `benchmark_defect`: never tuned against; corrections need a new benchmark version.

_None._
