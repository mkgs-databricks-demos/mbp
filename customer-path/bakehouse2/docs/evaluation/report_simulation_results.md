# Report Simulation Results — Session 18, Wave 14

Agent space: `01f1fbd4a723131597ab3ba313b0fddd` (bakehouse_retail_sales_agent, single agent, no router).
Warehouse: `24087b85239cacac`. Source tables: `samples.bakehouse.sales_*`.
No file under `docs/tuning/` and no agent instructions were read.

## Timestamps

Ground truth was written and executed **before** any Genie conversation started.

| Phase | Start (UTC) | End (UTC) |
|---|---|---|
| GT SQL files written | 2026-12-20T05:22:28 | 2026-12-20T05:22:28 |
| GT SQL executed (32 stmts, all SUCCEEDED) | 2026-12-20T05:23:33 | 2026-12-20T05:24:07 |
| Genie conversations (4 parallel) | 2026-12-20T05:25:23 | 2026-12-20T05:28:23 |
| KPI agreement | 2026-12-20T05:27:34 | 2026-12-20T05:28:20 |

## Per-turn grades

Grading: **pass** = agent first-row values match GT within rounding; **fail** = wrong value or no result; **pass (note)** = matched named values but agent added an extra null/unknown group for unmatched supplier rows (per GT annotation, not graded against).

### R1 Franchise Country Ops Review

Conversation: `01f1fc35c1a71d2d8fc15d42e4ce0ff3` | 05:25:23–05:28:23 UTC

| Turn | Question | GT value (key col) | Agent value | Grade |
|---|---|---|---|---|
| r1-t01 | Total gross sales revenue 2024-Q2 | 66471 | 66471 | pass |
| r1-t02 | Revenue by franchise country | Japan 21591, US 20736, … | Japan 21591, US 20736, … | pass |
| r1-t03 | Avg txn value Japan franchises | 15.5667 | 15.5667 | pass |
| r1-t04 | Units per txn Japan franchises | 5.1889 | 5.1889 | pass |
| r1-t05 | Top 3 Japan franchises by revenue | Chiba Chews 1482, Osaka Ovens 1479, Aomori Appetites 1392 | same | pass |
| r1-t06 | Japan revenue by customer gender | male 10842, female 10749 | male 10842, female 10749 | pass |
| r1-t07 | Daily revenue Japan 2024-05 | 2024-05-01 1203, … | 2024-05-01 1203, … | pass |
| r1-t08 | Amex share Japan txns | 0.3482 | 0.3482 | pass |

**R1 score: 8/8 (100%)**

### R2 Customer Insights

Conversation: `01f1fc35c1ac19e99ca34af95646de59` | 05:25:23–05:28:22 UTC

| Turn | Question | GT value (key col) | Agent value | Grade |
|---|---|---|---|---|
| r2-t01 | Active customers 2024-05 | 300 | 300 | pass |
| r2-t02 | Active customers by country | AU 108, USA 99, JP 93 | AU 108, USA 99, JP 93 | pass |
| r2-t03 | Revenue per customer by country | AU 223.92, JP 223.77, USA 216.94 | AU 223.92, JP 223.77, USA 216.94 | pass |
| r2-t04 | Purchase freq female USA | 11.5962 | 11.5962 | pass |
| r2-t05 | Repeat purchase rate 2024-05 | 1.0 | (no result returned) | **fail** |
| r2-t06 | Revenue per customer by gender | male 223.31, female 219.85 | male 223.31, female 219.85 | pass |
| r2-t07 | Units per customer by gender | male 74.44, female 73.28 | male 15.41, female 14.72 | **fail** |
| r2-t08 | Top US state by revenue | PW 1503 | PW 1503 | pass |

**R2 score: 6/8 (75%)**

### R3 Product & Payment Mix

Conversation: `01f1fc35c1ab1ae19ca7d389c601c9a7` | 05:25:23–05:27:59 UTC

| Turn | Question | GT value (key col) | Agent value | Grade |
|---|---|---|---|---|
| r3-t01 | Product revenue mix 2024-05 | GGG 11595 (17.4%), … | GGG 11595 (17.4%), … | pass |
| r3-t02 | Units sold by product | GGG 3865, … | GGG 3865, … | pass |
| r3-t03 | Top product at US franchises | Tokyo Tidbits 3840 | Tokyo Tidbits 3840 | pass |
| r3-t04 | Payment mix by txn count | mc 1144 (34.3%), amex 1106 (33.2%), visa 1083 (32.5%) | same | pass |
| r3-t05 | Payment mix by revenue | amex 22434 (33.8%), mc 22263 (33.5%), visa 21774 (32.8%) | same | pass |
| r3-t06 | Australian customer revenue by product | AAB 4545, OO 4191, … | (no result returned) | **fail** |
| r3-t07 | Avg unit price by product | all 3.0 | all 3.0 | pass |
| r3-t08 | Daily Tokyo Tidbits 05-01 to 05-07 | 705, 792, 753, 540, 648, 807, 948 | same | pass |

