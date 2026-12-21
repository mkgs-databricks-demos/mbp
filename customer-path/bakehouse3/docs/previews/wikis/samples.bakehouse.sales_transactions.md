---
object: samples.bakehouse.sales_transactions
kind: table
description: 'Fact table: one row per sales transaction (each row names one product).'
sources:
- Active Customers
- Average Transaction Value
- Average Unit Price
- Customer
- Franchise
- Franchise Sales per Location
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
- Supplier Coverage
- Unit Price
- Units per Transaction
- Units Sold
---
Fact table: one row per sales transaction (each row names one product).

## Grain
* One row per sales transaction (each row names one product).
* Primary key: ``transactionID`` (verified in deep EDA).
* Role: fact.
* Update cadence: static snapshot, rebuilt by `CREATE OR REPLACE TABLE AS SELECT`.

## Keys and joins
* `customerID`: samples.bakehouse.sales_customers.customerID (many_to_one)
* `franchiseID`: samples.bakehouse.sales_franchises.franchiseID (many_to_one)

## Caveats
* `unitPrice` is constant (3): a price dimension or average-price measure carries no variation.
* `cardNumber` is unique per row and sensitive: never expose it as a dimension.
* Short date window (17 days in May 2024): monthly or yearly trends are not meaningful.
* No nulls, no duplicate keys, no orphans.

## Sources
* Page: Active Customers
* Page: Average Transaction Value
* Page: Average Unit Price
* Page: Customer
* Page: Franchise
* Page: Franchise Sales per Location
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
* Page: Supplier Coverage
* Page: Unit Price
* Page: Units per Transaction
* Page: Units Sold
