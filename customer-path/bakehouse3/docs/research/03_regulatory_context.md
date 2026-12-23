# 03 Regulatory Context — bakehouse_retail_sales

## Summary
The source data is a simulated sample dataset ([Tutorial: 3 Free Databricks Analytics Projects - Databricks Blog](https://www.databricks.com/blog/tutorial-3-free-databricks-analytics-projects-you-can-do-afternoon)), so no regulator governs it. The rules below apply to real franchise sales data with the same shape and should shape modeling choices: card numbers fall under PCI DSS, customer contact fields under consumer privacy law, and published per-store sales figures under the FTC Franchise Rule. No regulation mandates specific sales KPIs for retail franchises.

## Findings

### Payment card data: PCI DSS v4.0.1
PCI DSS v4.0.1 is the current version of the PCI Data Security Standard; it is a limited revision of v4.0 with no new or deleted requirements ([Just Published: PCI DSS v4.0.1 - PCI SSC](https://blog.pcisecuritystandards.org/just-published-pci-dss-v4-0-1)). A column holding card numbers is cardholder data: keep it out of metric views, Genie Agents and pages.

### Franchise disclosures: FTC Franchise Rule, Item 19
The Franchise Rule requires franchisors to give prospective franchisees a disclosure document with 23 items; any financial performance representation (for example sales per location) must appear in Item 19 and have a reasonable basis ([Franchise Rule - FTC](https://www.ftc.gov/legal-library/browse/rules/franchise-rule); [Franchise Rule Compliance Guide - FTC](https://www.ftc.gov/system/files/documents/plain-language/bus70-franchise-rule-compliance-guide.pdf)). Sales-per-location metrics are internal analytics, not Item 19 representations, unless a franchisor publishes them.

### Customer personal data: CCPA/CPRA and GDPR
The CCPA gives California consumers control over personal information collected about them, and the CPRA amendments took effect January 1, 2023 ([CCPA - California Office of the Attorney General](https://oag.ca.gov/privacy/ccpa)). The GDPR governs processing of personal data of people in the EU, including transparency and notice obligations ([Regulation (EU) 2016/679 - EUR-Lex](https://eur-lex.europa.eu/eli/reg/2016/679)). Names, email addresses, phone numbers and street addresses are personal data; analytical models should aggregate at city/state/country and use the customer id only for distinct counts.

### Mandatory reporting metrics
not found: no regulation in the sources above prescribes specific retail sales KPIs.

## Relevance to the source tables
| Finding | Table / column | How it is used (measure, dimension, filter, page) |
|---|---|---|
| PCI DSS cardholder data | `samples.bakehouse.sales_transactions.cardNumber` | excluded from measures and dimensions; glossary term marked sensitive |
| Consumer privacy (CCPA/GDPR) | `samples.bakehouse.sales_customers.first_name`, `last_name`, `email_address`, `phone_number`, `address`, `postal_zip_code` | excluded; geography (city, state, country, continent) allowed as dimensions |
| Customer id | `sales_transactions.customerID` | distinct-count measures only |
| FTC Item 19 | `sales_franchises` + `sales_transactions.totalPrice` | context on the Franchise Sales per Location page |

## Open questions
* Owner to confirm whether `gender` may be used as a segmentation dimension. Approved by the owner on 2026-12-23: aggregate segmentation only (Customer Gender in the customer activity view); customer-level personal data stays excluded.
* Owner to confirm the masking policy for `cardNumber` and customer PII if this model is reused on real data.

## Sources
1. [Just Published: PCI DSS v4.0.1](https://blog.pcisecuritystandards.org/just-published-pci-dss-v4-0-1) — PCI Security Standards Council, 2024
2. [Franchise Rule](https://www.ftc.gov/legal-library/browse/rules/franchise-rule) — US Federal Trade Commission
3. [Franchise Rule Compliance Guide](https://www.ftc.gov/system/files/documents/plain-language/bus70-franchise-rule-compliance-guide.pdf) — US Federal Trade Commission
4. [California Consumer Privacy Act (CCPA)](https://oag.ca.gov/privacy/ccpa) — California Office of the Attorney General
5. [Regulation (EU) 2016/679 (GDPR)](https://eur-lex.europa.eu/eli/reg/2016/679) — EUR-Lex
6. [Tutorial: 3 Free Databricks Analytics Projects You Can Do In An Afternoon](https://www.databricks.com/blog/tutorial-3-free-databricks-analytics-projects-you-can-do-afternoon) — Databricks