**R3 score: 7/8 (87.5%)**

### R4 Supplier & Store Network

Conversation: `01f1fc35c1ad195fa19cab74f91f3cf7` | 05:25:23–05:28:03 UTC

| Turn | Question | GT value (key col) | Agent value | Grade |
|---|---|---|---|---|
| r4-t01 | Franchises served by supplier | 27 | 27 | pass |
| r4-t02 | Franchises by supplier continent | Asia 11, Europe 5, … | Asia 11, Europe 5, … +null 0 | pass (note) |
| r4-t03 | Revenue by supplier continent Q2 (cross-view) | Asia 11877, Europe 7296, … | Asia 11877, Europe 7296, … +null 33537 | pass (note) |
| r4-t04 | Sales per store by franchise size Q2 | XL 1998.3, S 1511.1, … | XL 1998.3, S 1511.1, … | pass |
| r4-t05 | Sales per store US only | XL 1658, M 1371, S 1362, … | same | pass |
| r4-t06 | Revenue by supplier ingredient Q2 (cross-view) | cacao 2790, cocoa butter 2514, … | same | pass |
| r4-t07 | Female customer revenue at XL franchises | 10119 | 10119 | pass |
| r4-t08 | Txn count by supplier continent Q2 (cross-view) | Asia 722, Europe 371, … | same | pass |

**R4 score: 8/8 (100%)**

## Per-report and overall scores

| Report | Turns | Passed | Score |
|---|---|---|---|
| R1 Franchise Country Ops | 8 | 8 | 100.0% |
| R2 Customer Insights | 8 | 6 | 75.0% |
| R3 Product & Payment Mix | 8 | 7 | 87.5% |
| R4 Supplier & Store Network | 8 | 8 | 100.0% |
| **Overall** | **32** | **29** | **90.6%** |

Target: 80%. **Result: 90.6% (recorded, not gated).**

### Cross-view turns

Turns whose ground truth requires joining across 2+ metric views (sales + supplier coverage):

| Turn | Report | Grade |
|---|---|---|
| r4-t03 | R4 | pass (note) |
| r4-t06 | R4 | pass |
| r4-t08 | R4 | pass |

**Cross-view score: 3/3 (100%)**

## KPI agreement

Run via `benchmark.kpi_agreement` (B28) on the dev dashboard (`01f1fbd4a70d1adb8d3b06c3c698f213`), asking the SDK's own agent (not the dashboard's auto-created Genie space).

| KPI tile | Dashboard SQL value | Agent answer | Match |
|---|---|---|---|
| Active Customers | 300 | 300 | yes |
| Gross Sales Revenue | 66471 | 66471 | yes |
| Franchise Count | 48 | 48 | yes |

**KPI agreement rate: 3/3 = 100%.** Target 95%. **Recorded, not gated.**

Questions file: `docs/evaluation/kpi_questions.yml` (3 questions tagged `tile:<widget name>`).

## Failure themes and likely fix layer

| Turn | Theme | Description | Fix layer |
|---|---|---|---|
| r2-t05 | Complex derived metric — no result | Repeat purchase rate requires a CTE (count txns per customer, then aggregate). Agent returned no query result, likely unable to express the metric from existing metric views. | **metric view** — add a `Repeat Purchase Rate` measure or a pre-computed dimension for repeat-buyer flag. |
| r2-t07 | Wrong denominator — units per customer | Agent returned ~15 instead of ~74. Likely computed units per transaction (SUM(quantity)/COUNT(DISTINCT transactionID)) instead of units per customer (SUM(quantity)/COUNT(DISTINCT customerID)). | **metric view** — add an explicit `Units per Customer` measure with the correct denominator, or **glossary** — clarify that "per customer" means dividing by distinct customers, not transactions. |
| r3-t06 | Cross-entity filter — no result | "For customers from Australia, show revenue by product" requires filtering on customer country while grouping by product. Agent returned no result. | **metric view** — ensure `customer_country` is exposed as a dimension on the sales metric view so the agent can filter on it, or **agent instructions** — add a hint for customer-country filtered product breakdowns. |

**Fix priority order:** metric view → glossary → agent instructions.

## Assumptions

1. `docs/research/02_kpi_definitions.md` has no `## Persona slice list` section (B37). Slices were derived from the KPI table in the same doc and the data profiles.
2. Supplier join turns (r4-t02, r4-t03): ground truth uses INNER JOIN (only 27 matched franchises). Agent includes a null/unknown group for the 21 unmatched franchises; named-continent values match so these are graded pass with a note.
3. All data spans 2024-05-01 to 2024-05-17 only. Quarter references (2024-Q2) use the full quarter boundaries in SQL, returning the same data.
