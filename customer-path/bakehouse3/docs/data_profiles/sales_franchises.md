# Profile: samples.bakehouse.sales_franchises

* Rows: 48 | Size: 5472 bytes | Files: 1 | Figures: exact
* Grain: one row per franchise store | Primary key: `franchiseID` (verified by pattern C: 0 duplicate groups) | Role: dimension
* Update cadence: static snapshot, rebuilt by `CREATE OR REPLACE TABLE AS SELECT` (50 data commits in the last 100 history entries), last write 2026-09-14 15:13:03 UTC (DESCRIBE HISTORY, maintenance commits ignored).
* No clustering or partition columns. No declared constraints.

## Columns
| column | type | null_rate | distinct | uniqueness_ratio | role (key, fk, measure, dimension, date, text) | comment |
|---|---|---|---|---|---|---|
| franchiseID | bigint | 0.0 | 48 | 1.0 | key | candidate primary key, unique |
| name | string | 0.0 | 46 | 0.9583 | dimension | franchise name; reference label (< 100 distinct, avg length 14.4), not sensitive; 46 distinct names across 48 rows, so names are not unique |
| city | string | 0.0 | 47 | 0.9792 | dimension | store city; reference label (< 100 distinct, avg length 7.5), not sensitive |
| district | string | 0.0 | 48 | 1.0 | dimension | store district, one per franchise |
| zipcode | string | 0.0 | 48 | 1.0 | dimension | store postal code, one per franchise |
| country | string | 0.0 | 9 | 0.1875 | dimension | coded value |
| size | string | 0.0 | 5 | 0.1042 | dimension | store size code |
| longitude | double | 0.0 | 48 | 1.0 | dimension | store geo coordinate |
| latitude | double | 0.0 | 48 | 1.0 | dimension | store geo coordinate |
| supplierID | bigint | 0.0 | 48 | 1.0 | fk | references sales_suppliers.supplierID; unique per franchise |

## Value distributions
* `country`: Japan 20 (41.67%), US 16 (33.33%), Australia 6 (12.5%), France 1, Germany 1, Netherlands 1, Italy 1, Canada 1, Sweden 1 (2.08% each).
* `size`: S 10 (20.83%), M 10 (20.83%), XL 10 (20.83%), L 9 (18.75%), XXL 9 (18.75%).
* `longitude`: min -157.8646, max 153.4276. `latitude`: min -37.8005, max 59.3144.
* `name`, `city`, `district`, `zipcode`: nearly or fully unique (one row each); not listed.

## Keys and joins
| column | references | orphan_rate | verified_cardinality |
|---|---|---|---|
| franchiseID | referenced by samples.bakehouse.sales_transactions.franchiseID | 0.0 (unreferenced rate 0.0) | many_to_one (from transactions) |
| supplierID | samples.bakehouse.sales_suppliers.supplierID | 0.4375 | one_to_one |

21 of 48 franchises (43.75%) carry a `supplierID` with no row in sales_suppliers. Every supplier is referenced by a franchise (unreferenced rate 0.0).

## Coded values
* `country`: Japan (20), US (16), Australia (6), France (1), Germany (1), Netherlands (1), Italy (1), Canada (1), Sweden (1). meaning: not confirmed.
* `size`: S (10), M (10), XL (10), L (9), XXL (9). meaning: not confirmed (reads as store size bands).
* Glossary terms with `## Values from EDA` for this table: `franchise_size` (`size`); listed above.

## Lineage
upstream_tables: 0, downstream_tables: 163, entity_types: 5, last_seen: 2026-12-20 23:55:28 UTC (counts only).

## Usage
queries_30d: 2913, users_30d: 53 (word-boundary rlike). Common join/filter columns: none appeared in `ON` or `WHERE` in >= 2 of a 20-shape sample.

## Data quality flags
* `supplierID` orphan rate 0.4375: a franchise-to-supplier join must be a LEFT join, and supplier attributes are missing for 21 franchises.
* `country` uses `US`, while sales_customers uses `USA`: map before conforming.
* Franchise names are not unique (46 distinct across 48 rows): group by `franchiseID`, not `name`.

## Materialization signals
none (48 rows; not in the top 1 of 4 by queries_30d).
