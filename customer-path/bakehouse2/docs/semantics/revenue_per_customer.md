---
term: Revenue per Customer
synonyms: [average revenue per customer, ARPC, spend per customer]
domain: bakehouse_retail_sales
subdomain: customer
related_terms: [Active Customers, Gross Sales Revenue]
sources: ['https://www.shopify.com/blog/basic-ecommerce-metrics']
---
## Definition

Total revenue divided by customers who purchased in the period ([Shopify](https://www.shopify.com/blog/basic-ecommerce-metrics)).

## Business context

Shows customer value; combine with frequency to separate visit count from spend.

## Data usage

Source tables: samples.bakehouse.sales_transactions

sum(totalPrice) / count(distinct customerID).
