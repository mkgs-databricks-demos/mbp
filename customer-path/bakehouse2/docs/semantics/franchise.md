---
term: Franchise
synonyms: [store, franchise location, outlet, franchisee]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Sales per Store, Supplier]
sources: ['https://www.ftc.gov/legal-library/browse/advisory-opinions/advisory-opinion-95-8', 'https://www.franchise.org/franchising-overview/what-is-a-franchise/']
values_from_eda: true
---
## Definition

A continuing relationship in which a franchisee operates under the franchisor's trademark with the franchisor's control or assistance, for a required payment ([FTC Advisory Opinion 95-8](https://www.ftc.gov/legal-library/browse/advisory-opinions/advisory-opinion-95-8); [IFA](https://www.franchise.org/franchising-overview/what-is-a-franchise/)).

## Business context

Stores are the unit of network performance and supplier assignment.

## Data usage

Source tables: samples.bakehouse.sales_franchises

franchiseID, name, city, district, zipcode, country, size, latitude, longitude, supplierID; joins samples.bakehouse.sales_transactions on franchiseID.

## Values from EDA

values_from_eda: true

Columns: size. Observed values come from the deep EDA profile.
