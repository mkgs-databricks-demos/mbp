---
term: Units Sold
synonyms: [quantity, units, items sold, volume]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Units per Transaction, Average Unit Price, Product Mix]
sources: ['https://www.lightspeedhq.com/blog/retail-kpi/']
---
## Definition

Number of product units sold in a period; the numerator of units per transaction ([20+ Essential Retail KPIs - Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/)).

## Business context

Volume measure used for production planning and product mix; separates price effects from volume effects.

## Data usage

Source tables: samples.bakehouse.sales_transactions

sum(quantity).
