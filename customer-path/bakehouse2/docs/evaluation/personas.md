# Report personas: bakehouse_retail_sales (session 18, wave 14)

Independent report simulation. Written from `docs/research/**`, `docs/semantics/**`, `docs/data_profiles/**` and `docs/inputs_report.md` only; no file under `docs/tuning/` and no agent instructions were read.

Slice source: plan 13 asks for the `## Persona slice list` in `docs/research/02_kpi_definitions.md` (B37). That section does not exist in this run's research doc, so the slices below are taken from the same doc's KPI table and its "Relevance to the source tables" section, plus the data profiles (assumption recorded in the status file). Source data spans 2024-05-01 to 2024-05-17 only, so the time grains are quarter `2024-Q2`, month `2024-05` and day `yyyy-MM-dd`.

| Slice type | Values used |
|---|---|
| Time grain | quarter `2024-Q2`, month `2024-05`, day `yyyy-MM-dd` |
| Geography | franchise country (`Japan`, `US`), customer country (`USA`, `Australia`), customer state, supplier continent |
| Party | customer (gender, country), franchise (store name, size), supplier (continent, ingredient) |

Each report runs as one Genie conversation on the SDK's own agent (`genie_spaces.bakehouse_retail_sales_agent`, space id in `docs/deployment/deployment_results.md`; no router, so Chat mode on the agent itself). Ground truth: `docs/evaluation/ground_truth/<report>.sql`, one statement per turn under a `-- turn: <id>` header.

## R1 Franchise Country Ops Review

Persona: APAC regional operations manager reviewing quarter performance by store country. Slices: time `2024-Q2` and day; geography franchise country; party customer gender and franchise. Basis follow-up: revenue to units (t04), revenue to transaction count (t08).

| Turn | Question |
|---|---|
| r1-t01 | What was our total gross sales revenue in 2024-Q2? |
| r1-t02 | Break that down by franchise country. |
| r1-t03 | For franchises in Japan, what was the average transaction value? |
| r1-t04 | And what were the units per transaction for those Japan franchises? |
| r1-t05 | Which 3 Japan franchises had the highest gross sales revenue? |
| r1-t06 | Split Japan franchise revenue by customer gender. |
| r1-t07 | Show daily gross sales revenue for Japan franchises in 2024-05, one row per day (yyyy-MM-dd). |
| r1-t08 | What share of Japan franchise transactions were paid with amex? |

## R2 Customer Insights

Persona: CRM analyst preparing the monthly customer review. Slices: time `2024-05`; geography customer country and state; party customer gender. Basis follow-up: revenue per customer to units per customer (t07).

| Turn | Question |
|---|---|
| r2-t01 | How many active customers did we have in 2024-05? |
| r2-t02 | Break active customers down by customer country. |
| r2-t03 | What was revenue per customer by customer country in 2024-05? |
| r2-t04 | What was the purchase frequency (transactions per customer) for female customers in the USA? |
| r2-t05 | What was the repeat purchase rate in 2024-05, meaning the share of purchasing customers with 2 or more transactions? |
| r2-t06 | Show revenue per customer by customer gender. |
| r2-t07 | Now show it on a units basis: units sold per customer by gender. |
| r2-t08 | Which US customer state had the most gross sales revenue? |

## R3 Product & Payment Mix

Persona: merchandising and payments lead. Slices: time `2024-05` and day; geography franchise country `US`; party customers from `Australia`. Basis follow-ups: revenue to units (t02), transaction count to revenue value (t05).

| Turn | Question |
|---|---|
| r3-t01 | What is the product sales mix by revenue in 2024-05? Give each product's share of gross sales revenue. |
| r3-t02 | Show units sold by product. |
| r3-t03 | At franchises located in the US, which product had the highest gross sales revenue? |
| r3-t04 | What is the payment method mix by transaction count? |
| r3-t05 | And the payment method mix by revenue value instead? |
| r3-t06 | For customers from Australia, show gross sales revenue by product. |
| r3-t07 | What is the average unit price for each product? |
| r3-t08 | Show daily gross sales revenue for Tokyo Tidbits from 2024-05-01 to 2024-05-07, one row per day (yyyy-MM-dd). |

## R4 Supplier & Store Network

Persona: franchise development manager reviewing supplier reach and store productivity. Slices: time `2024-Q2`; geography supplier continent and franchise country `US`; party supplier, franchise size and customer gender. Cross-view turns (sales plus supplier data): r4-t03, r4-t06, r4-t08. Basis follow-up: revenue to transaction count (t08).

| Turn | Question |
|---|---|
| r4-t01 | How many franchises are served by a supplier on our supplier list? |
| r4-t02 | How many franchises does each supplier continent serve? |
| r4-t03 | What was 2024-Q2 gross sales revenue for franchises by their supplier's continent? |
| r4-t04 | What was average sales per store (gross sales revenue per franchise) by franchise size in 2024-Q2? |
| r4-t05 | Same, but only for US franchises. |
| r4-t06 | Show 2024-Q2 gross sales revenue by supplier ingredient. |
| r4-t07 | How much revenue did female customers generate at XL-size franchises? |
| r4-t08 | Now count transactions instead of revenue by supplier continent. |
