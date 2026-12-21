---
term: Payment Mix Share
synonyms: [payment mix, tender mix, card share, cash share]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Payment Method, Revenue]
sources: ['https://support.toasttab.com/en/article/Sales-Reports-Overview', 'https://www.frbservices.org/wp-content/uploads/2025-diary-of-consumer-payment-choice.pdf']
---
## Definition

The share of transactions (or sales value) settled by a given payment method in a period; Toast sales reports include payment-method breakdowns ([Sales Reports Overview - Toast](https://support.toasttab.com/en/article/Sales-Reports-Overview)).

## Business context

Benchmarked against national payment-choice studies ([2025 Findings from the Diary of Consumer Payment Choice](https://www.frbservices.org/wp-content/uploads/2025-diary-of-consumer-payment-choice.pdf)). Default basis: transaction count.

## Data usage

Source tables: samples.bakehouse.sales_transactions

count(distinct transactionID) where paymentMethod = m / count(distinct transactionID); value basis uses sum(totalPrice).
