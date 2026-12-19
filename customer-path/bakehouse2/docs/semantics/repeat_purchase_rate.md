---
term: Repeat Purchase Rate
synonyms: [repeat customer rate, returning customer rate]
domain: bakehouse_retail_sales
subdomain: customer
related_terms: [Purchase Frequency, Customer Retention Rate]
sources: ['https://www.shopify.com/uk/blog/loyalty-analytics']
---
## Definition

Share of customers who made more than one purchase in a period ([Shopify UK](https://www.shopify.com/uk/blog/loyalty-analytics)).

## Business context

Indicates loyalty; the window (month or quarter) is an owner choice.

## Data usage

Source tables: samples.bakehouse.sales_transactions

count of customerID with >= 2 distinct transactionID / count(distinct customerID) in the window.
