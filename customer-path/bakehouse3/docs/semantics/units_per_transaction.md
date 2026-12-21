---
term: Units per Transaction
synonyms: [UPT, basket size, items per transaction, units per basket]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Units Sold, Sales Transaction]
sources: ['https://www.lightspeedhq.com/blog/retail-kpi/']
---
## Definition

Total units sold divided by total transactions over a period ([20+ Essential Retail KPIs - Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/)).

## Business context

Measures basket depth; a lever for revenue growth independent of traffic.

## Data usage

Source tables: samples.bakehouse.sales_transactions

sum(quantity) / count(distinct transactionID).
