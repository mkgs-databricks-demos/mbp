---
term: Active Customers
synonyms: [unique customers, customer count, guest count, distinct customers]
domain: bakehouse_retail_sales
subdomain: customer
related_terms: [Customer, Purchase Frequency]
sources: ['https://www.shopify.com/id/blog/customer-retention-strategies', 'https://www.franchise.org/2019/07/data-driven-growth-dont-wing-it/']
---
## Definition

The number of unique customers who purchased in a period; the denominator of purchase frequency ([Customer Retention Strategies - Shopify](https://www.shopify.com/id/blog/customer-retention-strategies)).

## Business context

Guest counts are a core franchise operating metric ([Data-Driven Growth - IFA](https://www.franchise.org/2019/07/data-driven-growth-dont-wing-it/)).

## Data usage

Source tables: samples.bakehouse.sales_transactions

count(distinct customerID) for the period and slice.
