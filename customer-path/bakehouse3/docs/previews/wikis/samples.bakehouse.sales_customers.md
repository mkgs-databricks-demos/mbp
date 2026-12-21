---
object: samples.bakehouse.sales_customers
kind: table
description: 'Dimension table: one row per customer.'
sources:
- Customer
---
Dimension table: one row per customer.

## Grain
* One row per customer.
* Primary key: ``customerID`` (verified in deep EDA).
* Role: dimension.
* Update cadence: static snapshot, rebuilt by `CREATE OR REPLACE TABLE AS SELECT`.

## Keys and joins
* `customerID`: referenced by samples.bakehouse.sales_transactions.customerID (many_to_one (from transactions))

## Caveats
* `state` mixes full names and abbreviations (e.g. `MS` 5 rows next to `Mississippi` 5 rows): normalize before using state as a dimension.
* `country` uses `USA`, while sales_franchises uses `US`: not a conformed dimension without mapping.
* Seven sensitive columns (names, contact, address, city, postal code): exclude from metric view dimensions.

## Sources
* Page: Customer
