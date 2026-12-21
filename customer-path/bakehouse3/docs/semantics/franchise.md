---
term: Franchise
synonyms: [store, location, outlet, unit, franchise store, franchisee]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Franchise Sales per Location, Supplier, Franchise Size]
sources: ['https://www.ftc.gov/legal-library/browse/rules/franchise-rule']
---
## Definition

A continuing commercial relationship in which a franchisee operates a business under the franchisor's trademark, with significant control or assistance from the franchisor and a required payment ([Franchise Rule - FTC](https://www.ftc.gov/legal-library/browse/rules/franchise-rule)).

## Business context

Each franchise location is the main unit of comparison for franchisors and field consultants.

## Data usage

Source tables: samples.bakehouse.sales_franchises, samples.bakehouse.sales_transactions

franchiseID joins sales_transactions to sales_franchises; attributes name, city, district, zipcode, country, size, latitude, longitude, supplierID.
