---
object: mv_tpch_supply_chain_market_share
kind: metric_view
description: 'Market volume at order-line grain with supplier geography and customer geography side by side, for national market share analysis (TPC-H Q8): the share of volume supplied by one supplier nation...'
sources:
- Average Order Value
- Customer
- Discount Revenue
- Gross Charge
- Late Receipt
- Line Item
- National Market Share
- On-Time Shipping Rate
- Order Fulfillment Cycle Time
- Order Volume
- Part
- Profit
- Return Rate
- Revenue
- Supplier
---
Market volume at order-line grain with supplier geography and customer geography side by side, for national market share analysis (TPC-H Q8): the share of volume supplied by one supplier nation...

## Grain
* Source table: `lineitem` (one row per order line (order x line number)).
* Subdomain: sales.
* Dimensions: `Order Year`, `Customer Nation`, `Customer Region`, `Supplier Nation`, `Part Type`.
* Measures: `Market Volume`, `Line Item Count`, `Order Count`.

## Joins
* `orders`: `orders` (many_to_one)
  * `customer`: `customer` (many_to_one)
    * `customer_nation`: `nation` (many_to_one)
      * `customer_region`: `region` (many_to_one)
* `supplier`: `supplier` (many_to_one)
  * `supplier_nation`: `nation` (many_to_one)
* `part`: `part` (many_to_one)

## Caveats
* National market share is MEASURE(`Market Volume`) FILTER (WHERE `Supplier Nation` = '<nation>') / MEASURE(`Market Volume`), a fraction 0-1; a share of total volume per group is the group's Market Volume over the total Market Volume.
* 'Across all years' means no Order Year grouping (one row when no breakdown is asked).

## Sources
* Page: Average Order Value
* Page: Customer
* Page: Discount Revenue
* Page: Gross Charge
* Page: Late Receipt
* Page: Line Item
* Page: National Market Share
* Page: On-Time Shipping Rate
* Page: Order Fulfillment Cycle Time
* Page: Order Volume
* Page: Part
* Page: Profit
* Page: Return Rate
* Page: Revenue
* Page: Supplier
