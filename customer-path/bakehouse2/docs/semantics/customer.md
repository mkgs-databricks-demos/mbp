---
term: Customer
synonyms: [buyer, shopper, consumer]
domain: bakehouse_retail_sales
subdomain: customer
related_terms: [Active Customers, Revenue per Customer]
sources: ['https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A32016R0679']
values_from_eda: true
---
## Definition

A person who buys at a franchise. Customer names and contact details are personal data under GDPR Article 4(1) ([Regulation (EU) 2016/679](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A32016R0679)).

## Business context

Basis for reach, frequency and loyalty analysis; analyze in aggregate only.

## Data usage

Source tables: samples.bakehouse.sales_customers

customerID; aggregate by city, state, country, continent, gender. Do not expose first_name, last_name, email_address, phone_number, address, postal_zip_code.

## Values from EDA

values_from_eda: true

Columns: gender, continent. Observed values come from the deep EDA profile.
