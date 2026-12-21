# Profile: samples.bakehouse.sales_customers

* Rows: 300 | Size: 20054 bytes | Files: 1 | Figures: exact
* Grain: one row per customer | Primary key: `customerID` (verified by pattern C: 0 duplicate groups) | Role: dimension
* Update cadence: static snapshot, rebuilt by `CREATE OR REPLACE TABLE AS SELECT` (50 data commits in the last 100 history entries), last write 2026-09-14 15:12:52 UTC (DESCRIBE HISTORY, maintenance commits ignored).
* No clustering or partition columns. No declared constraints.

## Columns
| column | type | null_rate | distinct | uniqueness_ratio | role (key, fk, measure, dimension, date, text) | comment |
|---|---|---|---|---|---|---|
| customerID | bigint | 0.0 | 300 | 1.0 | key | candidate primary key, unique |
| first_name | string | 0.0 | 180 | 0.60 | text | sensitive (values withheld); avg length 5.97 |
| last_name | string | 0.0 | 216 | 0.72 | text | sensitive (values withheld); avg length 6.10 |
| email_address | string | 0.0 | 300 | 1.0 | text | sensitive (values withheld); avg length 21.64 |
| phone_number | string | 0.0 | 300 | 1.0 | text | sensitive (values withheld); avg length 16.23 |
| address | string | 0.0 | 300 | 1.0 | text | sensitive (values withheld); avg length 22.95 |
| city | string | 0.0 | 297 | 0.99 | text | sensitive (values withheld); avg length 11.82 |
| state | string | 0.0 | 98 | 0.3267 | dimension | state / region; mixed full names and abbreviations |
| country | string | 0.0 | 3 | 0.01 | dimension | coded value |
| continent | string | 0.0 | 3 | 0.01 | dimension | coded value |
| postal_zip_code | bigint | 0.0 | 300 | 1.0 | text | sensitive (values withheld) |
| gender | string | 0.0 | 2 | 0.0067 | dimension | coded value |

## Value distributions
* `country`: Australia 108 (36.0%), USA 99 (33.0%), Japan 93 (31.0%).
* `continent`: Oceania 108 (36.0%), North America 99 (33.0%), Asia 93 (31.0%).
* `gender`: female 151 (50.33%), male 149 (49.67%).
* `state` (98 distinct; top 20 of the LIMIT 20 listing): Washington 10, Arizona 8, Hawaii 7, Oregon 7, Nevada 7, Kentucky 7, Illinois 6, Missouri 6, Michigan 6, Arkansas 6, New Mexico 6, Kansas 6, California 6, Iowa 6, Ohio 6, MS 5, Maine 5, Texas 5, Massachusetts 5, Mississippi 5.

## Keys and joins
| column | references | orphan_rate | verified_cardinality |
|---|---|---|---|
| customerID | referenced by samples.bakehouse.sales_transactions.customerID | 0.0 (unreferenced rate 0.0) | many_to_one (from transactions) |

All 300 customers have at least one transaction (pattern D2 unreferenced rate 0.0).

## Coded values
* `country`: Australia (108), USA (99), Japan (93). meaning: not confirmed.
* `continent`: Oceania (108), North America (99), Asia (93). meaning: not confirmed.
* `gender`: female (151), male (149). meaning: not confirmed.
* No glossary term in `docs/semantics/` lists a column of this table under `## Values from EDA`.

## Lineage
upstream_tables: 0, downstream_tables: 93, entity_types: 5, last_seen: 2026-12-20 23:46:48 UTC (counts only).

## Usage
queries_30d: 2615, users_30d: 34 (word-boundary rlike). Common filter columns (WHERE in >= 2 of a 20-shape sample): `customerID`. Common join columns: none in >= 2 sampled shapes.

## Data quality flags
* `state` mixes full names and abbreviations (e.g. `MS` 5 rows next to `Mississippi` 5 rows): normalize before using state as a dimension.
* `country` uses `USA`, while sales_franchises uses `US`: not a conformed dimension without mapping.
* Seven sensitive columns (names, contact, address, city, postal code): exclude from metric view dimensions.

## Materialization signals
none (300 rows; not in the top 1 of 4 by queries_30d).
