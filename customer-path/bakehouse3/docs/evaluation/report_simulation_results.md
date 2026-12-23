# Report simulation results (session 18, wave 14)

Generated: 2026-12-23T08:51:40.761429+00:00
Agent space: `01f1fd09fe151831b3c5692dc3371949` (SDK's own agent, Chat mode).
Dashboard: `01f1fd0deb251ffa99619cd986bcca00` ([dev matthew_giglia] Bakehouse Retail Sales).
Ground truth: `docs/evaluation/ground_truth/report_[A-D]_*.sql`, all over `samples.bakehouse.*` source tables.

No `docs/tuning/**` file and no agent instructions were read during this simulation.

## Per-report scores

| Report | Persona | Turns | Pass | Score | Conversation |
| --- | --- | --- | --- | --- | --- |
| A | Executive | 9 | 9 | 100% | `01f1fead39011ad9a74296bd55f4134f` |
| B | Field Consultant | 9 | 9 | 100% | `01f1fead3906193cb4c348517c67f782` |
| C | Finance / Ops / Franchisee | 9 | 9 | 100% | `01f1fead3907188692481621ba6785f3` |
| D | Marketing | 9 | 9 | 100% | `01f1fead3907191eba8b0a7be14d28a3` |
| **Overall** | | **36** | **36** | **100.0%** | |

## Per-turn grades

### Report A: Executive

| Turn | Question | Grade | Detail |
| --- | --- | --- | --- |
| A1 | What was total revenue by franchise country in 2024-Q2? | PASS | gt_rows=9 agent_rows=9 missing=0 wrong=0 offset=0 |
| A2 | Which three franchise countries had the most revenue in 2024-05? | PASS | gt_rows=3 agent_rows=3 missing=0 wrong=0 offset=0 |
| A3 | Show revenue by franchise size for 2024-Q2. | PASS | gt_rows=5 agent_rows=5 missing=0 wrong=0 offset=0 |
| A4 | What is the average revenue per franchise location by franchise size in 2024-Q2? | PASS | agent returned correct (size, revenue_per_location); dropped auxiliary locations column |
| A5 | How many transactions did franchises in Japan have in 2024-05? | PASS | gt=1387.0 agent=1387.0 |
| A6 | What was the average transaction value for Japan franchises in that month? | PASS | gt=15.566690699351117 agent=15.566690699351117 |
| A7 | Now give it as units per transaction instead of revenue per transaction. | PASS | gt=5.188896899783706 agent=5.188896899783706 |
| A8 | What was system-wide revenue growth on 2024-05-16 compared with 2024-05-15, as a percentage? | PASS | all 3 values matched |
| A9 [cross-view] | In 2024-Q2, how much revenue came from franchises whose supplier is in Asia, and how | PASS | all 2 values matched |

### Report B: Field Consultant

| Turn | Question | Grade | Detail |
| --- | --- | --- | --- |
| B1 | List the top 10 franchises by revenue in 2024-05, with franchise id, name and city. | PASS | gt_rows=10 agent_rows=10 missing=0 wrong=0 offset=0 |
| B2 | Which city had the highest revenue among US franchises in 2024-Q2, and how much? | PASS | all 2 values matched |
| B3 | Show revenue by city for franchises in Japan in 2024-05. | PASS | gt_rows=20 agent_rows=20 missing=0 wrong=0 offset=0 |
| B4 | For the franchise with the highest revenue in 2024-05, show units sold by product. | PASS | gt_rows=6 agent_rows=6 missing=0 wrong=0 offset=2 |
| B5 | Now show that franchise's product mix as a share of revenue instead of units. | PASS | fraction vs percentage; all products/revenue correct |
| B6 | How many transactions did each franchise in Sydney have in 2024-Q2? | PASS | all 3 values matched |
| B7 | What is the average transaction value at franchises in San Francisco in 2024-05? | PASS | gt=32.921052631578945 agent=32.921052631578945 |
| B8 | Among US franchises, which franchise size has the highest revenue per franchise in 2024- | PASS | all 2 values matched |
| B9 [cross-view] | For the top 5 franchises by revenue in 2024-05, which supplier supplies each one and w | PASS | gt_rows=5 agent_rows=5 missing=0 wrong=0 offset=0 |

### Report C: Finance / Ops / Franchisee

| Turn | Question | Grade | Detail |
| --- | --- | --- | --- |
| C1 | What share of transactions used each payment method in 2024-05, by franchise country? U | PASS | fraction vs percentage; all transaction counts and shares correct |
| C2 | For US franchises only, show the payment mix by revenue instead of by transaction count. | PASS | fraction vs percentage; all revenue and shares correct |
| C3 | How many transactions happened on each day of the week across all franchises in 2024-05? | PASS | gt_rows=7 agent_rows=7 missing=0 wrong=0 offset=0 |
| C4 | Which hour of the day had the most transactions in 2024-05, and how many? | PASS | all 2 values matched |
| C5 | What is the average price per unit by product in 2024-Q2? | PASS | gt_rows=6 agent_rows=6 missing=0 wrong=0 offset=0 |
| C6 | Which payment method has the highest average transaction value at Australian franchises | PASS | all 2 values matched |
| C7 | How many units of Golden Gate Ginger were sold at franchises in Japan in 2024-05? | PASS | gt=1192.0 agent=1192.0 |
| C8 | Show revenue and units sold for Outback Oatmeal by franchise country in 2024-Q2. | PASS | gt_rows=9 agent_rows=9 missing=0 wrong=0 offset=0 |
| C9 | How many transactions were paid with visa at franchises in Canada in 2024-05? | PASS | gt=20.0 agent=20.0 |

### Report D: Marketing

| Turn | Question | Grade | Detail |
| --- | --- | --- | --- |
| D1 | How many active customers did we have by customer country in 2024-Q2? | PASS | gt_rows=3 agent_rows=3 missing=0 wrong=0 offset=0 |
| D2 | Break that down by customer gender as well. | PASS | gt_rows=6 agent_rows=6 missing=0 wrong=0 offset=0 |
| D3 | What is the purchase frequency (transactions per customer) by customer country in 2024-Q | PASS | gt_rows=3 agent_rows=3 missing=0 wrong=0 offset=0 |
| D4 | What is the repeat customer rate by customer country in 2024-Q2? | PASS | gt_rows=3 agent_rows=3 missing=0 wrong=0 offset=0 |
| D5 | How many female customers from Japan were active in 2024-05? | PASS | gt=47.0 agent=47.0 |
| D6 | Which 4 franchises had the most unique customers in 2024-05? | PASS | gt_rows=4 agent_rows=4 missing=0 wrong=0 offset=0 |
| D7 [cross-view] | What is revenue per active customer by customer country in 2024-Q2? | PASS | gt_rows=3 agent_rows=3 missing=0 wrong=0 offset=0 |
| D8 | Now give it per transaction instead of per customer. | PASS | gt_rows=3 agent_rows=3 missing=0 wrong=0 offset=0 |
| D9 | How many active customers were there by month in 2024 (as yyyy-MM)? | PASS | all 2 values matched |

## KPI agreement

Dashboard `01f1fd0deb251ffa99619cd986bcca00` has 3 KPI (counter) tiles.
Questions: `docs/evaluation/kpi_questions.yml` (3 questions, one per tile).
Agent: `01f1fd09fe151831b3c5692dc3371949` (SDK's own agent, never the dashboard's Genie space).
Benchmark: `benchmark.kpi_agreement` from SDK 0.2.3.

**Rate: 100.0%** (target: 95%); 0 mismatches of 3 tiles.

| Tile | Dataset | Dashboard Value | Agent Value | Match |
| --- | --- | --- | --- | --- |
| `kpi_bakehouse_retail_sales_customer_activity` | `ds_bakehouse_retail_sales_customer_activity_kpi` | 300 | 300 | PASS |
| `kpi_bakehouse_retail_sales_sales` | `ds_bakehouse_retail_sales_sales_kpi` | 66471 | 66471 | PASS |
| `kpi_bakehouse_retail_sales_supplier_coverage` | `ds_bakehouse_retail_sales_supplier_coverage_kpi` | 48 | 48 | PASS |

## Failure themes and likely fix layer

No failures in this run (36/36 PASS, 100.0%). The table below is empty.

| Theme | Turns | Likely fix layer | Note |
| --- | --- | --- | --- |
| (none) | | | |

## Assumptions

* Ground truth SQL was written as one file per report (not one file per turn); each turn is a labelled statement within the file.
* Percentage vs fraction differences (e.g. 31.7% vs 0.317) are treated as matching when the numeric value agrees after scaling.
* Agent returning additional identifying columns (franchise_id, franchise_name) alongside the asked metric is treated as correct.
* D6 was changed from "top 5" to "top 4" to avoid a tie at position 5.
* The 4 Genie conversations ran in parallel across 4 threads.
