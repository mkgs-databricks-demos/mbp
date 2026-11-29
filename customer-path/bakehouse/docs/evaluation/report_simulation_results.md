# Independent Report Simulation Results — bakehouse_retail_sales

* Build run 409860738864401 (job 138308594859344), wave 14, session 18. Date 2026-11-29 (UTC).
* Genie Agent: space `01f1eaeeac87195fa93d5b083cc91e84` (`bakehouse_retail_sales_agent`, from `docs/deployment/deployment_results.md`).
* Independence: personas and ground truth were written from `docs/research/**`, `docs/data_profiles/**` and the source tables only. No file under `docs/tuning/` and no Genie Agent instructions were read.
* Personas: [personas.md](personas.md). Ground truth: [ground_truth/](ground_truth/) (one file per report, one labelled statement per turn), over `samples.bakehouse.*`, not the metric views.
* Method: each report ran as one Genie conversation (`start_conversation_and_wait` for turn 1, `create_message_and_wait` for turns 2-10). A turn is correct when Genie's query result contains every ground-truth value (numbers within 0.5% or 0.01, fractions and percentages treated as equal, e.g. 0.1744 = 17.44%; the franchise id column in r1-t04 is not required). Every automatic mismatch was reviewed by hand against Genie's SQL and text.

## Overall

| report | persona | turns | correct | score |
|---|---|---|---|---|
| r1 | Regional Operations Director | 10 | 10 | 100% |
| r2 | Product Category Manager | 10 | 10 | 100% |
| r3 | Finance and Payments Analyst | 10 | 8 | 80% |
| r4 | Customer and Supply Insights Analyst | 10 | 8 | 80% |
| **overall** | | **40** | **36** | **90.0%** |

Target 80%: met. No backlog item is required by the target; the four misses are listed under Findings for the owner.

## ground_truth

Every ground-truth file was written before its report ran, and all 40 statements ran `SUCCEEDED` on warehouse `24087b85239cacac` (Statement Execution API, read-only). The statements run were parsed from the saved files and checked to be identical to them.

| report | file | file written (UTC) | ground truth ran (UTC) | statements SUCCEEDED | report conversation ran (UTC) |
|---|---|---|---|---|---|
| r1 | `ground_truth/r1_regional_operations.sql` | 2026-11-29T04:55:09Z | 04:55:34-04:55:43Z | 10/10 | 04:56:31-04:58:49Z |
| r2 | `ground_truth/r2_product_category.sql` | 2026-11-29T04:55:09Z | 04:55:44-04:55:52Z | 10/10 | 04:56:36-04:58:52Z |
| r3 | `ground_truth/r3_finance_payments.sql` | 2026-11-29T04:55:09Z | 04:55:53-04:56:00Z | 10/10 | 04:56:41-04:58:47Z |
| r4 | `ground_truth/r4_customer_supply.sql` | 2026-11-29T04:55:09Z | 04:56:01-04:56:10Z | 10/10 | 04:56:46-04:58:54Z |

## report_simulation

### r1 — Regional Operations Director

Conversation `01f1ebb13e5a1c6496da7ef883077e5e`.

| turn | question | ground truth | Genie result | grade | note |
|---|---|---|---|---|---|
| r1-t01 | What were total gross sales across all franchises? | 66471 | 66471 | correct | |
| r1-t02 | And how many transactions was that? | 3333 | 66471, 3333 | correct | returned sales and transactions together |
| r1-t03 | What was the average transaction value? | 19.94 | 19.9433 | correct | |
| r1-t04 | Which 5 franchises had the highest gross sales? | Baked Bliss 6642; Sweet Sinsations 4512; The Crumbly Nook 2790; Butter Bliss 2514; Golden Crumbs 2502 | same 5 franchises, ids and values | correct | |
| r1-t05 | How many units did the top one sell? | Baked Bliss 2214 | Baked Bliss 2214 | correct | follow-up context kept |
| r1-t06 | Which store country had the highest gross sales? | Japan 21591 | Japan 21591 | correct | |
| r1-t07 | Break down gross sales by franchise size. | XL 19983; S 15111; M 10923; XXL 10542; L 9912 | same 5 sizes and values | correct | |
| r1-t08 | What is the average gross sales per franchise in Japan? | 1079.55 | 1079.55 | correct | |
| r1-t09 | Which franchise city had the lowest gross sales? | Sapporo 177 | Sapporo 177 | correct | |
| r1-t10 | How many franchises are there in the US? | 16 | 16 | correct | |

**r1 score: 10/10 (100%).**

### r2 — Product Category Manager

Conversation `01f1ebb1414814a583a29e75419a50a1`.

