# Profile: samples.bakehouse.sales_franchises

* Rows: 48 | Size: 5,472 bytes | Files: 1 | Figures: exact
* Grain: one row per franchise | Primary key: `franchiseID` (verified by pattern C: 0 duplicates) | Role: dimension
* Update cadence: static, last data write 2026-09-14 (DESCRIBE HISTORY: 50 data commits, all `CREATE OR REPLACE TABLE AS SELECT`)

## Columns

| column | type | null_rate | distinct | uniqueness_ratio | role | comment |
|---|---|---|---|---|---|---|
| franchiseID | bigint | 0.0 | 48 | 1.0 | key (PK) | |
| name | string | 0.0 | 46 | 0.958 | dimension | reference label (< 100 distinct, avg len 14.4 ≤ 25) |
| city | string | 0.0 | 47 | 0.979 | dimension | reference label (< 100 distinct, avg len 7.5 ≤ 25) |
| district | string | 0.0 | 48 | 1.0 | dimension | |
| zipcode | string | 0.0 | 48 | 1.0 | dimension | |
| country | string | 0.0 | 9 | 0.188 | dimension | |
| size | string | 0.0 | 5 | 0.104 | dimension | |
| longitude | double | 0.0 | 48 | 1.0 | dimension | |
| latitude | double | 0.0 | 48 | 1.0 | dimension | |
| supplierID | bigint | 0.0 | 48 | 1.0 | fk → sales_suppliers | 43.75% orphan rate |

## Value distributions

**country** (9 values):
| value | n | pct |
|---|---|---|
| Japan | 20 | 41.67 |
| US | 16 | 33.33 |
| Australia | 6 | 12.50 |
| France | 1 | 2.08 |
| Germany | 1 | 2.08 |
| Netherlands | 1 | 2.08 |
| Italy | 1 | 2.08 |
| Canada | 1 | 2.08 |
| Sweden | 1 | 2.08 |

**size** (5 values):
| value | n | pct |
|---|---|---|
| S | 10 | 20.83 |
| M | 10 | 20.83 |
| XL | 10 | 20.83 |
| L | 9 | 18.75 |
| XXL | 9 | 18.75 |

**name** (46 distinct in 48 rows): 2 names are shared by 2 franchises each.

**longitude**: min −157.86, max 153.43

**latitude**: min −37.80, max 59.31

## Keys and joins

| column | references | orphan_rate | verified_cardinality |
|---|---|---|---|
| franchiseID | sales_transactions.franchiseID (reverse) | 0.0 (unreferenced_rate) | many_to_one (transactions → franchises) |
| supplierID | sales_suppliers.supplierID | 0.4375 (21/48 orphans) | one_to_one (among 27 matched keys) |

## Coded values

No glossary terms with `values_from_eda` apply (session 02 running in parallel; docs/semantics/ empty).

## Lineage

upstream_tables: 0, downstream_tables: 154, entity_types: 5, last_seen: 2026-12-19 (counts only)

## Usage

queries_30d: 2,595, users_30d: 54, distinct_shapes: 545. Common join/filter columns: `franchiseID` (JOIN to transactions), `supplierID` (JOIN to suppliers), `country`, `size` (WHERE filters observed in data model).

## Data quality flags

* `supplierID` FK: 43.75% orphan rate — 21 of 48 franchises reference a `supplierID` that does not exist in `sales_suppliers`. All 27 suppliers are referenced by at least one franchise (unreferenced_rate 0.0). Metric views joining franchises → suppliers will lose 21 franchise rows unless using LEFT JOIN.
* `name` has 46 distinct values in 48 rows — 2 franchise names are reused.

## Materialization signals

None.
