---
term: Approved Supplier Share
synonyms: [supplier approval rate, approved vendor share]
domain: bakehouse_retail_sales
subdomain: supply
related_terms: [Supplier, Supplier Coverage]
sources: ['https://www.franchise.org/franchising-overview/what-is-a-franchise/']
values_from_eda: true
---
## Definition

Share of suppliers holding approval under the franchisor's supplier standards ([IFA](https://www.franchise.org/franchising-overview/what-is-a-franchise/)).

## Business context

Compliance view of procurement.

## Data usage

Source tables: samples.bakehouse.sales_suppliers

Proxy: approval code meaning is set by EDA, not by a published standard.

count(distinct supplierID where approved is the approved code) / count(distinct supplierID).

## Values from EDA

values_from_eda: true

Columns: approved. Observed values come from the deep EDA profile; do not assume code meanings.
