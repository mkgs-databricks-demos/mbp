---
term: Supplier
synonyms: [vendor, ingredient supplier, approved supplier]
domain: bakehouse_retail_sales
subdomain: supply
related_terms: [Franchise, Supplier Coverage]
sources: ['https://www.franchise.org/franchising-overview/what-is-a-franchise/']
values_from_eda: true
---
## Definition

A business that supplies ingredients to franchises; franchise systems set supplier standards as part of the operating system ([IFA](https://www.franchise.org/franchising-overview/what-is-a-franchise/)).

## Business context

Procurement view of the network: which suppliers serve which stores.

## Data usage

Source tables: samples.bakehouse.sales_suppliers

supplierID, name, ingredient, continent, city, district, size, approved; joins samples.bakehouse.sales_franchises on supplierID.

## Values from EDA

values_from_eda: true

Columns: approved, size, continent. Observed values come from the deep EDA profile.
