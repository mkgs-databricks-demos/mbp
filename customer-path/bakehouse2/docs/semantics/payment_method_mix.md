---
term: Payment Method Mix
synonyms: [tender mix, payment mix, payment type share]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Transaction Count, Gross Sales Revenue]
sources: ['https://cdn.nrf.com/sites/default/files/2024-05/Adyen%20Index%20_%20Retail%202024%20_%20US.pdf', 'https://www.frbservices.org/news/research/2024-diary-of-consumer-payment-choice/']
values_from_eda: true
---
## Definition

Share of transactions (or sales value) paid with each payment method ([Adyen Index: Retail 2024](https://cdn.nrf.com/sites/default/files/2024-05/Adyen%20Index%20_%20Retail%202024%20_%20US.pdf)). US consumer payment shares are published by the [Federal Reserve Diary of Consumer Payment Choice](https://www.frbservices.org/news/research/2024-diary-of-consumer-payment-choice/).

## Business context

Drives payment processing cost and checkout planning.

## Data usage

Source tables: samples.bakehouse.sales_transactions

count(distinct transactionID) per paymentMethod / count(distinct transactionID); value share uses sum(totalPrice). Never use cardNumber.

## Values from EDA

values_from_eda: true

Columns: paymentMethod. Observed values come from the deep EDA profile.
