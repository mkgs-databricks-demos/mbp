---
term: Customer
synonyms: [shopper, guest, buyer, consumer]
domain: bakehouse_retail_sales
subdomain: customer
related_terms: [Active Customers, Repeat Customer Rate]
sources: ['https://ref.gs1.org/glossary/', 'https://oag.ca.gov/privacy/ccpa']
sensitive: true
---
## Definition

The party that acquires goods at the point of sale in exchange for value ([GS1 Glossary](https://ref.gs1.org/glossary/)). Customer records hold personal information covered by privacy law ([CCPA - California OAG](https://oag.ca.gov/privacy/ccpa)).

## Business context

Customer attributes (city, state, country, continent, gender) support segmentation; names, email, phone and address are personal data and should not be exposed in reporting. The owner approved gender as a segmentation dimension on 2026-12-23 (Customer Gender in the customer activity view, recorded values 'female' and 'male').

## Data usage

Source tables: samples.bakehouse.sales_customers, samples.bakehouse.sales_transactions

customerID joins sales_transactions to sales_customers.
