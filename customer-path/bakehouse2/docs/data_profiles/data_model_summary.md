# Data Model Summary — bakehouse_retail_sales

## Tables

| table | rows | grain | primary_key | role | profile |
|---|---|---|---|---|---|
| samples.bakehouse.sales_transactions | 3,333 | one row per transaction | transactionID | fact | [sales_transactions](sales_transactions.md) |
| samples.bakehouse.sales_customers | 300 | one row per customer | customerID | dimension | [sales_customers](sales_customers.md) |
| samples.bakehouse.sales_franchises | 48 | one row per franchise | franchiseID | dimension | [sales_franchises](sales_franchises.md) |
| samples.bakehouse.sales_suppliers | 27 | one row per supplier | supplierID | dimension | [sales_suppliers](sales_suppliers.md) |

## Entity-relationship diagram

```mermaid
erDiagram
  SALES_CUSTOMERS ||--o{ SALES_TRANSACTIONS : "customerID = customerID"
  SALES_FRANCHISES ||--o{ SALES_TRANSACTIONS : "franchiseID = franchiseID"
  SALES_SUPPLIERS ||--o| SALES_FRANCHISES : "supplierID = supplierID (43.75% orphans)"
```

## Joins

| left | right | keys | verified_cardinality | orphan_rate | query_used |
|---|---|---|---|---|---|
| samples.bakehouse.sales_transactions | samples.bakehouse.sales_customers | customerID = customerID | many_to_one | 0.0 (orphan), 0.0 (unreferenced) | WITH l AS (SELECT customerID AS k, count(*) AS n FROM samples.bakehouse.sales_transactions GROUP BY customerID), r AS (SELECT customerID AS k, count(*) AS n FROM samples.bakehouse.sales_customers GROUP BY customerID) SELECT max(l.n) AS max_left_rows_per_key, max(r.n) AS max_right_rows_per_key, count(*) AS matched_keys FROM l JOIN r ON l.k = r.k |
| samples.bakehouse.sales_transactions | samples.bakehouse.sales_franchises | franchiseID = franchiseID | many_to_one | 0.0 (orphan), 0.0 (unreferenced) | WITH l AS (SELECT franchiseID AS k, count(*) AS n FROM samples.bakehouse.sales_transactions GROUP BY franchiseID), r AS (SELECT franchiseID AS k, count(*) AS n FROM samples.bakehouse.sales_franchises GROUP BY franchiseID) SELECT max(l.n) AS max_left_rows_per_key, max(r.n) AS max_right_rows_per_key, count(*) AS matched_keys FROM l JOIN r ON l.k = r.k |
| samples.bakehouse.sales_franchises | samples.bakehouse.sales_suppliers | supplierID = supplierID | one_to_one | 0.4375 (orphan: 21/48 franchises), 0.0 (unreferenced) | WITH l AS (SELECT supplierID AS k, count(*) AS n FROM samples.bakehouse.sales_franchises GROUP BY supplierID), r AS (SELECT supplierID AS k, count(*) AS n FROM samples.bakehouse.sales_suppliers GROUP BY supplierID) SELECT max(l.n) AS max_left_rows_per_key, max(r.n) AS max_right_rows_per_key, count(*) AS matched_keys FROM l JOIN r ON l.k = r.k |

## Relationship candidates

| left | right | keys | uniqueness evidence | conformed dimension |
|---|---|---|---|---|
| sales_transactions | sales_customers | customerID = customerID | customerID is unique in sales_customers (300 distinct = 300 rows; pattern C: 0 duplicates) | customer geography (country, continent, gender) |
| sales_transactions | sales_franchises | franchiseID = franchiseID | franchiseID is unique in sales_franchises (48 distinct = 48 rows; pattern C: 0 duplicates) | franchise geography (country, city, size) |
| sales_franchises | sales_suppliers | supplierID = supplierID | supplierID is unique in both tables (48 distinct in franchises, 27 distinct in suppliers; pattern C: 0 duplicates each). One-to-one among 27 matched keys. | supplier attributes (ingredient, continent, size). Note: 43.75% of franchises have no matching supplier — LEFT JOIN required. |

## Cross-table notes

* **Star schema**: `sales_transactions` is the central fact table with two outgoing many-to-one joins to `sales_customers` and `sales_franchises`. `sales_suppliers` is a secondary dimension reachable through `sales_franchises`.
* **Country code mismatch**: `sales_customers.country` uses full names ("USA", "Australia", "Japan") while `sales_franchises.country` uses mixed codes ("US", "Japan", "Australia" plus European names). These are not directly joinable as a conformed dimension without mapping.
* **All customers are multi-franchise**: every customer (300/300) transacted at more than one franchise.
* **Date range**: transactions span 17 days (2024-05-01 to 2024-05-17). No date dimension table; `dateTime` on the fact is the only temporal column.
* **Uniform pricing**: `unitPrice` is constant at 3 across all products and transactions. Revenue analysis depends on `quantity` (and `totalPrice = quantity × 3`).
* **Redundant geography**: `sales_customers.country` and `sales_customers.continent` are 1:1 redundant.

## Materialization candidates

| table_or_join | signals | suggested dimensions | note |
|---|---|---|---|
| sales_transactions | hot_table | product, paymentMethod, dateTime | highest queries_30d (3,314); small table, so materialization is for pre-aggregation convenience, not performance |

## Data quality flags

| table | column | issue | impact on metric views |
|---|---|---|---|
| sales_franchises | supplierID | 43.75% orphan rate (21/48 franchises have no matching supplier) | Joins to sales_suppliers must use LEFT JOIN or accept row loss |
| sales_transactions | unitPrice | constant (3) | measures on unitPrice alone are uninformative; use totalPrice or quantity |
| sales_suppliers | approved | constant ('Y') | no dimension value; omit from metric views |
| sales_customers | country / continent | 1:1 redundant | use one, not both |
| sales_customers | 7 columns | sensitive PII (names, email, phone, address, city, postal) | exclude from metric view dimensions |

## Not available

All system table checks succeeded (lineage and usage available for all 4 tables). No declared constraints found in `information_schema.table_constraints` for any table.
