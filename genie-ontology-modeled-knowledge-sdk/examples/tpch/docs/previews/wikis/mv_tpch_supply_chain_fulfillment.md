---
object: mv_tpch_supply_chain_fulfillment
kind: metric_view
description: 'Fulfillment metrics at order-line grain: on-time shipping and delivery against the commit date, late receipts and order-to-receipt cycle time, by ship mode, order priority, order date (month...'
sources:
- Average Order Value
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
Fulfillment metrics at order-line grain: on-time shipping and delivery against the commit date, late receipts and order-to-receipt cycle time, by ship mode, order priority, order date (month...

## Grain
* Source table: `lineitem` (one row per order line (order x line number)).
* Subdomain: fulfillment.
* Dimensions: `Order Date`, `Order Month`, `Order Month Label`, `Order Quarter`, `Order Quarter Label`, `Order Year`, `Ship Date`, `Ship Month`, `Ship Month Label`, `Receipt Date`, `Receipt Month`, `Receipt Month Label`, `Receipt Year`, `Ship Mode`, `Line Status`, `Order Priority`, `High Priority`.
* Measures: `Line Item Count`, `On-Time Shipped Line Count`, `On-Time Shipping Rate`, `Late Receipt Count`, `On-Time Delivery Rate`, `Q12 Late Receipt Count`, `Average Fulfillment Cycle Days`, `Average Ship Lag Days`, `Average Transit Days`.

## Joins
* `orders`: `orders` (many_to_one)

## Caveats
* Commit date stands in for the customer request date (TPC-H has no request date).

## Sources
* Page: Average Order Value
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
