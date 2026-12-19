---
term: Same-Store Sales Growth
synonyms: [comparable store sales, comps, like-for-like sales growth]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Sales per Store, Franchise]
sources: ['https://www.wallstreetprep.com/knowledge/same-store-sales/']
---
## Definition

(Current period same-store sales / prior period same-store sales) - 1, over stores comparable in both periods ([Wall Street Prep](https://www.wallstreetprep.com/knowledge/same-store-sales/)).

## Business context

Separates organic growth from growth by opening stores.

## Data usage

Source tables: samples.bakehouse.sales_transactions, samples.bakehouse.sales_franchises

Proxy: comparable stores are franchises with transactions in both periods (no store open dates in the data).

(sum(totalPrice) current / sum(totalPrice) prior) - 1 over the comparable franchiseID set.
