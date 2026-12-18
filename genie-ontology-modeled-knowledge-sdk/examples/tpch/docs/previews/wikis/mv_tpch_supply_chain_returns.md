---
object: mv_tpch_supply_chain_returns
kind: metric_view
description: 'Return metrics at order-line grain: returned revenue lost, returned quantity and return rates by quantity (Return Rate) and by line count (Return Line Rate), by customer, customer nation and...'
sources:
- Average Order Value
- Customer
- Discount Revenue
- Gross Charge
- Late Receipt
- Line Item
- On-Time Shipping Rate
- Order Fulfillment Cycle Time
- Order Volume
- Profit
- Return Rate
- Revenue
---
Return metrics at order-line grain: returned revenue lost, returned quantity and return rates by quantity (Return Rate) and by line count (Return Line Rate), by customer, customer nation and...

## Grain
* Source table: `lineitem` (one row per order line (order x line number)).
* Subdomain: fulfillment.
* Dimensions: `Order Month`, `Order Month Label`, `Order Quarter`, `Order Quarter Label`, `Order Year`, `Return Flag`, `Ship Mode`, `Order Priority`, `Customer Key`, `Customer Name`, `Market Segment`, `Customer Nation`, `Customer Region`.
* Measures: `Returned Revenue`, `Returned Quantity`, `Shipped Quantity`, `Return Rate`, `Returned Line Count`, `Line Item Count`, `Return Line Rate`.

## Joins
* `orders`: `orders` (many_to_one)
  * `customer`: `customer` (many_to_one)
    * `customer_nation`: `nation` (many_to_one)
      * `customer_region`: `region` (many_to_one)

## Caveats
* A line is returned when its return flag is 'R'; TPC-H has no weight column, so return rate uses quantity or line count.

## Sources
* Page: Average Order Value
* Page: Customer
* Page: Discount Revenue
* Page: Gross Charge
* Page: Late Receipt
* Page: Line Item
* Page: On-Time Shipping Rate
* Page: Order Fulfillment Cycle Time
* Page: Order Volume
* Page: Profit
* Page: Return Rate
* Page: Revenue
