---
term: Customer Retention Rate
synonyms: [retention rate, customer retention]
domain: bakehouse_retail_sales
subdomain: customer
related_terms: [Repeat Purchase Rate, Active Customers]
sources: ['https://www.shopify.com/uk/blog/loyalty-analytics']
---
## Definition

Percentage of customers a business keeps over a period: (customers at end - new customers) / customers at start ([Shopify UK](https://www.shopify.com/uk/blog/loyalty-analytics)).

## Business context

Shows whether the customer base is kept from period to period.

## Data usage

Source tables: samples.bakehouse.sales_transactions

Proxy: customers active in both of two consecutive windows / customers active in the first window (no customer start dates in the data).

count(distinct customerID in both windows) / count(distinct customerID in window 1).
