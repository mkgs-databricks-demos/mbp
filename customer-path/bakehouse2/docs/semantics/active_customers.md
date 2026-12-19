---
term: Active Customers
synonyms: [purchasing customers, unique customers, buyers]
domain: bakehouse_retail_sales
subdomain: customer
related_terms: [Customer, Purchase Frequency]
sources: ['https://www.shopify.com/blog/basic-ecommerce-metrics']
---
## Definition

Customers with at least one purchase in the period; the denominator of revenue per customer ([Shopify](https://www.shopify.com/blog/basic-ecommerce-metrics)).

## Business context

Measures customer reach of the chain or a store.

## Data usage

Source tables: samples.bakehouse.sales_transactions, samples.bakehouse.sales_customers

count(distinct customerID) in samples.bakehouse.sales_transactions for the period.
