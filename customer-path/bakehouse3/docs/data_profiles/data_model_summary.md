# Data Model Summary — bakehouse_retail_sales

Written by build session 04 (wave 1) from read-only SQL on the 4 source tables in `docs/inputs_report.md`. All figures exact (every table <= 10M rows). Skill source: `ontology-deep-eda` read from the SDK checkout (`genie-ontology-modeled-knowledge-sdk/skills/ontology-deep-eda/SKILL.md`), because the Unity Catalog id did not load in this session.

## Tables
| table | rows | grain | primary_key | role | profile |
|---|---|---|---|---|---|
| samples.bakehouse.sales_transactions | 3333 | one row per sales transaction | transactionID | fact | [sales_transactions](sales_transactions.md) |
| samples.bakehouse.sales_customers | 300 | one row per customer | customerID | dimension | [sales_customers](sales_customers.md) |
| samples.bakehouse.sales_franchises | 48 | one row per franchise store | franchiseID | dimension | [sales_franchises](sales_franchises.md) |
| samples.bakehouse.sales_suppliers | 27 | one row per supplier | supplierID | dimension | [sales_suppliers](sales_suppliers.md) |

Star schema: `sales_transactions` is the fact (additive `quantity`, `totalPrice`; two outgoing many-to-one joins). `sales_suppliers` is a snowflake branch reached through `sales_franchises`.

## Entity-relationship diagram
```mermaid
erDiagram
  SALES_CUSTOMERS ||--o{ SALES_TRANSACTIONS : "customerID = customerID"
  SALES_FRANCHISES ||--o{ SALES_TRANSACTIONS : "franchiseID = franchiseID"
  SALES_SUPPLIERS |o--o| SALES_FRANCHISES : "supplierID = supplierID"
```

## Joins
| left | right | keys | verified_cardinality | orphan_rate | query_used |
|---|---|---|---|---|---|
| samples.bakehouse.sales_transactions | samples.bakehouse.sales_customers | customerID = customerID | many_to_one | 0.0 | WITH l AS (SELECT customerID AS k, count(*) AS n FROM samples.bakehouse.sales_transactions GROUP BY customerID), r AS (SELECT customerID AS k, count(*) AS n FROM samples.bakehouse.sales_customers GROUP BY customerID) SELECT max(l.n) AS max_left_rows_per_key, max(r.n) AS max_right_rows_per_key, count(*) AS matched_keys FROM l JOIN r ON l.k = r.k |
| samples.bakehouse.sales_transactions | samples.bakehouse.sales_franchises | franchiseID = franchiseID | many_to_one | 0.0 | WITH l AS (SELECT franchiseID AS k, count(*) AS n FROM samples.bakehouse.sales_transactions GROUP BY franchiseID), r AS (SELECT franchiseID AS k, count(*) AS n FROM samples.bakehouse.sales_franchises GROUP BY franchiseID) SELECT max(l.n) AS max_left_rows_per_key, max(r.n) AS max_right_rows_per_key, count(*) AS matched_keys FROM l JOIN r ON l.k = r.k |
| samples.bakehouse.sales_franchises | samples.bakehouse.sales_suppliers | supplierID = supplierID | one_to_one | 0.4375 | WITH l AS (SELECT supplierID AS k, count(*) AS n FROM samples.bakehouse.sales_franchises GROUP BY supplierID), r AS (SELECT supplierID AS k, count(*) AS n FROM samples.bakehouse.sales_suppliers GROUP BY supplierID) SELECT max(l.n) AS max_left_rows_per_key, max(r.n) AS max_right_rows_per_key, count(*) AS matched_keys FROM l JOIN r ON l.k = r.k |

Evidence (pattern G / D / D2 results):

| join | max_left_rows_per_key | max_right_rows_per_key | matched_keys | orphan rows (D) | unreferenced right keys (D2) |
|---|---|---|---|---|---|
| transactions -> customers | 22 | 1 | 300 | 0 of 3333 | 0 of 300 (0.0) |
| transactions -> franchises | 90 | 1 | 48 | 0 of 3333 | 0 of 48 (0.0) |
| franchises -> suppliers | 1 | 1 | 27 | 21 of 48 (0.4375) | 0 of 27 (0.0) |

