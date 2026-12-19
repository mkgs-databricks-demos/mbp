---
term: Point of Sale Transaction
synonyms: [POS transaction, sale, ticket, receipt]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Transaction Count, Average Transaction Value]
sources: ['https://www.nist.gov/system/files/documents/2024/06/25/2024%20OWM%20Annual%20S%26T%20Analysis-20240625.pdf']
---
## Definition

A sale recorded at the checkout point where price is read and recorded ([NIST 2024 S&T Annual Analysis](https://www.nist.gov/system/files/documents/2024/06/25/2024%20OWM%20Annual%20S%26T%20Analysis-20240625.pdf)).

## Business context

The grain of the sales fact; every sales KPI aggregates transactions.

## Data usage

Source tables: samples.bakehouse.sales_transactions

One row per transactionID, with dateTime, product, quantity, unitPrice, totalPrice, paymentMethod.
