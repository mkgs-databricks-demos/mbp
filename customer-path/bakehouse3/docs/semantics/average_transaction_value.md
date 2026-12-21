---
term: Average Transaction Value
synonyms: [ATV, average ticket, average check, average order value, AOV, average sale]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Revenue, Sales Transaction, Units per Transaction]
sources: ['https://www.shopify.com/sg/blog/average-transaction-value', 'https://www.shopify.com/blog/average-order-value']
---
## Definition

Total revenue divided by the number of transactions in the same period ([What Is Average Transaction Value? - Shopify](https://www.shopify.com/sg/blog/average-transaction-value)).

## Business context

Average check is a core restaurant and bakery-cafe metric reported alongside traffic and AUV; franchisees use it to judge upsell and pricing.

## Data usage

Source tables: samples.bakehouse.sales_transactions

sum(totalPrice) / count(distinct transactionID), at any grain (franchise, city, country, product, day/month/quarter of dateTime).
