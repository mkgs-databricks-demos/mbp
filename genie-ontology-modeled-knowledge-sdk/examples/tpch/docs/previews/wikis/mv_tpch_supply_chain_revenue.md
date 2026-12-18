---
object: mv_tpch_supply_chain_revenue
kind: metric_view
description: 'Sales revenue metrics at order-line grain: discounted revenue, gross sales, discount amount and charged amount (with tax), by order date (month, quarter, year), customer, customer segment and...'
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
Sales revenue metrics at order-line grain: discounted revenue, gross sales, discount amount and charged amount (with tax), by order date (month, quarter, year), customer, customer segment and...

## Grain
* Source table: `lineitem` (one row per order line (order x line number)).
* Subdomain: sales.
* Dimensions: `Order Date`, `Order Month`, `Order Month Label`, `Order Quarter`, `Order Quarter Label`, `Order Year`, `Ship Date`, `Ship Month`, `Ship Month Label`, `Return Flag`, `Line Status`, `Ship Mode`, `Order Priority`, `Market Segment`, `Customer Key`, `Customer Name`, `Customer Nation`, `Customer Region`.
* Measures: `Revenue`, `Gross Sales`, `Discount Revenue`, `Gross Charge`, `Quantity`, `Line Item Count`, `Order Count`, `Average Order Value`, `Average Discount`, `Discount Share`.

## Joins
* `orders`: `orders` (many_to_one)
  * `customer`: `customer` (many_to_one)
    * `customer_nation`: `nation` (many_to_one)
      * `customer_region`: `region` (many_to_one)

## Caveats
* Never sums the order header total, so there is no fan-out double counting.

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
