---
term: Average Unit Price
synonyms: [AUP, average selling price, ASP]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Revenue, Units Sold, Unit Price]
sources: ['https://www.lightspeedhq.com/blog/retail-kpi/']
---
## Definition

Revenue divided by units sold for the same period ([20+ Essential Retail KPIs - Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/)).

## Business context

Separates price and mix effects from volume when explaining revenue change.

## Data usage

Source tables: samples.bakehouse.sales_transactions

sum(totalPrice) / sum(quantity).
