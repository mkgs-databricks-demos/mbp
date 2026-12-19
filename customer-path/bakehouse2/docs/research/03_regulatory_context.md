# 03 Regulatory Context — bakehouse_retail_sales

## Summary
The source is the Databricks `samples.bakehouse` sample dataset used in Databricks tutorials ([Build your first ETL pipeline](https://docs.databricks.com/aws/en/getting-started/starter-journey/build-first-pipeline); [Use Genie Code for data science](https://docs.databricks.com/gcp/en/notebooks/ds-agent)), so no regulator receives reports from it and there are no mandatory reporting metrics. No Databricks page found states that this dataset is synthetic, but Databricks labels other sample datasets as fictional ([PySpark basics](https://docs.databricks.com/aws/en/pyspark/basics)); treat it as sample data. Even so, its columns have the shape of regulated data: a card number column (payment card data under PCI DSS) and customer contact details (personal data under GDPR and CCPA). The modeled knowledge should treat these columns as sensitive by design.

## Findings

### Payment card data (PCI DSS v4.0.1)
* Requirement 3.4.1 covers display of the primary account number (PAN) on screens, receipts and reports: the PAN is masked when displayed, and a stored full PAN must be protected under Requirement 3.5.1 ([PCI SSC FAQ 1146](https://www.pcisecuritystandards.org/faqs/1146/)).
* No more than the BIN and the last four digits may be displayed without a documented business need ([PCI SSC FAQ 1492](https://www.pcisecuritystandards.org/faqs/1492/)).
* Implication: `sales_transactions.cardNumber` must never be a metric view dimension, Genie sample value or page example. Payment analysis uses `paymentMethod` only.

### Customer personal data (GDPR, CCPA/CPRA)
* GDPR Article 4(1) defines personal data as any information relating to an identified or identifiable natural person, including names, identification numbers and location data ([Regulation (EU) 2016/679](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A32016R0679)).
* The California CCPA defines personal information as information that identifies, relates to or could reasonably be linked with a consumer or household, and lists financial account and card numbers as sensitive personal information ([CCPA | California Attorney General](https://www.oag.ca.gov/privacy/ccpa)).
* Implication: `sales_customers.first_name`, `last_name`, `email_address`, `phone_number`, `address` and `postal_zip_code` are direct identifiers; analysis should aggregate by `city`, `state`, `country`, `continent` and `gender`, not expose individuals.

### Franchise regulation
* The FTC Franchise Rule governs disclosure to prospective franchisees (the FDD with 23 items), not store sales reporting ([Franchise Rule | Federal Trade Commission](https://www.ftc.gov/legal-library/browse/rules/franchise-rule)). No required sales metric follows from it for this data.

## Relevance to the source tables
| Finding | Table / column | How it is used (measure, dimension, filter, page) |
|---|---|---|
| PAN masking | `sales_transactions.cardNumber` | excluded from dimensions, measures and examples |
| Personal data | `sales_customers.first_name`, `last_name`, `email_address`, `phone_number`, `address`, `postal_zip_code` | excluded from dimensions; distinct counts only |
| Aggregate geography | `sales_customers.city`, `state`, `country`, `continent` | allowed dimensions |
| Tender type | `sales_transactions.paymentMethod` | allowed dimension for payment mix |

## Open questions
* Should `gender` be exposed as a dimension? It is personal data under GDPR when linked to a person; aggregate use is low risk, but it is an owner decision.
* Owner to confirm column masks or tags on the source columns if the pattern is reused with real data.

## Sources
1. [PCI Security Standards Council FAQ 1146 (masking vs truncation)](https://www.pcisecuritystandards.org/faqs/1146/) — PCI SSC, PCI DSS v4.0.1
2. [PCI Security Standards Council FAQ 1492 (PAN display)](https://www.pcisecuritystandards.org/faqs/1492/) — PCI SSC
3. [Regulation (EU) 2016/679 (General Data Protection Regulation)](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A32016R0679) — EUR-Lex, 2016
4. [California Consumer Privacy Act (CCPA) | California Attorney General](https://www.oag.ca.gov/privacy/ccpa) — State of California DOJ
5. [Franchise Rule | Federal Trade Commission](https://www.ftc.gov/legal-library/browse/rules/franchise-rule) — FTC
6. [Build your first ETL pipeline](https://docs.databricks.com/aws/en/getting-started/starter-journey/build-first-pipeline) — Databricks documentation
7. [Use Genie Code for data science](https://docs.databricks.com/gcp/en/notebooks/ds-agent) — Databricks documentation
8. [PySpark basics](https://docs.databricks.com/aws/en/pyspark/basics) — Databricks documentation
