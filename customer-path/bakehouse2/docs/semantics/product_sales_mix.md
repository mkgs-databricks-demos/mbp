---
term: Product Sales Mix
synonyms: [product mix, sales mix, category mix]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Product, Gross Sales Revenue]
sources: ['https://www.lightspeedhq.com/blog/retail-kpi/']
values_from_eda: true
---
## Definition

Each product's share of total revenue or units in a period ([Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/)).

## Business context

Guides assortment, production and promotion by product.

## Data usage

Source tables: samples.bakehouse.sales_transactions

sum(totalPrice) per product / sum(totalPrice).

## Values from EDA

values_from_eda: true

Columns: product. Observed values come from the deep EDA profile.
