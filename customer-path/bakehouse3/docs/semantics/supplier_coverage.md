---
term: Supplier Coverage
synonyms: [franchises per supplier, supplier reach]
domain: bakehouse_retail_sales
subdomain: supply
related_terms: [Supplier, Franchise]
sources: ['https://www.franconnect.com/15-most-important-restaurant-franchise-kpis/']
---
## Definition

The number of franchise locations (and their sales) served by each supplier; a supply-concentration view based on franchise KPI frameworks ([15 Most Important Restaurant Franchise KPIs - FranConnect](https://www.franconnect.com/15-most-important-restaurant-franchise-kpis/)).

## Business context

Shows supplier concentration risk across the franchise network.

## Data usage

Source tables: samples.bakehouse.sales_franchises, samples.bakehouse.sales_suppliers, samples.bakehouse.sales_transactions

Proxy: not a published standard KPI; derived from the one-supplier-per-franchise relationship.

count(distinct franchiseID) per supplierID; sales via sum(totalPrice) through franchise.
