# Profile: samples.bakehouse.sales_suppliers

* Rows: 27 | Size: 4565 bytes | Files: 1 | Figures: exact
* Grain: one row per supplier (one ingredient each) | Primary key: `supplierID` (verified by pattern C: 0 duplicate groups) | Role: dimension
* Update cadence: static snapshot, rebuilt by `CREATE OR REPLACE TABLE AS SELECT` (50 data commits in the last 100 history entries), last write 2026-09-14 15:13:12 UTC (DESCRIBE HISTORY, maintenance commits ignored).
* No clustering or partition columns. No declared constraints.

## Columns
| column | type | null_rate | distinct | uniqueness_ratio | role (key, fk, measure, dimension, date, text) | comment |
|---|---|---|---|---|---|---|
| supplierID | bigint | 0.0 | 27 | 1.0 | key | candidate primary key, unique |
| name | string | 0.0 | 27 | 1.0 | dimension | supplier name; reference label (< 100 distinct, avg length 13.3), not sensitive |
| ingredient | string | 0.0 | 27 | 1.0 | dimension | ingredient supplied, one per supplier |
| continent | string | 0.0 | 6 | 0.2222 | dimension | coded value |
| city | string | 0.0 | 27 | 1.0 | dimension | supplier city; reference label (< 100 distinct, avg length 7.3), not sensitive |
| district | string | 0.0 | 27 | 1.0 | dimension | supplier district |
| size | string | 0.0 | 5 | 0.1852 | dimension | supplier size code |
| longitude | double | 0.0 | 27 | 1.0 | dimension | geo coordinate |
| latitude | double | 0.0 | 27 | 1.0 | dimension | geo coordinate |
| approved | string | 0.0 | 1 | 0.0370 | dimension | approval flag; single value |

## Value distributions
* `continent`: Asia 11 (40.74%), Europe 5 (18.52%), South America 4 (14.81%), Africa 3 (11.11%), North America 3 (11.11%), Central America 1 (3.7%).
* `size`: M 7 (25.93%), S 7 (25.93%), XL 5 (18.52%), L 5 (18.52%), XXL 3 (11.11%).
* `approved`: Y 27 (100%).
* `ingredient`: 27 distinct values, one row each (e.g. raisins, ginger, sesame seeds, oats, cacao, almonds); full list not reproduced.
* `longitude`: min -99.1332, max 128.1753. `latitude`: min -23.5489, max 55.9533.

## Keys and joins
| column | references | orphan_rate | verified_cardinality |
|---|---|---|---|
| supplierID | referenced by samples.bakehouse.sales_franchises.supplierID | 0.4375 from franchises (unreferenced rate 0.0) | one_to_one (from franchises) |

## Coded values
* `continent`: Asia (11), Europe (5), South America (4), Africa (3), North America (3), Central America (1). meaning: not confirmed.
* `size`: M (7), S (7), XL (5), L (5), XXL (3). meaning: not confirmed.
* `approved`: Y (27). meaning: not confirmed (reads as approved = yes).
* `ingredient` (glossary term `ingredient`, `## Values from EDA`): 27 values, one supplier each: almonds (1), anise (1), cacao (1), cane sugar (1), cardamom (1), cashews (1), cinnamon (1), cloves (1), cocoa butter (1), coconut (1), coffee (1), fennel seeds (1), ginger (1), hazelnuts (1), honey (1), mace (1), maple syrup (1), molasses (1), nutmeg (1), oats (1), peanuts (1), pecans (1), pistachios (1), poppy seeds (1), raisins (1), sesame seeds (1), vanilla (1). meaning: ingredient names.
* Glossary terms with `## Values from EDA` for this table: `approved_supplier` (`approved`), `ingredient` (`ingredient`); both listed above.

## Lineage
upstream_tables: 0, downstream_tables: 49, entity_types: 5, last_seen: 2026-12-20 23:46:52 UTC (counts only).

## Usage
queries_30d: 1795, users_30d: 20 (word-boundary rlike). Common filter columns (WHERE in >= 2 of a 20-shape sample): `supplierID`, `name`, `approved`. Common join columns: none in >= 2 sampled shapes.

## Data quality flags
* `approved` has one value (Y): filtering on it changes nothing in this snapshot.
* Only 27 of the 48 supplier ids referenced by franchises exist here.

## Materialization signals
none (27 rows; not in the top 1 of 4 by queries_30d).
