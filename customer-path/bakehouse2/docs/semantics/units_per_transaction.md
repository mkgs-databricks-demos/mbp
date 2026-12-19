---
term: Units per Transaction
synonyms: [UPT, basket size, items per sale]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Units Sold, Transaction Count]
sources: ['https://www.lightspeedhq.com/blog/retail-kpi/', 'https://shopkeep-support.lightspeedhq.com/hc/en-us/articles/47479996641563-Reporting-and-Analytics-Glossary']
---
## Definition

Total units sold divided by total transactions ([Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/)).

## Business context

Shows basket building and cross-selling at the counter.

## Data usage

Source tables: samples.bakehouse.sales_transactions

sum(quantity) / count(distinct transactionID). Each transaction row holds one product line, so this equals average quantity per transaction.
