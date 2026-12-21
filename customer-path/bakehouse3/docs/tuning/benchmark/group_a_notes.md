# Benchmark notes: view group A (session 10a, wave 6, build run 126033531509731)

Re-checked in build run 126033531509731 (previous check: build run 392865100863850). Checked 2026-12-21 on warehouse `24087b85239cacac` (read-only SELECTs), SDK `genie_ontology_modeled_knowledge_sdk` 0.2.3 (wheel from the SDK `sdk_wheels` volume).

* View group A: `mv_bakehouse_retail_sales_customer_activity` (manifest names[:n//2] of 3 views, n//2 = 1).
* `group_a.yml` holds 28 questions at `benchmark_version: 6` (owner decision 2026-12-20, expected SQL against `samples.bakehouse` source tables). Under the frozen-benchmark rule (B39), this session did not change any question text, expected SQL or split. It corrected tags only; `benchmark.frozen_changes(before, after)` returned `[]`.
* Skill source: the ontology-tuning skill did not load by its Unity Catalog id, so this session read `genie-ontology-modeled-knowledge-sdk/skills/ontology-tuning/SKILL.md` from the SDK checkout in this Git folder.

## Statement states (expected_sql)

| id | state | rows | statement_id |
|---|---|---|---|
| a-001 | SUCCEEDED | 1 | 01f1fd88-f12c-1f61-b271-daa8e8faf257 |
| a-002 | SUCCEEDED | 1 | 01f1fd88-f3b9-16d6-a37e-027fdc291d65 |
| a-003 | SUCCEEDED | 1 | 01f1fd88-f431-17ee-971c-2200d3d67e3a |
| a-004 | SUCCEEDED | 1 | 01f1fd88-f487-103d-8f36-690b6533a1e7 |
| a-005 | SUCCEEDED | 1 | 01f1fd88-f4e8-1bb7-96d9-fa09f199717f |
| a-006 | SUCCEEDED | 3 | 01f1fd88-f54b-1128-9db4-9d70b3f830d2 |
| a-007 | SUCCEEDED | 2 | 01f1fd88-f601-12e8-9c8b-8013c59d6b2f |
| a-008 | SUCCEEDED | 9 | 01f1fd88-f667-14a8-9fc8-c84070bd66e0 |
| a-009 | SUCCEEDED | 10 | 01f1fd88-f6d2-17e7-baf6-35a19ce0855f |
| a-010 | SUCCEEDED | 17 | 01f1fd88-f72e-1201-8e11-646b7bed4326 |
| a-011 | SUCCEEDED | 3 | 01f1fd88-f787-1a04-8ed4-a08412085588 |
| a-012 | SUCCEEDED | 1 | 01f1fd88-f7e5-1140-8a87-264934a7e60d |
| a-013 | SUCCEEDED | 1 | 01f1fd88-f865-1874-9317-21a4203f761f |
| a-014 | SUCCEEDED | 1 | 01f1fd88-f8b6-1fdf-9781-ef9f71300a0e |
| a-015 | SUCCEEDED | 1 | 01f1fd88-f913-10a3-b8d4-afbe009a9ea8 |
| a-016 | SUCCEEDED | 1 | 01f1fd88-f979-1475-83a2-738b67214a34 |
| a-017 | SUCCEEDED | 1 | 01f1fd88-f9d3-1d22-8df7-b149165e71d6 |
| a-018 | SUCCEEDED | 1 | 01f1fd88-fa32-1319-a527-98ec1565035d |
| a-019 | SUCCEEDED | 3 | 01f1fd88-fa89-1e21-9980-0b36d5995d0f |
| a-020 | SUCCEEDED | 3 | 01f1fd88-fae0-1f12-b8f2-f42929fbfd00 |
| a-021 | SUCCEEDED | 5 | 01f1fd88-fb47-1e18-b84e-513fc972f7a6 |
| a-022 | SUCCEEDED | 49 | 01f1fd88-fbac-1827-b5c6-4c832493353e |
| a-023 | SUCCEEDED | 1 | 01f1fd88-fc10-1ea4-8a8c-0fcdfd6b89c5 |
| a-024 | SUCCEEDED | 1 | 01f1fd88-fc6f-1586-8665-55c65e8a309b |
| a-025 | SUCCEEDED | 6 | 01f1fd88-fccb-15e1-9094-c669d93c32cf |
| a-026 | SUCCEEDED | 1 | 01f1fd88-fd25-1b12-be4a-5cfb8ba8a342 |
| a-027 | SUCCEEDED | 19 | 01f1fd88-fd80-14a1-97d8-4bb3cd3118e8 |
| a-028 | SUCCEEDED | 4 | 01f1fd88-fe48-1f0e-abee-a749aa716d75 |

## Tag corrections (tags are not frozen edits)

The version 6 tags were written against another child's views. This run's `customer_activity` view uses other names:

* a-003, a-018, a-022: `measure:Customer Transaction Count` -> `measure:Customer Transactions` (same expression, `COUNT(DISTINCT source.transactionID)`).
* a-007, a-017, a-025: `dimension:Customer Gender` -> free label `unmodeled:customer_gender` (gender is not exposed by this view: owner decision pending, see the view header).
* a-011: `dimension:Transaction Week` -> `unmodeled:transaction_week` (no week dimension in this view).
* a-027: `dimension:...Franchise Size` -> `unmodeled:franchise_size` (no franchise size dimension in this view).

The agent cannot answer the `unmodeled:*` questions from this view as it stands. They are candidates for `benchmark_defect` or for view additions (MV-first) in tuning.

## Coverage (`benchmark.coverage` on group_a.yml + the customer_activity YAML)

* 28 questions, all on `mv_bakehouse_retail_sales_customer_activity` (>= 12 per view: pass).
* Measures: Active Customers 14, Customer Transactions 3, Customer Revenue 5, Purchase Frequency 5, Revenue per Customer 5, **Repeat Customers 0, Repeat Customer Rate 0**.
* Dimensions never asked about: **Transaction ID, Customer ID, Customer Continent, Transaction Year**.
* Type mix: breakdown 6, edge 3, filter 5, ratio 2, simple 3, synonym 4, time 5.
* Set-level problems in the file-only report (total < 100, cross-view share, `cross_view` type) are expected: the gate checks the combined set.
* No unknown measure or dimension names remain in group A.

## KPI tile

* a-001 is tagged `tile:kpi_bakehouse_retail_sales_customer_activity`; that counter widget exists in `ontology-genie-agents/dashboards/bakehouse_retail_sales.lvdash.json` and shows `active_customers`, the measure a-001 asks for (checked in build run 126033531509731).

## Coverage gaps (owner decision 2026-12-21, `docs/tuning/benchmark_review.md`)

The owner decided coverage is a tuning target, not a wave 6 blocker. No group A question was added, edited or removed. `benchmark.coverage` over the combined set (163 questions, SDK 0.2.3) still reports these group A problems, verbatim, for `docs/tuning/coverage_gaps.md` (owned by session 10c):

* `metric view mv_bakehouse_retail_sales_customer_activity: measures never asked about: Repeat Customers, Repeat Customer Rate`
* `metric view mv_bakehouse_retail_sales_customer_activity: dimensions never asked about: Transaction ID, Customer ID, Customer Continent, Transaction Year`

The version 7 questions from session 10b do not close these lines: `Customer Continent` is still reported on `customer_activity` (10b asked it on another view).

## Candidate questions for tuning (not part of the benchmark)

Tuning may add questions only for gaps listed in `coverage_gaps.md`, under the next `benchmark_version` with a `version_reason` naming the gap (owner coverage rule). These candidates cover the group A gaps. Their SQL ran read-only and SUCCEEDED on 2026-12-21 (build run 392865100863850). They are inputs for that step and are not in `group_a.yml`:

| proposed id | question | tags | state | statement_id |
|---|---|---|---|---|
| a-029 | How many of our customers have come back to buy more than once? | type:simple, measure:Repeat Customers | SUCCEEDED (300) | 01f1fd3f-9c34-1f7c-9d48-3531dc6d61e3 |
| a-030 | What share of customers are repeat buyers on each continent? | type:ratio, measure:Repeat Customer Rate, dimension:Customer Continent | SUCCEEDED (3 rows) | 01f1fd3f-9c9a-14f2-abb9-945ce63dde72 |
| a-031 | How many customers bought and how many transactions did they make each year? | type:time, measure:Active Customers, measure:Customer Transactions, dimension:Transaction Year | SUCCEEDED (1 row) | 01f1fd3f-9d12-1665-b3df-3ec8b72e11d9 |
| a-032 | Who are our 5 biggest-spending customers (by customer id)? | type:breakdown, measure:Customer Revenue, dimension:Customer ID | SUCCEEDED (5 rows) | 01f1fd3f-9d7e-156f-9a14-fa16eec67708 |
| a-033 | Which single transaction had the highest value? | type:edge, measure:Customer Revenue, dimension:Transaction ID | SUCCEEDED (1 row) | 01f1fd3f-9dfa-15cd-a2df-72fa9298039b |

SQL (source-table style, matching version 6):

* a-029: `SELECT COUNT(*) AS repeat_customers FROM (SELECT source.customerID FROM samples.bakehouse.sales_transactions AS source GROUP BY source.customerID HAVING COUNT(DISTINCT source.transactionID) > 1)`
* a-030: `SELECT customer.continent AS \`Customer Continent\`, SUM(r.is_repeat) / COUNT(*) AS repeat_customer_rate FROM (SELECT source.customerID, IF(COUNT(DISTINCT source.transactionID) > 1, 1, 0) AS is_repeat FROM samples.bakehouse.sales_transactions AS source GROUP BY source.customerID) AS r LEFT JOIN samples.bakehouse.sales_customers AS customer ON r.customerID = customer.customerID GROUP BY ALL ORDER BY repeat_customer_rate DESC, customer.continent`
* a-031: `SELECT YEAR(source.dateTime) AS \`Transaction Year\`, COUNT(DISTINCT source.customerID) AS active_customers, COUNT(DISTINCT source.transactionID) AS customer_transactions FROM samples.bakehouse.sales_transactions AS source GROUP BY ALL ORDER BY YEAR(source.dateTime)`
* a-032: `SELECT source.customerID AS \`Customer ID\`, SUM(source.totalPrice) AS customer_revenue FROM samples.bakehouse.sales_transactions AS source GROUP BY ALL ORDER BY customer_revenue DESC, source.customerID LIMIT 5`
* a-033: `SELECT source.transactionID AS \`Transaction ID\`, SUM(source.totalPrice) AS customer_revenue FROM samples.bakehouse.sales_transactions AS source GROUP BY ALL ORDER BY customer_revenue DESC, source.transactionID LIMIT 1`

Data note: every one of the 300 active customers has more than one transaction (repeat rate 1.0 on every continent), so Repeat Customer Rate never varies in this data window (2024-05-01 to 2024-05-17).
