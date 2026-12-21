# UC Pages Results (session 07, wave 4)

Build run 491469137478902. SDK 0.2.3 (installed wheel). Domain: `sdk_config.json` `pages_domain_id` (existing Discover domain; no domain was created). Subdomain is the term's `subdomain` front matter (from `docs/research/05_domain_subdomain_proposal.md`); pages are attached to the domain only.

* Live upsert: `upsert_pages(..., domain_id=<pages_domain_id>, dry_run=False, status="DRAFT")`: 13 created, 11 updated, 0 errors. Every page was written as DRAFT.
* Publishing: `pages_publish` requested `apply`; `previews.probe_manage_pages` = `enabled` (list pages 200), so `publish_plan` stayed `apply` and `apply_publish` published 24 pages with no warnings and no requests. Preview: `docs/previews/pages_publish.md`.
* No page was certified (certification is listed only as a curator suggestion).
* Verified afterwards by `GET /api/2.0/knowledge/pages/{id}` for every page: state PUBLISHED, domain = `pages_domain_id`, `display_name` = term, Data usage has a `Metric views:` line naming every linked view's full name.

Metric view full names are `${target_catalog}.${target_schema}.<view>` with the dev values from `docs/registration/resolved_target.json`.

| Term | Action | Page id | Status | Domain / subdomain | Linked metric views | Error |
| --- | --- | --- | --- | --- | --- | --- |
| Active Customers | updated | c2fc1e65-a593-4b1d-b8c9-6f156059e40a | PUBLISHED | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Approved Supplier | created | 7ac93e54-e89c-4b53-9412-23eb30416de2 | PUBLISHED | bakehouse_retail_sales / supply | mv_bakehouse_retail_sales_supplier_coverage | |
| Average Transaction Value | updated | 935642e3-5b2c-4078-9c96-d514d04b347f | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Average Unit Price | updated | 5e08e71e-d18b-415a-94c7-c2c00539e0c2 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Customer | updated | 3e5f0154-0a0f-421e-984a-ae71b623a6fb | PUBLISHED | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Franchise | updated | df7c8708-a695-4636-aa2f-27b356f630ec | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | |
| Franchise Sales per Location | created | da2aafff-3fc9-4a17-b5c3-1b5ae0e92aa7 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | |
| Franchise Size | created | f7d346c6-9451-4300-892c-eb286e7f4677 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | |
| Ingredient | created | 82fb6f26-40f7-4f7e-af5a-96af0d2f9a18 | PUBLISHED | bakehouse_retail_sales / supply | mv_bakehouse_retail_sales_supplier_coverage | |
| Payment Card Number | created | e242d6fc-5991-457b-bdd9-3a13a5046ea3 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Payment Method | created | f367c5f2-2c6d-4754-93bc-920dcaed94bf | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Payment Mix Share | created | ac0091dd-19ac-41f1-9c2d-e589b66c657f | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Product Mix | created | debf3fb4-75f6-4d0f-b2a2-a2e81bb1e823 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Purchase Frequency | updated | b0d504b8-cd39-4410-90f8-b4dd39fc46df | PUBLISHED | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Repeat Customer Rate | created | deebcbf8-5493-4b63-8484-763163cc06cf | PUBLISHED | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Revenue | created | 1339f4e8-2c92-4649-ad50-70428130a5f5 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Revenue Growth | created | a2bf6b7a-a4ad-4d9b-a1a5-02ed78a202e2 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Sales Transaction | created | f950b24b-49e6-4fe0-86e5-019fce733847 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Same-Store Sales Growth | updated | d300489c-8fb0-4b71-b174-f2340edc5804 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | |
| Supplier | updated | 66ba254c-60fd-4d58-9f87-1df879616bcb | PUBLISHED | bakehouse_retail_sales / supply | mv_bakehouse_retail_sales_supplier_coverage, mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Supplier Coverage | updated | 3c6a0541-d7ef-4773-af35-8c4327b64ccb | PUBLISHED | bakehouse_retail_sales / supply | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | |
| Unit Price | created | 1069db3f-bcfd-4c8c-a02e-c638141dab15 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Units per Transaction | updated | bee8de88-5a0a-40a3-8fcf-ec54726169a2 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |
| Units Sold | updated | bd7433dd-65a2-4272-87fb-059db8fd1f18 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | |

The 11 updated pages already existed in the domain under the same titles before this run (matched by title within the domain only; no page in another domain was read for update or written).
