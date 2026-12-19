---
term: Units Sold
synonyms: [quantity sold, items sold, volume]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Units per Transaction, Average Unit Price]
sources: ['https://shopkeep-support.lightspeedhq.com/hc/en-us/articles/47479996641563-Reporting-and-Analytics-Glossary']
---
## Definition

Total quantity of items sold in a period ([Lightspeed glossary](https://shopkeep-support.lightspeedhq.com/hc/en-us/articles/47479996641563-Reporting-and-Analytics-Glossary)).

## Business context

Volume view of demand, used for production planning and product mix.

## Data usage

Source tables: samples.bakehouse.sales_transactions

sum(quantity).