| turn | question | ground truth | Genie result | grade | note |
|---|---|---|---|---|---|
| r2-t01 | Which product sold the most units? | Golden Gate Ginger 3865 | Golden Gate Ginger 3865 | correct | |
| r2-t02 | Rank all products by gross sales. | Golden Gate Ginger 11595; Outback Oatmeal 11199; Austin Almond Biscotti 11148; Tokyo Tidbits 10986; Pearly Pies 10785; Orchard Oasis 10758 | same ranking and values | correct | |
| r2-t03 | What share of total gross sales came from Golden Gate Ginger? | 17.44% | 0.1744 | correct | Genie also asked whether to match the exact product name |
| r2-t04 | What are the average units per transaction for each product? | 7.01 / 6.60 / 6.86 / 6.65 / 6.54 / 6.28 | same values (unrounded) | correct | |
| r2-t05 | How many units of Tokyo Tidbits were sold at franchises in Japan? | 1179 | 1179 | correct | |
| r2-t06 | Which product had the highest gross sales at Australian franchises? | Tokyo Tidbits 1641 | Tokyo Tidbits 1641 | correct | |
| r2-t07 | How many units of Pearly Pies were sold on May 10, 2024? | 231 | 231 | correct | |
| r2-t08 | Which product had the most transactions paid with amex? | Tokyo Tidbits 204 | Tokyo Tidbits 204 | correct | |
| r2-t09 | What is the average selling price per unit across all products? | 3.00 | 3.0 | correct | |
| r2-t10 | Which product had the lowest gross sales from May 1 to May 7, 2024? | Pearly Pies 4119 | Pearly Pies 4119 | correct | |

**r2 score: 10/10 (100%).**

### r3 — Finance and Payments Analyst

Conversation `01f1ebb144431b9b84f792d3bd8ad7b3`.

| turn | question | ground truth | Genie result | grade | note |
|---|---|---|---|---|---|
| r3-t01 | What share of transactions used each payment method? | mastercard 34.32%; amex 33.18%; visa 32.49% | same shares (as fractions) with counts | correct | |
| r3-t02 | What were gross sales by payment method? | amex 22434; mastercard 22263; visa 21774 | same | correct | |
| r3-t03 | Which payment method has the highest average transaction value? | amex 20.28 | amex 20.2839 | correct | |
| r3-t04 | Which day had the highest gross sales? | 2024-05-06 4500 | 2024-05-06 4500 | correct | |
| r3-t05 | What were gross sales on May 17, 2024? | 1932 | 1932 | correct | partial day not flagged in the text |
| r3-t06 | What were total gross sales from May 1 through May 7, 2024? | 28641 | 28641 | correct | |
| r3-t07 | What were visa gross sales at US franchises? | 7185 | 7185 | correct | |
| r3-t08 | How many transactions had a quantity greater than 20 units? | 83 | no query | incorrect | Genie said the metric view has no transaction-level quantity to filter on |
| r3-t09 | What were total gross sales on weekend days (Saturday and Sunday)? | 15912 | 15912 | correct | |
| r3-t10 | What percentage of gross sales at Japanese franchises was paid with mastercard? | 33.12% | 0.3331 (33.31%) | incorrect | used `Payment Method Mix` (transaction-count share) instead of a gross-sales share |

**r3 score: 8/10 (80%).**

### r4 — Customer and Supply Insights Analyst

Conversation `01f1ebb1473f152781291ddbab1319fb`.

| turn | question | ground truth | Genie result | grade | note |
|---|---|---|---|---|---|
| r4-t01 | How many distinct customers made at least one purchase? | 300 | 300 | correct | |
| r4-t02 | What is the revenue per customer? | 221.57 | 221.57 | correct | |
| r4-t03 | Which customer continent generated the highest gross sales? | Oceania 24183 | Oceania 24183 | correct | |
| r4-t04 | On average, how many transactions does each customer make? | 11.11 | 11.11 | correct | |
| r4-t05 | How many customers made more than 15 transactions? | 30 | no query | incorrect | Genie said there is no per-customer transaction count; only `Customer Purchase Band` (11+) exists |
| r4-t06 | Break down gross sales by customer gender. | male 33273; female 33198 | same | correct | |
| r4-t07 | How many franchises have a supplier on record? | 27 | 27 | correct | |
| r4-t08 | Which supplier continent serves the most franchises? | Asia 11 | Asia 11 | correct | |
| r4-t09 | What share of transactions happened at franchises with no supplier on record? | 44.4% | 1.0 (100%) | incorrect | filtered to `Supplier Status = 'No supplier on file'` before the window share, so the denominator was the filtered set |
| r4-t10 | How many suppliers are approved? | 27 | 27 | correct | |

**r4 score: 8/10 (80%).**

## Findings (for the owner; not acted on in this session)

1. Row-level thresholds (r3-t08, `quantity > 20`) and per-customer thresholds (r4-t05, customers with more than 15 transactions) cannot be answered from the metric views: there is no transaction-quantity dimension or per-customer count. Genie declined rather than guessing.
2. "Percentage of gross sales by payment method" (r3-t10) maps to `Payment Method Mix`, which is a transaction-count share. A sales-weighted payment share measure, or a clearer measure description, would remove the ambiguity.
3. Share-of-total questions with a filter (r4-t09) computed the share inside the filtered set. A `Transactions with no supplier share` measure, or guidance to compute shares with a conditional numerator, would fix it.
4. The partial last day (2024-05-17) was not flagged in r3-t05; the number was correct.
