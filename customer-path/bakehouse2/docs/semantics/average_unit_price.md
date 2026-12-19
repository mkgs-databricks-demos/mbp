---
term: Average Unit Price
synonyms: [average selling price, ASP, price per item]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Units Sold, Gross Sales Revenue]
sources: ['https://nvlpubs.nist.gov/nistpubs/SpecialPublications/1181e2025/NIST.SP.1181e2025.html']
---
## Definition

Revenue divided by units sold; unit pricing is the cost per unit of measure ([NIST Unit Pricing Guide](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/1181e2025/NIST.SP.1181e2025.html)).

## Business context

Separates price effects from volume effects in revenue changes.

## Data usage

Source tables: samples.bakehouse.sales_transactions

sum(totalPrice) / sum(quantity); per-row list price is unitPrice.
