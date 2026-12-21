---
object: mv_bakehouse_retail_sales_sales
kind: metric_view
description: Point-of-sale sales of baked goods at bakehouse franchise stores, one row per sales transaction.
sources:
- Active Customers
- Approved Supplier
- Average Transaction Value
- Average Unit Price
- Customer
- Franchise
- Franchise Sales per Location
- Franchise Size
- Ingredient
- Payment Card Number
- Payment Method
- Payment Mix Share
- Product Mix
- Purchase Frequency
- Repeat Customer Rate
- Revenue
- Revenue Growth
- Sales Transaction
- Same-Store Sales Growth
- Supplier
- Supplier Coverage
- Unit Price
- Units per Transaction
- Units Sold
---
Point-of-sale sales of baked goods at bakehouse franchise stores, one row per sales transaction.

## Grain
* Source table: `sales_transactions` (one row per sales transaction (each row names one product)).
* Subdomain: sales.
* Dimensions: `Transaction ID`, `Transaction Date`, `Transaction Hour`, `Day of Week`, `Transaction Week`, `Transaction Month`, `Transaction Month Label`, `Transaction Quarter`, `Transaction Quarter Label`, `Transaction Year`, `Product`, `Payment Method`, `Franchise ID`, `Franchise Name`, `Franchise City`, `Franchise District`, `Franchise Country`, `Franchise Size`, `Customer Country`, `Customer Continent`, `Supplier Name`, `Supplier Ingredient`, `Supplier Continent`, `Supplier Approved`.
* Measures: `Revenue`, `Units Sold`, `Transaction Count`, `Average Transaction Value`, `Units per Transaction`, `Average Unit Price`, `Revenue All Products`, `Product Mix Share (Revenue)`, `Units All Products`, `Product Mix Share (Units)`, `Transactions All Payment Methods`, `Payment Mix Share (Transactions)`, `Revenue All Payment Methods`, `Payment Mix Share (Revenue)`, `Selling Franchise Count`, `Franchise Sales per Location`, `Monthly Revenue`, `Prior Month Revenue`, `Revenue Growth (Month over Month)`, `Quarterly Revenue`, `Prior Quarter Revenue`, `Revenue Growth (Quarter over Quarter)`, `Daily Revenue`, `Prior Day Revenue`, `Revenue Growth (Day over Day)`.

## Joins
* `customer`: `sales_customers` (many_to_one)
* `franchise`: `sales_franchises` (many_to_one)
  * `supplier`: `sales_suppliers` (many_to_one)

## Caveats
* Revenue, units, ticket, basket, price, product mix, payment mix, location productivity and period growth by product, franchise, franchise geography, supplier and time.
* The observed data covers 2024-05-01 to 2024-05-17 only, so month, quarter and year growth have no prior period.
* Card numbers are excluded.

## Sources
* Page: Active Customers
* Page: Approved Supplier
* Page: Average Transaction Value
* Page: Average Unit Price
* Page: Customer
* Page: Franchise
* Page: Franchise Sales per Location
* Page: Franchise Size
* Page: Ingredient
* Page: Payment Card Number
* Page: Payment Method
* Page: Payment Mix Share
* Page: Product Mix
* Page: Purchase Frequency
* Page: Repeat Customer Rate
* Page: Revenue
* Page: Revenue Growth
* Page: Sales Transaction
* Page: Same-Store Sales Growth
* Page: Supplier
* Page: Supplier Coverage
* Page: Unit Price
* Page: Units per Transaction
* Page: Units Sold
