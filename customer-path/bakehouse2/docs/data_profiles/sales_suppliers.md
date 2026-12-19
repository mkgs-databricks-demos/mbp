# Profile: samples.bakehouse.sales_suppliers

* Rows: 27 | Size: 4,565 bytes | Files: 1 | Figures: exact
* Grain: one row per supplier | Primary key: `supplierID` (verified by pattern C: 0 duplicates) | Role: dimension
* Update cadence: static, last data write 2026-09-14 (DESCRIBE HISTORY: 50 data commits, all `CREATE OR REPLACE TABLE AS SELECT`)

## Columns

| column | type | null_rate | distinct | uniqueness_ratio | role | comment |
|---|---|---|---|---|---|---|
| supplierID | bigint | 0.0 | 27 | 1.0 | key (PK) | |
| name | string | 0.0 | 27 | 1.0 | dimension | reference label (< 100 distinct, avg len 13.3 ≤ 25) |
| ingredient | string | 0.0 | 27 | 1.0 | dimension | one unique ingredient per supplier |
| continent | string | 0.0 | 6 | 0.222 | dimension | |
| city | string | 0.0 | 27 | 1.0 | dimension | reference label (< 100 distinct, avg len 7.3 ≤ 25) |
| district | string | 0.0 | 27 | 1.0 | dimension | |
| size | string | 0.0 | 5 | 0.185 | dimension | |
| longitude | double | 0.0 | 27 | 1.0 | dimension | |
| latitude | double | 0.0 | 27 | 1.0 | dimension | |
| approved | string | 0.0 | 1 | 0.037 | dimension | constant 'Y' |

## Value distributions

**continent** (6 values):
| value | n | pct |
|---|---|---|
| Asia | 11 | 40.74 |
| Europe | 5 | 18.52 |
| South America | 4 | 14.81 |
| Africa | 3 | 11.11 |
| North America | 3 | 11.11 |
| Central America | 1 | 3.70 |

**size** (5 values):
| value | n | pct |
|---|---|---|
| M | 7 | 25.93 |
| S | 7 | 25.93 |
| XL | 5 | 18.52 |
| L | 5 | 18.52 |
| XXL | 3 | 11.11 |

**approved**: constant 'Y' (100%)

**ingredient** (27 unique values, all distinct): almonds, cacao, cane sugar, cardamom, cashews, cinnamon, coconut, coffee, ginger, hazelnuts, honey, maple syrup, molasses, oats, peanuts, pecans, pistachios, raisins, sesame seeds, vanilla, and 7 more.

**longitude**: min −99.13, max 128.18

**latitude**: min −23.55, max 55.95

## Keys and joins

| column | references | orphan_rate | verified_cardinality |
|---|---|---|---|
| supplierID | sales_franchises.supplierID (reverse) | 0.0 (unreferenced_rate) | one_to_one (among 27 matched keys; 21 franchise supplierIDs are orphans) |

## Coded values

No glossary terms with `values_from_eda` apply (session 02 running in parallel; docs/semantics/ empty).

## Lineage

upstream_tables: 0, downstream_tables: 43, entity_types: 5, last_seen: 2026-12-19 (counts only)

## Usage

queries_30d: 1,691, users_30d: 23, distinct_shapes: 105. Common join/filter columns: `supplierID` (JOIN to franchises), `continent`, `ingredient`, `size` (WHERE filters observed in data model).

## Data quality flags

* `approved` is constant ('Y') — no information content; synthesis should omit it as a dimension.

## Materialization signals

None.
