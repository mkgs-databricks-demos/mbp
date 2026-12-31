---
object: mv_tpch_supply_chain_orders
kind: metric_view
description: 'Order header metrics at order grain: order volume, order total price and ordering customers, by order date, status, priority, customer segment and customer geography.'
sources:
- Average Order Value
- Customer
- Order Fulfillment Cycle Time
- Order Volume
---
Order header metrics at order grain: order volume, order total price and ordering customers, by order date, status, priority, customer segment and customer geography.

## Grain
* Source table: `orders` (one row per order).
* Subdomain: sales.
* Dimensions: `Order Date`, `Order Month`, `Order Month Label`, `Order Quarter`, `Order Quarter Label`, `Order Year`, `Order Status`, `Order Priority`, `High Priority`, `Market Segment`, `Customer Nation`, `Customer Region`.
* Measures: `Order Count`, `Order Total Price`, `Average Order Total`, `Ordering Customer Count`, `Orders per Customer`.

## Joins
* `customer`: `customer` (many_to_one)
  * `customer_nation`: `nation` (many_to_one)
    * `customer_region`: `region` (many_to_one)

## Caveats
* Customer counts here cover only customers who ordered (one third of customers have no orders).

## Sources
* Page: Average Order Value
* Page: Customer
* Page: Order Fulfillment Cycle Time
* Page: Order Volume
