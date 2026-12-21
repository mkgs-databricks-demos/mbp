---
term: Sales Transaction
synonyms: [transaction, sale, ticket, receipt line]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Revenue, Units Sold, Payment Method]
sources: ['https://ref.gs1.org/glossary/']
---
## Definition

A retail selling event at the point of sale in which ownership of goods passes to a customer in exchange for value; POS systems record each transaction ([GS1 Glossary](https://ref.gs1.org/glossary/)).

## Business context

The atomic fact of franchise sales reporting. Transaction counts drive traffic, average ticket and basket metrics used by franchisors and franchisees.

## Data usage

Source tables: samples.bakehouse.sales_transactions

One row per transactionID. Transaction count = count(distinct transactionID). Each row carries one product, so a row is also a line; confirm in EDA whether a transactionID can repeat across products.