Transactions joined to customers and franchises keep all 3333 rows (inner join count 3333).

## Relationship candidates
| table | key | uniqueness evidence | referenced by | note |
|---|---|---|---|---|
| samples.bakehouse.sales_customers | customerID | pattern C: 0 duplicate groups; count(DISTINCT) 300 = 300 rows | sales_transactions.customerID (many_to_one, orphan 0.0) | safe for `rely.at_most_one_match` |
| samples.bakehouse.sales_franchises | franchiseID | pattern C: 0 duplicate groups; count(DISTINCT) 48 = 48 rows | sales_transactions.franchiseID (many_to_one, orphan 0.0) | safe for `rely.at_most_one_match` |
| samples.bakehouse.sales_suppliers | supplierID | pattern C: 0 duplicate groups; count(DISTINCT) 27 = 27 rows | sales_franchises.supplierID (one_to_one, orphan 0.4375) | unique right key; join must be LEFT (21 franchises unmatched) |
| samples.bakehouse.sales_transactions | transactionID | pattern C: 0 duplicate groups; count(DISTINCT) 3333 = 3333 rows | none | fact grain key |

Conformed dimensions note: `country` is not conformed across tables (sales_customers uses `USA`, sales_franchises uses `US`; customers span 3 countries, franchises 9). `continent` appears in sales_customers and sales_suppliers with different value sets; `city` appears in three tables (sensitive in sales_customers). None of these is a join key; treat them as table-local dimensions unless a mapping is added.

## Materialization candidates
| table_or_join | signals | suggested dimensions | note |
|---|---|---|---|
| samples.bakehouse.sales_transactions | hot_table, filter_columns | product | top 1 of 4 by queries_30d (3625); small table (3333 rows), materialization optional |
| sales_transactions -> sales_customers / sales_franchises | fan_out (when read from the dimension side) | n/a | count customers or franchises with COUNT(DISTINCT key) in fact-based views |

`multi_join` not evaluated: `docs/research/02_kpi_definitions.md` did not exist yet (session 02 runs in parallel). No `large_table` (all tables <= 3333 rows).

## Data quality flags
| table | column | issue | impact on metric views |
|---|---|---|---|
| sales_franchises | supplierID | 21 of 48 franchises (0.4375) reference a supplier id missing from sales_suppliers | LEFT join suppliers; supplier dimensions are null for those franchises |
| sales_transactions | unitPrice | constant 3 on every row | average price carries no variation; revenue = totalPrice (= quantity * unitPrice, 0 mismatches) |
| sales_transactions | dateTime | 17 days only (2024-05-01 to 2024-05-17) | day and hour grains are meaningful; month/year trends are not |
| sales_transactions | cardNumber | sensitive, unique per row | exclude from dimensions |
| sales_customers | state | mixed full names and abbreviations (e.g. `MS` and `Mississippi`) | normalize before use as a dimension |
| sales_customers / sales_franchises | country | `USA` vs `US` | do not conform without a mapping |
| sales_customers | first_name, last_name, email_address, phone_number, address, city, postal_zip_code | sensitive | exclude from dimensions |
| sales_franchises | name | not unique (46 distinct across 48 rows) | group by franchiseID |
| sales_suppliers | approved | single value `Y` | filter has no effect |

## Not available
* Declared constraints: none on any table (`samples.information_schema.table_constraints` returned no rows); joins come from name matching and the domain context.
* Lineage and usage: available (system.access.table_lineage, system.query.history); counts only in the profiles.
* Glossary `## Values from EDA`: 5 terms list columns (`approved_supplier`: approved, `franchise_size`: size, `ingredient`: ingredient, `payment_method`: paymentMethod, `product_mix`: product); each column appears in its table profile's `## Coded values` section.
