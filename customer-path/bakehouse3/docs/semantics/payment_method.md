---
term: Payment Method
synonyms: [tender type, payment type, payment instrument]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Payment Mix Share, Sales Transaction]
sources: ['https://support.toasttab.com/en/article/Sales-Reports-Overview', 'https://www.frbservices.org/wp-content/uploads/2025-diary-of-consumer-payment-choice.pdf']
values_from_eda: true
---
## Definition

The instrument used to settle a transaction (for example cash or card); POS sales reports break sales down by payment method ([Sales Reports Overview - Toast](https://support.toasttab.com/en/article/Sales-Reports-Overview)).

## Business context

Payment mix affects processing cost and cash handling; card use dominates US in-person payments ([2025 Findings from the Diary of Consumer Payment Choice](https://www.frbservices.org/wp-content/uploads/2025-diary-of-consumer-payment-choice.pdf)).

## Data usage

Source tables: samples.bakehouse.sales_transactions

paymentMethod (dimension). Code values are confirmed in EDA, not here.

## Values from EDA

Columns: paymentMethod
