# UC Pages Dry Run (session 07, wave 4)

Build run 457528214461507 (re-run; the pages were created in build run 491469137478902). `genie_ontology_modeled_knowledge_sdk.pages.upsert_pages(terms, RestPagesClient(ws), domain_id=<pages_domain_id>, dry_run=True)` with SDK 0.2.3 (installed wheel). Domain: `sdk_config.json` `pages_domain_id`.

* Terms parsed: 24 from `docs/semantics/` (`docs/context/glossary_candidates/` does not exist, so no merge was needed).
* Metric views linked from the registered views in `docs/registration/registration_results.md` (source tables from each metric view YAML `source` and `joins`, `${source_catalog}.${source_schema}` = `samples.bakehouse`).
* Planned: 0 creates, 3 updates (body only), 21 unchanged, 0 errors. All 24 pages already exist in the domain (matched by title).
* "Other-domain same-title pages" are pages with the same title in other domains. They are reported only; the upsert never reads or writes them.

| Term | Planned action | Existing page id | Subdomain | Changed fields | Metric views | Other-domain same-title pages |
| --- | --- | --- | --- | --- | --- | --- |
| Active Customers | unchanged | c2fc1e65-a593-4b1d-b8c9-6f156059e40a | customer | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 0 |
| Approved Supplier | updated | 7ac93e54-e89c-4b53-9412-23eb30416de2 | supply | body | mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | 1 |
| Average Transaction Value | unchanged | 935642e3-5b2c-4078-9c96-d514d04b347f | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Average Unit Price | unchanged | 5e08e71e-d18b-415a-94c7-c2c00539e0c2 | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 0 |
| Customer | unchanged | 3e5f0154-0a0f-421e-984a-ae71b623a6fb | customer | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 15 |
| Franchise | unchanged | df7c8708-a695-4636-aa2f-27b356f630ec | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | 2 |
| Franchise Sales per Location | unchanged | da2aafff-3fc9-4a17-b5c3-1b5ae0e92aa7 | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | 0 |
| Franchise Size | unchanged | f7d346c6-9451-4300-892c-eb286e7f4677 | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | 0 |
| Ingredient | updated | 82fb6f26-40f7-4f7e-af5a-96af0d2f9a18 | supply | body | mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | 0 |
| Payment Card Number | unchanged | e242d6fc-5991-457b-bdd9-3a13a5046ea3 | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 0 |
| Payment Method | unchanged | f367c5f2-2c6d-4754-93bc-920dcaed94bf | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 3 |
| Payment Mix Share | unchanged | ac0091dd-19ac-41f1-9c2d-e589b66c657f | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 0 |
| Product Mix | unchanged | debf3fb4-75f6-4d0f-b2a2-a2e81bb1e823 | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Purchase Frequency | unchanged | b0d504b8-cd39-4410-90f8-b4dd39fc46df | customer | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Repeat Customer Rate | unchanged | deebcbf8-5493-4b63-8484-763163cc06cf | customer | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Revenue | unchanged | 1339f4e8-2c92-4649-ad50-70428130a5f5 | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 12 |
| Revenue Growth | unchanged | a2bf6b7a-a4ad-4d9b-a1a5-02ed78a202e2 | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Sales Transaction | unchanged | f950b24b-49e6-4fe0-86e5-019fce733847 | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Same-Store Sales Growth | unchanged | d300489c-8fb0-4b71-b174-f2340edc5804 | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | 0 |
| Supplier | updated | 66ba254c-60fd-4d58-9f87-1df879616bcb | supply | body | mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage, mv_bakehouse_retail_sales_customer_activity | 7 |
| Supplier Coverage | unchanged | 3c6a0541-d7ef-4773-af35-8c4327b64ccb | supply | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | 1 |
| Unit Price | unchanged | 1069db3f-bcfd-4c8c-a02e-c638141dab15 | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Units per Transaction | unchanged | bee8de88-5a0a-40a3-8fcf-ec54726169a2 | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 1 |
| Units Sold | unchanged | bd7433dd-65a2-4272-87fb-059db8fd1f18 | sales | - | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | 2 |

Metric view names are short; the page bodies carry full names in the `${target_catalog}.${target_schema}` resolved from `docs/registration/resolved_target.json`.
