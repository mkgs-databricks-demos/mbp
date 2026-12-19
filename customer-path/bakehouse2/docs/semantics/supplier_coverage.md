---
term: Supplier Coverage
synonyms: [franchises per supplier, supplier reach]
domain: bakehouse_retail_sales
subdomain: supply
related_terms: [Supplier, Franchise]
sources: ['https://www.franchise.org/franchising-overview/what-is-a-franchise/']
---
## Definition

Number of franchises served by each supplier; each franchise sources from one supplier in this domain ([IFA](https://www.franchise.org/franchising-overview/what-is-a-franchise/) on franchisor supplier standards).

## Business context

Shows supplier concentration risk across the network.

## Data usage

Source tables: samples.bakehouse.sales_franchises, samples.bakehouse.sales_suppliers

Proxy: domain convention (one supplier per franchise), not a published formula.

count(distinct franchiseID) per supplierID.
