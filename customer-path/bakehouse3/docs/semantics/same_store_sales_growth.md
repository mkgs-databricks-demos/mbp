---
term: Same-Store Sales Growth
synonyms: [comparable sales, comp sales, like-for-like sales, SSS]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Revenue Growth, Franchise]
sources: ['https://corporatefinanceinstitute.com/resources/accounting/same-store-sales/', 'https://www.sec.gov/Archives/edgar/data/63908/000006390817000046/exhibit992-9302017.htm']
---
## Definition

Sales growth computed only over stores open in both compared periods: ((current same-store sales / prior same-store sales) - 1) x 100 ([Same-Store Sales - CFI](https://corporatefinanceinstitute.com/resources/accounting/same-store-sales/)); restaurant filings require at least thirteen months of operation ([SEC filing exhibit 99.2](https://www.sec.gov/Archives/edgar/data/63908/000006390817000046/exhibit992-9302017.htm)).

## Business context

Separates organic growth from new-unit growth.

## Data usage

Source tables: samples.bakehouse.sales_transactions, samples.bakehouse.sales_franchises

Proxy: comparable set = franchises with transactions in both periods (no store open date available).

sum(totalPrice) over comparable franchises, period p vs p-1.
