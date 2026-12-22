# Benchmark notes: view group A (session 10a, wave 6, build run 781914527918389)

Re-checked in build run 781914527918389 (previous checks: build runs 126033531509731 and 392865100863850). Checked 2026-12-22 on warehouse `24087b85239cacac` (read-only SELECTs), SDK `genie_ontology_modeled_knowledge_sdk` 0.2.3 (wheel from the SDK `sdk_wheels` volume).

* View group A: `mv_bakehouse_retail_sales_customer_activity` (manifest names[:n//2] of 3 views, n//2 = 1).
* `group_a.yml` holds 28 questions at `benchmark_version: 6` (owner decision 2026-12-20, expected SQL against `samples.bakehouse` source tables). Under the frozen-benchmark rule (B39), this session did not change any question text, expected SQL or split. It corrected tags only; `benchmark.frozen_changes(before, after)` returned `[]`.
* Skill source: the ontology-tuning skill did not load by its Unity Catalog id. Earlier runs read `genie-ontology-modeled-knowledge-sdk/skills/ontology-tuning/SKILL.md` from the SDK checkout in this Git folder; build run 781914527918389 wrote no new questions or tags (re-validation only), so it reused those results.

## Statement states (expected_sql)

| id | state | rows | statement_id |
|---|---|---|---|
| a-001 | SUCCEEDED | 1 | 01f1fdba-a10a-15cf-932e-c9a2666de208 |
| a-002 | SUCCEEDED | 1 | 01f1fdba-a173-1792-b0f2-9c0f70b8d24a |
| a-003 | SUCCEEDED | 1 | 01f1fdba-a1d0-1d68-8910-46f447807e50 |
| a-004 | SUCCEEDED | 1 | 01f1fdba-a220-104b-9a95-1de4f542b67c |
| a-005 | SUCCEEDED | 1 | 01f1fdba-a280-121e-af31-38526d80afdf |
| a-006 | SUCCEEDED | 3 | 01f1fdba-a2d8-1dc4-b458-337ce5c366bc |
| a-007 | SUCCEEDED | 2 | 01f1fdba-a363-116c-9ddb-32c63414c6cd |
| a-008 | SUCCEEDED | 9 | 01f1fdba-a3c3-1d77-b8d7-f6ac9bbfc75b |
| a-009 | SUCCEEDED | 10 | 01f1fdba-a418-18b0-9431-0cf4f1a2d659 |
| a-010 | SUCCEEDED | 17 | 01f1fdba-a46b-132d-a651-42c4223286c4 |
| a-011 | SUCCEEDED | 3 | 01f1fdba-a4c8-16b7-aeab-f25754c47dfa |
| a-012 | SUCCEEDED | 1 | 01f1fdba-a523-198c-ad18-345a9ff27d1d |
| a-013 | SUCCEEDED | 1 | 01f1fdba-a57b-1860-91e7-317e36efbd0d |
| a-014 | SUCCEEDED | 1 | 01f1fdba-a5d5-1d03-b168-bdf586ae8e29 |
| a-015 | SUCCEEDED | 1 | 01f1fdba-a647-12a4-8fec-b9801440de6f |
| a-016 | SUCCEEDED | 1 | 01f1fdba-a6b2-18e1-b412-f9ef2a17c143 |
| a-017 | SUCCEEDED | 1 | 01f1fdba-a704-1148-abe5-422f7468df2a |
| a-018 | SUCCEEDED | 1 | 01f1fdba-a77c-1a5c-9630-0009cfea565d |
| a-019 | SUCCEEDED | 3 | 01f1fdba-a7e1-1a59-b6a7-b5c4db6fa49f |
| a-020 | SUCCEEDED | 3 | 01f1fdba-a831-15cd-8f9e-04e9d094a83f |
| a-021 | SUCCEEDED | 5 | 01f1fdba-a88e-160e-aaff-40acf8a1824b |
| a-022 | SUCCEEDED | 49 | 01f1fdba-a8db-144c-acbd-51f5ecf5f70b |
| a-023 | SUCCEEDED | 1 | 01f1fdba-a92b-19db-86e9-55906c18e8d9 |
| a-024 | SUCCEEDED | 1 | 01f1fdba-a98f-1d7c-bb76-7f8e2963c26d |
| a-025 | SUCCEEDED | 6 | 01f1fdba-a9e8-13d9-84b8-ca724ee47fc9 |
| a-026 | SUCCEEDED | 1 | 01f1fdba-aa3e-1c3b-a056-723dbd93a517 |
| a-027 | SUCCEEDED | 19 | 01f1fdba-aa92-128c-93b0-613fe7fc215c |
| a-028 | SUCCEEDED | 4 | 01f1fdba-aae7-15c8-80d4-39e9e35d8ffa |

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

* a-001 is tagged `tile:kpi_bakehouse_retail_sales_customer_activity`; that counter widget exists in `ontology-genie-agents/dashboards/bakehouse_retail_sales.lvdash.json` and shows `active_customers`, the measure a-001 asks for (re-checked in build run 781914527918389).

## Coverage gaps (owner decision 2026-12-21, `docs/tuning/benchmark_review.md`)

The owner decided coverage is a tuning target, not a wave 6 blocker. No group A question was added, edited or removed. `benchmark.coverage` over the combined set (155 questions in group_a + group_b + cross_view, SDK 0.2.3, build run 781914527918389) still reports these group A problems, verbatim, for `docs/tuning/coverage_gaps.md` (owned by session 10c):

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
