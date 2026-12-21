---
object: samples.bakehouse.sales_suppliers
kind: table
description: 'Dimension table: one row per supplier (one ingredient each).'
sources:
- Approved Supplier
- Ingredient
- Supplier
- Supplier Coverage
---
Dimension table: one row per supplier (one ingredient each).

## Grain
* One row per supplier (one ingredient each).
* Primary key: ``supplierID`` (verified in deep EDA).
* Role: dimension.
* Update cadence: static snapshot, rebuilt by `CREATE OR REPLACE TABLE AS SELECT`.

## Keys and joins
* `supplierID`: referenced by samples.bakehouse.sales_franchises.supplierID (one_to_one (from franchises))

## Caveats
* `approved` has one value (Y): filtering on it changes nothing in this snapshot.
* Only 27 of the 48 supplier ids referenced by franchises exist here.

## Sources
* Page: Approved Supplier
* Page: Ingredient
* Page: Supplier
* Page: Supplier Coverage
