---
object: samples.bakehouse.sales_franchises
kind: table
description: 'Dimension table: one row per franchise store.'
sources:
- Franchise
- Franchise Sales per Location
- Franchise Size
- Same-Store Sales Growth
- Supplier
- Supplier Coverage
---
Dimension table: one row per franchise store.

## Grain
* One row per franchise store.
* Primary key: ``franchiseID`` (verified in deep EDA).
* Role: dimension.
* Update cadence: static snapshot, rebuilt by `CREATE OR REPLACE TABLE AS SELECT`.

## Keys and joins
* `franchiseID`: referenced by samples.bakehouse.sales_transactions.franchiseID (many_to_one (from transactions))
* `supplierID`: samples.bakehouse.sales_suppliers.supplierID (one_to_one)

## Caveats
* `supplierID` orphan rate 0.4375: a franchise-to-supplier join must be a LEFT join, and supplier attributes are missing for 21 franchises.
* `country` uses `US`, while sales_customers uses `USA`: map before conforming.
* Franchise names are not unique (46 distinct across 48 rows): group by `franchiseID`, not `name`.

## Sources
* Page: Franchise
* Page: Franchise Sales per Location
* Page: Franchise Size
* Page: Same-Store Sales Growth
* Page: Supplier
* Page: Supplier Coverage
