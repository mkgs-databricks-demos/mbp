# Profile: samples.bakehouse.sales_customers

* Rows: 300 | Size: 20,054 bytes | Files: 1 | Figures: exact
* Grain: one row per customer | Primary key: `customerID` (verified by pattern C: 0 duplicates) | Role: dimension
* Update cadence: static, last data write 2026-09-14 (DESCRIBE HISTORY: 50 data commits, all `CREATE OR REPLACE TABLE AS SELECT`)

## Columns

| column | type | null_rate | distinct | uniqueness_ratio | role | comment |
|---|---|---|---|---|---|---|
| customerID | bigint | 0.0 | 300 | 1.0 | key (PK) | |
| first_name | string | 0.0 | 180 | 0.6 | dimension | sensitive (values withheld) |
| last_name | string | 0.0 | 216 | 0.72 | dimension | sensitive (values withheld) |
| email_address | string | 0.0 | 300 | 1.0 | dimension | sensitive (values withheld) |
| phone_number | string | 0.0 | 300 | 1.0 | dimension | sensitive (values withheld) |
| address | string | 0.0 | 300 | 1.0 | dimension | sensitive (values withheld) |
| city | string | 0.0 | 297 | 0.99 | dimension | sensitive (values withheld; 297 distinct ≥ 100, exception does not apply) |
| state | string | 0.0 | 98 | 0.327 | dimension | |
| country | string | 0.0 | 3 | 0.01 | dimension | |
| continent | string | 0.0 | 3 | 0.01 | dimension | |
| postal_zip_code | bigint | 0.0 | 300 | 1.0 | dimension | sensitive (values withheld) |
| gender | string | 0.0 | 2 | 0.007 | dimension | |

## Value distributions

**country** (3 values):
| value | n | pct |
|---|---|---|
| Australia | 108 | 36.0 |
| USA | 99 | 33.0 |
| Japan | 93 | 31.0 |

**continent** (3 values):
| value | n | pct |
|---|---|---|
| Oceania | 108 | 36.0 |
| North America | 99 | 33.0 |
| Asia | 93 | 31.0 |

**gender** (2 values):
| value | n | pct |
|---|---|---|
| female | 151 | 50.33 |
| male | 149 | 49.67 |

## Keys and joins

| column | references | orphan_rate | verified_cardinality |
|---|---|---|---|
| customerID | sales_transactions.customerID (reverse) | 0.0 (unreferenced_rate) | many_to_one (transactions → customers) |

## Coded values

No glossary terms with `values_from_eda` apply (session 02 running in parallel; docs/semantics/ empty).

## Lineage

upstream_tables: 0, downstream_tables: 92, entity_types: 5, last_seen: 2026-12-19 (counts only)

## Usage

queries_30d: 2,308, users_30d: 36, distinct_shapes: 241. Common join/filter columns: `customerID` (JOIN to transactions), `country`, `continent`, `gender` (WHERE filters observed in data model).

## Data quality flags

* 7 of 12 columns are sensitive (PII: names, email, phone, address, city, postal code). Only `customerID`, `state`, `country`, `continent`, `gender` are usable for metric view dimensions.
* `country` and `continent` are 1:1 redundant (Australia↔Oceania, USA↔North America, Japan↔Asia). Synthesis should use one, not both, to avoid duplicate dimensions.

## Materialization signals

None.
