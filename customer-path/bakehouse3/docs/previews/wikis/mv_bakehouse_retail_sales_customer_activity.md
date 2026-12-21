---
object: mv_bakehouse_retail_sales_customer_activity
kind: metric_view
description: 'Customer purchase activity of bakehouse franchise stores, one row per sales transaction: active (buying) customers, purchase frequency and repeat customer rate by customer geography, franchise and...'
sources:
- Active Customers
- Average Transaction Value
- Average Unit Price
- Customer
- Franchise
- Franchise Sales per Location
- Franchise Size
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
Customer purchase activity of bakehouse franchise stores, one row per sales transaction: active (buying) customers, purchase frequency and repeat customer rate by customer geography, franchise and...

## Grain
* Source table: `sales_transactions` (one row per sales transaction (each row names one product)).
* Subdomain: customer.
* Dimensions: `Transaction ID`, `Customer ID`, `Customer Country`, `Customer Continent`, `Customer State`, `Franchise ID`, `Franchise Name`, `Franchise City`, `Franchise Country`, `Transaction Date`, `Transaction Month`, `Transaction Month Label`, `Transaction Quarter`, `Transaction Quarter Label`, `Transaction Year`.
* Measures: `Active Customers`, `Customer Transactions`, `Customer Revenue`, `Purchase Frequency`, `Revenue per Customer`, `Repeat Customers`, `Repeat Customer Rate`.

## Joins
* `customer`: `sales_customers` (many_to_one)
* `franchise`: `sales_franchises` (many_to_one)

## Caveats
* A customer is active in a slice when they have at least one transaction in it.
* The observed data covers 2024-05-01 to 2024-05-17 only.

## Sources
* Page: Active Customers
* Page: Average Transaction Value
* Page: Average Unit Price
* Page: Customer
* Page: Franchise
* Page: Franchise Sales per Location
* Page: Franchise Size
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
