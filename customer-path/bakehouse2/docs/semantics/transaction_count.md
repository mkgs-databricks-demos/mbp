---
term: Transaction Count
synonyms: [number of transactions, ticket count, orders]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Point of Sale Transaction, Average Transaction Value]
sources: ['https://www.lightspeedhq.com/blog/retail-kpi/']
---
## Definition

Number of completed POS transactions in a period ([Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/)).

## Business context

Measures store traffic; the denominator of ticket and basket KPIs.

## Data usage

Source tables: samples.bakehouse.sales_transactions

count(distinct transactionID).
