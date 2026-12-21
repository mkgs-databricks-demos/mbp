# Profile: samples.bakehouse.sales_transactions

* Rows: 3333 | Size: 68624 bytes | Files: 1 | Figures: exact
* Grain: one row per sales transaction (each row names one product) | Primary key: `transactionID` (verified by pattern C: 0 duplicate groups) | Role: fact
* Update cadence: static snapshot, rebuilt by `CREATE OR REPLACE TABLE AS SELECT` (50 data commits in the last 100 history entries; rebuilds seen 2026-09-09, 2026-09-10, 2026-09-14), last write 2026-09-14 15:13:22 UTC (DESCRIBE HISTORY, maintenance commits ignored). Business dates in `dateTime` cover 2024-05-01 00:03 to 2024-05-17 11:48 (17 distinct days).
* No clustering or partition columns. No declared constraints (information_schema.table_constraints empty).

## Columns
| column | type | null_rate | distinct | uniqueness_ratio | role (key, fk, measure, dimension, date, text) | comment |
|---|---|---|---|---|---|---|
| transactionID | bigint | 0.0 | 3333 | 1.0 | key | candidate primary key, unique |
| customerID | bigint | 0.0 | 300 | 0.0900 | fk | references sales_customers.customerID |
| franchiseID | bigint | 0.0 | 48 | 0.0144 | fk | references sales_franchises.franchiseID |
| dateTime | timestamp | 0.0 | 3333 | 1.0 | date | transaction timestamp |
| product | string | 0.0 | 6 | 0.0018 | dimension | product name (coded value) |
| quantity | bigint | 0.0 | 25 | 0.0075 | measure | units sold, additive |
| unitPrice | bigint | 0.0 | 1 | 0.0003 | measure | constant 3 on every row; non-additive (average, not sum) |
| totalPrice | bigint | 0.0 | 25 | 0.0075 | measure | revenue, additive; equals quantity * unitPrice on every row (0 mismatches) |
| paymentMethod | string | 0.0 | 3 | 0.0009 | dimension | card network (coded value) |
| cardNumber | bigint | 0.0 | 3333 | 1.0 | text | sensitive (values withheld) |

## Value distributions
* `product` (6 values): Golden Gate Ginger 586 (17.58%), Tokyo Tidbits 583 (17.49%), Outback Oatmeal 561 (16.83%), Pearly Pies 550 (16.5%), Austin Almond Biscotti 530 (15.9%), Orchard Oasis 523 (15.69%).
* `paymentMethod` (3 values): mastercard 1144 (34.32%), amex 1106 (33.18%), visa 1083 (32.49%).
* `quantity`: min 1, max 60, avg 6.648, sum 22157.
* `unitPrice`: min 3, max 3 (single value).
* `totalPrice`: min 3, max 180, avg 19.943, sum 66471.
* `dateTime`: min 2024-05-01 00:03:28, max 2024-05-17 11:48:38.
* Revenue by product (sum totalPrice): Golden Gate Ginger 11595, Outback Oatmeal 11199, Austin Almond Biscotti 11148, Tokyo Tidbits 10986, Pearly Pies 10785, Orchard Oasis 10758.

## Keys and joins
| column | references | orphan_rate | verified_cardinality |
|---|---|---|---|
| customerID | samples.bakehouse.sales_customers.customerID | 0.0 | many_to_one |
| franchiseID | samples.bakehouse.sales_franchises.franchiseID | 0.0 | many_to_one |

Max rows per key on this side: 22 per customerID, 90 per franchiseID. Joining both dimensions keeps all 3333 rows.

## Coded values
* `product`: Golden Gate Ginger (586), Tokyo Tidbits (583), Outback Oatmeal (561), Pearly Pies (550), Austin Almond Biscotti (530), Orchard Oasis (523). meaning: product names; no further meaning confirmed.
* `paymentMethod`: mastercard (1144), amex (1106), visa (1083). meaning: not confirmed (values read as card networks).
* Glossary terms with `## Values from EDA` for this table: `product_mix` (`product`), `payment_method` (`paymentMethod`); both listed above.

## Lineage
upstream_tables: 0, downstream_tables: 149, entity_types: 5, last_seen: 2026-12-20 23:46:53 UTC (system.access.table_lineage, 90 days; counts only).

## Usage
queries_30d: 3625, users_30d: 55 (system.query.history, word-boundary rlike). Common filter columns (WHERE in >= 2 of a 20-shape sample): `dateTime`, `product`. Common join columns: none appeared in an `ON` clause in >= 2 sampled shapes.

## Data quality flags
* `unitPrice` is constant (3): a price dimension or average-price measure carries no variation.
* `cardNumber` is unique per row and sensitive: never expose it as a dimension.
* Short date window (17 days in May 2024): monthly or yearly trends are not meaningful.
* No nulls, no duplicate keys, no orphans.

## Materialization signals
* `hot_table`: top 1 of 4 source tables by queries_30d (3625).
* `fan_out`: reading customers or franchises through this fact (many_to_one from the one side) multiplies dimension rows; count dimension entities with `COUNT(DISTINCT ...)`.
* `filter_columns`: `product` (categorical).
* Not `large_table` (3333 rows).
