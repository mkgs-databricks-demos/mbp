---
object: mv_tpch_supply_chain_supply_cost
kind: metric_view
description: 'Supply and inventory metrics at part-supplier offer grain: available stock, inventory value at supply cost, and unit supply cost, by part attributes and supplier geography.'
sources:
- Inventory Value
- Part
- Supplier
---
Supply and inventory metrics at part-supplier offer grain: available stock, inventory value at supply cost, and unit supply cost, by part attributes and supplier geography.

## Grain
* Source table: `partsupp` (one row per part-supplier offer (part x supplier)).
* Subdomain: procurement.
* Dimensions: `Part Key`, `Part Type`, `Part Brand`, `Manufacturer`, `Part Size`, `Supplier Name`, `Supplier Nation`, `Supplier Region`.
* Measures: `Offer Count`, `Available Quantity`, `Inventory Value`, `Average Supply Cost`, `Minimum Supply Cost`, `Supplier Count`, `Part Count`.

## Joins
* `part`: `part` (many_to_one)
* `supplier`: `supplier` (many_to_one)
  * `supplier_nation`: `nation` (many_to_one)
    * `supplier_region`: `region` (many_to_one)

## Caveats
* Snapshot data: there is no date column.

## Sources
* Page: Inventory Value
* Page: Part
* Page: Supplier
