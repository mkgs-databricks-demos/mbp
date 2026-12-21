---
object: mv_bakehouse_retail_sales_supplier_coverage
kind: metric_view
description: 'Supplier coverage of bakehouse franchise stores, one row per franchise store (snapshot, no time dimension): how many stores each supplier and ingredient serves, by supplier and store geography.'
sources:
- Approved Supplier
- Franchise
- Franchise Sales per Location
- Franchise Size
- Ingredient
- Same-Store Sales Growth
- Supplier
- Supplier Coverage
---
Supplier coverage of bakehouse franchise stores, one row per franchise store (snapshot, no time dimension): how many stores each supplier and ingredient serves, by supplier and store geography.

## Grain
* Source table: `sales_franchises` (one row per franchise store).
* Subdomain: supply.
* Dimensions: `Franchise ID`, `Franchise Name`, `Franchise City`, `Franchise Country`, `Franchise Size`, `Supplier ID`, `Supplier Name`, `Supplier Ingredient`, `Supplier Continent`, `Supplier City`, `Supplier Size`, `Supplier Approved`, `Has Supplier Record`.
* Measures: `Franchise Count`, `Supplied Franchise Count`, `Supplier Count`, `Supplier Record Coverage Rate`.

## Joins
* `supplier`: `sales_suppliers` (many_to_one)

## Caveats
* 21 of 48 stores reference a supplier id with no supplier record; their supplier fields are null and they count as stores without a supplier record.

## Sources
* Page: Approved Supplier
* Page: Franchise
* Page: Franchise Sales per Location
* Page: Franchise Size
* Page: Ingredient
* Page: Same-Store Sales Growth
* Page: Supplier
* Page: Supplier Coverage
