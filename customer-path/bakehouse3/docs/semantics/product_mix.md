---
term: Product Mix
synonyms: [sales mix, product share, menu mix]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Revenue, Units Sold]
sources: ['https://www.franconnect.com/15-most-important-restaurant-franchise-kpis/', 'https://www.franchise.org/2019/07/data-driven-growth-dont-wing-it/']
values_from_eda: true
---
## Definition

The share of sales contributed by each product; used to understand product mix, pricing and upsell opportunity ([15 Most Important Restaurant Franchise KPIs - FranConnect](https://www.franconnect.com/15-most-important-restaurant-franchise-kpis/)).

## Business context

Franchisees and procurement use product consumption and mix for ordering and menu decisions ([Data-Driven Growth - IFA](https://www.franchise.org/2019/07/data-driven-growth-dont-wing-it/)).

## Data usage

Source tables: samples.bakehouse.sales_transactions

sum(totalPrice) for a product / sum(totalPrice) for all products in the same slice (basis: revenue; unit basis uses quantity).

## Values from EDA

Columns: product
