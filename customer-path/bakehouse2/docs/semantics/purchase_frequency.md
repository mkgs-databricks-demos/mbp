---
term: Purchase Frequency
synonyms: [visit frequency, trips per buyer, orders per customer]
domain: bakehouse_retail_sales
subdomain: customer
related_terms: [Active Customers, Repeat Purchase Rate]
sources: ['https://www.circana.com/liquid-data-go/cpg-dictionary/purchase-frequency']
---
## Definition

Total trips (orders) divided by number of buyers in a defined period ([Circana](https://www.circana.com/liquid-data-go/cpg-dictionary/purchase-frequency)).

## Business context

Tracks habit and loyalty; key for daily-purchase categories like bakery.

## Data usage

Source tables: samples.bakehouse.sales_transactions

count(distinct transactionID) / count(distinct customerID), same window for both.
