---
term: Product
synonyms: [SKU, item, baked good]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Product Sales Mix, Units Sold]
sources: ['https://cdn.nrf.com/sites/default/files/2018-10/Vend_Inventory_Management_Guide.pdf']
values_from_eda: true
---
## Definition

An item offered for sale; retailers identify each with a stock keeping unit (SKU) ([NRF inventory guide](https://cdn.nrf.com/sites/default/files/2018-10/Vend_Inventory_Management_Guide.pdf)).

## Business context

Dimension for mix, pricing and volume analysis.

## Data usage

Source tables: samples.bakehouse.sales_transactions

product (name; no SKU code in the data).

## Values from EDA

values_from_eda: true

Columns: product. Observed values come from the deep EDA profile.
