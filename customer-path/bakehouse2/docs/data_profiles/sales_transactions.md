# Profile: samples.bakehouse.sales_transactions

* Rows: 3,333 | Size: 68,624 bytes | Files: 1 | Figures: exact
* Grain: one row per transaction | Primary key: `transactionID` (verified by pattern C: 0 duplicates) | Role: fact
* Update cadence: static, last data write 2026-09-14 (DESCRIBE HISTORY: 50 data commits, all `CREATE OR REPLACE TABLE AS SELECT`)

## Columns

| column | type | null_rate | distinct | uniqueness_ratio | role | comment |
|---|---|---|---|---|---|---|
| transactionID | bigint | 0.0 | 3,333 | 1.0 | key (PK) | |
| customerID | bigint | 0.0 | 300 | 0.09 | fk → sales_customers | |
| franchiseID | bigint | 0.0 | 48 | 0.014 | fk → sales_franchises | |
| dateTime | timestamp | 0.0 | 3,333 | 1.0 | date | |
| product | string | 0.0 | 6 | 0.002 | dimension | |
| quantity | bigint | 0.0 | 25 | 0.008 | measure | |
| unitPrice | bigint | 0.0 | 1 | 0.0003 | measure | constant value 3 |
| totalPrice | bigint | 0.0 | 25 | 0.008 | measure | = quantity × unitPrice (verified: 0 mismatches) |
| paymentMethod | string | 0.0 | 3 | 0.0009 | dimension | |
| cardNumber | bigint | 0.0 | 3,333 | 1.0 | dimension | unique per transaction |

## Value distributions

**product** (6 values):
| value | n | pct |
|---|---|---|
| Golden Gate Ginger | 586 | 17.58 |
| Tokyo Tidbits | 583 | 17.49 |
| Outback Oatmeal | 561 | 16.83 |
| Pearly Pies | 550 | 16.50 |
| Austin Almond Biscotti | 530 | 15.90 |
| Orchard Oasis | 523 | 15.69 |

**paymentMethod** (3 values):
| value | n | pct |
|---|---|---|
| mastercard | 1,144 | 34.32 |
| amex | 1,106 | 33.18 |
| visa | 1,083 | 32.49 |

**quantity**: min 1, max 60, avg 6.65

**unitPrice**: constant 3

**totalPrice**: min 3, max 180, avg 19.94

**dateTime**: min 2024-05-01, max 2024-05-17 (17 days)

## Keys and joins

| column | references | orphan_rate | verified_cardinality |
|---|---|---|---|
| customerID | sales_customers.customerID | 0.0 | many_to_one |
| franchiseID | sales_franchises.franchiseID | 0.0 | many_to_one |

## Coded values

No glossary terms with `values_from_eda` apply (session 02 running in parallel; docs/semantics/ empty).

## Lineage

upstream_tables: 0, downstream_tables: 153, entity_types: 5, last_seen: 2026-12-19 (counts only)

## Usage

queries_30d: 3,314, users_30d: 60, distinct_shapes: 733. Common join/filter columns: `customerID` (JOIN to customers), `franchiseID` (JOIN to franchises), `product`, `paymentMethod`, `dateTime` (WHERE filters observed in data model).

## Data quality flags

* `unitPrice` is constant (3) across all 3,333 rows — every product has the same unit price. Measures derived from `unitPrice` alone are uninformative.
* `cardNumber` is unique per transaction (uniqueness_ratio 1.0) — acts as an alternate key, not a reusable payment identifier.

## Materialization signals

* `hot_table`: highest queries_30d among the 4 source tables (3,314).
