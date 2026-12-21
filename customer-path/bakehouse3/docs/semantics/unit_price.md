---
term: Unit Price
synonyms: [price, list price, item price]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Average Unit Price, Revenue]
sources: ['https://ref.gs1.org/voc/Product']
---
## Definition

The price charged for one unit of a product; a product is any item that may be priced, ordered or invoiced ([Product - GS1 Web Vocabulary](https://ref.gs1.org/voc/Product)).

## Business context

Used to monitor pricing consistency across franchise locations.

## Data usage

Source tables: samples.bakehouse.sales_transactions

unitPrice per row. Expect totalPrice = quantity * unitPrice; EDA to confirm.
