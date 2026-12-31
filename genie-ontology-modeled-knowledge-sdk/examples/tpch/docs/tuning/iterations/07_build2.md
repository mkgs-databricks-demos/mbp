# Tuning iteration 7: build2_benchmark_v2

| Metric | Value |
|---|---|
| Eval run | 01f1fae7303918a8b6008db20d45db0f |
| Started | 2026-12-18T13:30:27+00:00 |
| Tuning accuracy | 93.2% (191/205) |
| Holdout accuracy | 91.3% (42/46) |
| Cross-view accuracy, tuning (scored separately) | 91.6% (76/83) |
| Cross-view accuracy, holdout (scored separately) | 86.4% (19/22) |
| Next plan | none in build 2 (no tuning); build-3 input |

## Changes

* benchmark v2 loaded (251 single-turn questions); no tuning

## Tuning failures

Holdout failures are not listed.

| Failure class | Count |
|---|---|
| unit_mismatch | 0 |
| needs_review | 0 |
| no_sql | 0 |
| sql_failed | 0 |
| wrong_answer | 14 |

| ID | Question | Class | Basis | SQL succeeded | Unit mismatch | Needs review | Error |
|---|---|---|---|---|---|---|---|
| x041 | For each ship month in 1997, show net revenue shipped and the average transit days. | wrong_answer | rerun | yes | no | no |  |
| f025 | Show the monthly returned revenue for orders placed in the fourth quarter of 1993. | wrong_answer | rerun | yes | no | no |  |
| v010 | What was the average order value by quarter in 1996? Show the quarter as year and quarter. | wrong_answer | rerun | yes | no | no |  |
| s030 | Show net revenue by order month for the first quarter of 1995. | wrong_answer | rerun | yes | no | no |  |
| s008 | Give the monthly header order total for 1997. | wrong_answer | rerun | yes | no | no |  |
| x004 | For each month of 1995, show the number of orders placed next to gross sales before discounts. | wrong_answer | rerun | yes | no | no |  |
| x017 | Compare high-priority orders with all other orders: order count and average fulfillment cycle in days. | wrong_answer | rerun | yes | no | no |  |
| f008 | For TPC-H query 12, how many lines shipped by MAIL or SHIP were received late despite shipping before the commit date... | wrong_answer | rerun | yes | no | no |  |
| x014 | For each order quarter of 1993, show the order count and the share of order lines that were returned. | wrong_answer | rerun | yes | no | no |  |
| x012 | Month by month in 1994, compare orders placed with the quantity of items returned. | wrong_answer | rerun | yes | no | no |  |
| f006 | What was the average number of days between order placement and shipment for each ship month in 1996? | wrong_answer | rerun | yes | no | no |  |
| x103 | For 1993, show returned quantity for each order quarter alongside the full-year 1993 profit. | wrong_answer | rerun | yes | no | no |  |
| f011 | What is the on-time shipping rate for lines shipped by AIR, as a fraction? | wrong_answer | rerun | yes | no | no |  |
| x093 | Month by month in 1995, show orders placed, net revenue and returned revenue. | wrong_answer | rerun | yes | no | no |  |

## Unit mismatches

Right number, wrong unit (a 0-1 ratio as a percentage, or the reverse): fix the measure `format` or comment (ladder step 4), not its semantics.

_None._

## Suspected benchmark defects

Tagged `benchmark_defect`: never tuned against; corrections need a new benchmark version.

_None._
