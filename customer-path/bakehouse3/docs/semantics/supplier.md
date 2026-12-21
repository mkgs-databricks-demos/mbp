---
term: Supplier
synonyms: [vendor, ingredient supplier]
domain: bakehouse_retail_sales
subdomain: supply
related_terms: [Ingredient, Approved Supplier, Franchise]
sources: ['https://ref.gs1.org/glossary/']
---
## Definition

A party that provides goods (here, ingredients) to the business; in the GS1 model, a trade partner upstream of the retailer ([GS1 Glossary](https://ref.gs1.org/glossary/)).

## Business context

Each franchise sources from one supplier, so supplier coverage and supplier-linked sales matter for procurement.

## Data usage

Source tables: samples.bakehouse.sales_suppliers, samples.bakehouse.sales_franchises

sales_franchises.supplierID joins sales_suppliers.supplierID; attributes name, ingredient, continent, city, district, size, approved.
