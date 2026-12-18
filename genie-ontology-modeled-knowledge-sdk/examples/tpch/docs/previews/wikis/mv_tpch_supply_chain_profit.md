---
object: mv_tpch_supply_chain_profit
kind: metric_view
description: 'Profit metrics at order-line grain: discounted revenue minus supply cost of goods (supply cost x quantity), by part type, brand, manufacturer, supplier nation, supplier region and order year...'
sources:
- Average Order Value
- Discount Revenue
- Gross Charge
- Inventory Value
- Late Receipt
- Line Item
- On-Time Shipping Rate
- Order Fulfillment Cycle Time
- Order Volume
- Part
- Profit
- Return Rate
- Revenue
- Supplier
---
Profit metrics at order-line grain: discounted revenue minus supply cost of goods (supply cost x quantity), by part type, brand, manufacturer, supplier nation, supplier region and order year...

## Grain
* Source table: `lineitem` (one row per order line (order x line number)).
* Subdomain: procurement.
* Dimensions: `Order Year`, `Part Type`, `Part Brand`, `Manufacturer`, `Part Name`, `Supplier Nation`, `Supplier Region`.
* Measures: `Revenue`, `Cost of Goods Sold`, `Profit`, `Profit Margin`, `Quantity`.

## Joins
* `partsupp`: `partsupp` (many_to_one)
* `part`: `part` (many_to_one)
* `supplier`: `supplier` (many_to_one)
  * `supplier_nation`: `nation` (many_to_one)
    * `supplier_region`: `region` (many_to_one)
* `orders`: `orders` (many_to_one)

## Caveats
* A year-over-year 'change' is the absolute difference from the prior year (value minus the previous year's value) unless a percent change is asked.
* A year-over-year result keeps every year: the first year has a NULL change, so do not filter it out.
* Return a year-over-year difference only when the question asks for the year-over-year (or annual) change or growth; a question about how yearly profit changed over a range of years is a trend: return Profit per Order Year.

## Sources
* Page: Average Order Value
* Page: Discount Revenue
* Page: Gross Charge
* Page: Inventory Value
* Page: Late Receipt
* Page: Line Item
* Page: On-Time Shipping Rate
* Page: Order Fulfillment Cycle Time
* Page: Order Volume
* Page: Part
* Page: Profit
* Page: Return Rate
* Page: Revenue
* Page: Supplier
