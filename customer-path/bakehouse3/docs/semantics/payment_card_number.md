---
term: Payment Card Number
synonyms: [card number, PAN, primary account number]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Payment Method]
sources: ['https://blog.pcisecuritystandards.org/just-published-pci-dss-v4-0-1']
sensitive: true
---
## Definition

The primary account number of a payment card; cardholder data protected under PCI DSS v4.0.1 ([Just Published: PCI DSS v4.0.1](https://blog.pcisecuritystandards.org/just-published-pci-dss-v4-0-1)).

## Business context

Never expose as a dimension or measure; at most count distinct cards for analysis after masking.

## Data usage

Source tables: samples.bakehouse.sales_transactions

cardNumber: exclude from metric views and agent outputs.
