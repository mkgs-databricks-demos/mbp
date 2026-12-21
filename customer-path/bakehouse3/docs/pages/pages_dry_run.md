# UC Pages Dry Run (session 07, wave 4)

Build run 491469137478902. `genie_ontology_modeled_knowledge_sdk.pages.upsert_pages(terms, RestPagesClient(ws), domain_id=<pages_domain_id>, dry_run=True)` with SDK 0.2.3 (installed wheel). Domain: `sdk_config.json` `pages_domain_id`.

* Terms parsed: 24 from `docs/semantics/` (`docs/context/glossary_candidates/` does not exist, so no merge was needed).
* Metric views linked from the registered views in `docs/registration/registration_results.md` (source tables from each metric view YAML `source` and `joins`, `${source_catalog}.${source_schema}` = `samples.bakehouse`).
* Planned: 13 creates, 11 updates (pages already in the domain, matched by title), 0 errors.
* "Other-domain same-title pages" are pages with the same title in other domains. They are reported only; the upsert never reads or writes them.

| Term | Planned action | Existing page id | Subdomain | Changed fields | Metric views | Other-domain same-title pages |
| --- | --- | --- | --- | --- | --- | --- |
| Active Customers | updated | c2fc1e65-a593-4b1d-b8c9-6f156059e40a | customer | description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 0 |
| Approved Supplier | created | - | supply | display_name, description, synonyms, body | mv_bakehouse_retail_sales_supplier_coverage | 1 |
| Average Transaction Value | updated | 935642e3-5b2c-4078-9c96-d514d04b347f | sales | description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Average Unit Price | updated | 5e08e71e-d18b-415a-94c7-c2c00539e0c2 | sales | description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 0 |
| Customer | updated | 3e5f0154-0a0f-421e-984a-ae71b623a6fb | customer | description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 15 |
| Franchise | updated | df7c8708-a695-4636-aa2f-27b356f630ec | sales | description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | 2 |
| Franchise Sales per Location | created | - | sales | display_name, description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | 0 |
| Franchise Size | created | - | sales | display_name, description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | 0 |
| Ingredient | created | - | supply | display_name, description, synonyms, body | mv_bakehouse_retail_sales_supplier_coverage | 0 |
| Payment Card Number | created | - | sales | display_name, description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 0 |
| Payment Method | created | - | sales | display_name, description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 3 |
| Payment Mix Share | created | - | sales | display_name, description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 0 |
| Product Mix | created | - | sales | display_name, description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Purchase Frequency | updated | b0d504b8-cd39-4410-90f8-b4dd39fc46df | customer | description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Repeat Customer Rate | created | - | customer | display_name, description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Revenue | created | - | sales | display_name, description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 12 |
| Revenue Growth | created | - | sales | display_name, description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Sales Transaction | created | - | sales | display_name, description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Same-Store Sales Growth | updated | d300489c-8fb0-4b71-b174-f2340edc5804 | sales | description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | 0 |
| Supplier | updated | 66ba254c-60fd-4d58-9f87-1df879616bcb | supply | description, synonyms, body | mv_bakehouse_retail_sales_supplier_coverage, mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 7 |
| Supplier Coverage | updated | 3c6a0541-d7ef-4773-af35-8c4327b64ccb | supply | description, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | 1 |
| Unit Price | created | - | sales | display_name, description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Units per Transaction | updated | bee8de88-5a0a-40a3-8fcf-ec54726169a2 | sales | description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Units Sold | updated | bd7433dd-65a2-4272-87fb-059db8fd1f18 | sales | description, synonyms, body | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 2 |

Metric view names are short; the page bodies carry full names in the `${target_catalog}.${target_schema}` resolved from `docs/registration/resolved_target.json`.
