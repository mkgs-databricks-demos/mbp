---
term: Revenue Growth
synonyms: [sales growth, YoY growth, period-over-period growth]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Revenue, Same-Store Sales Growth]
sources: ['https://corporatefinanceinstitute.com/resources/accounting/same-store-sales/']
---
## Definition

(Current period revenue - prior period revenue) / prior period revenue x 100, the standard percentage-change structure ([Same-Store Sales - CFI](https://corporatefinanceinstitute.com/resources/accounting/same-store-sales/)).

## Business context

Tracks momentum for executives; compare like periods.

## Data usage

Source tables: samples.bakehouse.sales_transactions

(sum(totalPrice) in period p - sum(totalPrice) in p-1) / sum(totalPrice) in p-1, periods cut on dateTime.
