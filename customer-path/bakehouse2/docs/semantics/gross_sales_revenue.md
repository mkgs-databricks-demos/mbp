---
term: Gross Sales Revenue
synonyms: [revenue, sales, total sales]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Transaction Count, Average Transaction Value]
sources: ['https://www.lightspeedhq.com/blog/retail-kpi/']
---
## Definition

Total value of all sales transactions in a period ([Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/)).

## Business context

The headline sales figure for the chain, a franchise or a product; the base for store and mix comparisons.

## Data usage

Source tables: samples.bakehouse.sales_transactions

sum(totalPrice) over transactions. No discount or tax columns, so gross equals net.
