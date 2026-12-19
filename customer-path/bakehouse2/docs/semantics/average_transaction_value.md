---
term: Average Transaction Value
synonyms: [average ticket, average check, ATV, average order value, AOV]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Gross Sales Revenue, Transaction Count]
sources: ['https://www.lightspeedhq.com/blog/retail-kpi/', 'https://www.shopify.com/blog/basic-ecommerce-metrics']
---
## Definition

Total transaction value divided by the number of transactions in the same period ([Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/); [Shopify](https://www.shopify.com/blog/basic-ecommerce-metrics)).

## Business context

Tracks spend per visit; upselling and pricing move it. Published bakery-cafe average checks are in docs/research/04_industry_benchmarks.md.

## Data usage

Source tables: samples.bakehouse.sales_transactions

sum(totalPrice) / count(distinct transactionID), same period for both.
