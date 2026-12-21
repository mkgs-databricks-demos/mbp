---
term: Purchase Frequency
synonyms: [order frequency, visit frequency, transactions per customer]
domain: bakehouse_retail_sales
subdomain: customer
related_terms: [Active Customers, Repeat Customer Rate]
sources: ['https://www.shopify.com/id/blog/customer-retention-strategies']
---
## Definition

Orders placed divided by unique customers over the same time frame ([Customer Retention Strategies - Shopify](https://www.shopify.com/id/blog/customer-retention-strategies)).

## Business context

Loyalty indicator for marketing teams.

## Data usage

Source tables: samples.bakehouse.sales_transactions

count(distinct transactionID) / count(distinct customerID).
