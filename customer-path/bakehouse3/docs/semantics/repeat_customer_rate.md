---
term: Repeat Customer Rate
synonyms: [repeat purchase rate, returning customer rate, customer retention rate]
domain: bakehouse_retail_sales
subdomain: customer
related_terms: [Purchase Frequency, Active Customers]
sources: ['https://www.shopify.com/id/blog/customer-retention-strategies', 'https://www.shopify.com/za/blog/repeat-customers']
---
## Definition

Customers who purchased more than once divided by unique customers, x 100, in the same period ([Customer Retention Strategies - Shopify](https://www.shopify.com/id/blog/customer-retention-strategies)).

## Business context

Measures loyalty; cited by Shopify as a core retention metric ([What are Repeat Customers - Shopify](https://www.shopify.com/za/blog/repeat-customers)).

## Data usage

Source tables: samples.bakehouse.sales_transactions

count(customerID with count(distinct transactionID) > 1) / count(distinct customerID).
