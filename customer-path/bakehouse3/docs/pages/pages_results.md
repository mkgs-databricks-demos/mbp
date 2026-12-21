# UC Pages Results (session 07, wave 4)

Build run 457528214461507 (re-run after session 06 re-registered the metric views in mv_relationships apply mode; earlier run 491469137478902 created the pages). SDK 0.2.3 (installed wheel). Domain: `sdk_config.json` `pages_domain_id` (existing Discover domain; no domain was created). Subdomain is the term's `subdomain` front matter (from `docs/research/05_domain_subdomain_proposal.md`); pages are attached to the domain only.

* Live upsert: `upsert_pages(..., domain_id=<pages_domain_id>, dry_run=False, status="DRAFT")`: 0 created, 3 updated (body only: Data usage metric view links), 21 unchanged, 0 errors. The SDK writes no new page as anything but DRAFT; updates of existing pages keep their current state.
* Publishing: `pages_publish` requested `apply` (`config.resolve_modes` reports probe `unknown` from `capabilities.json` and would fall back to suggest); the live `previews.probe_manage_pages` = `enabled` (list pages 200), so `publish_plan` stayed `apply`. `apply_publish`: 24 already published, 0 newly published, no warnings, no requests. Preview: `docs/previews/pages_publish.md`.
* No page was certified (certification is listed only as a curator suggestion).
* Verified afterwards by `GET /api/2.0/knowledge/pages/{id}` for every page: state PUBLISHED, domain = `pages_domain_id`, `display_name` = term, Data usage has a `Metric views:` line naming every linked view's full name.

Metric view full names are `${target_catalog}.${target_schema}.<view>` with the dev values from `docs/registration/resolved_target.json`.

| Term | Action | Page id | Status | Domain / subdomain | Linked metric views | Error |
| --- | --- | --- | --- | --- | --- | --- |
| Active Customers | unchanged | c2fc1e65-a593-4b1d-b8c9-6f156059e40a | PUBLISHED | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Approved Supplier | updated | 7ac93e54-e89c-4b53-9412-23eb30416de2 | PUBLISHED | bakehouse_retail_sales / supply | mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | none |
| Average Transaction Value | unchanged | 935642e3-5b2c-4078-9c96-d514d04b347f | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Average Unit Price | unchanged | 5e08e71e-d18b-415a-94c7-c2c00539e0c2 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Customer | unchanged | 3e5f0154-0a0f-421e-984a-ae71b623a6fb | PUBLISHED | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Franchise | unchanged | df7c8708-a695-4636-aa2f-27b356f630ec | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | none |
| Franchise Sales per Location | unchanged | da2aafff-3fc9-4a17-b5c3-1b5ae0e92aa7 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | none |
| Franchise Size | unchanged | f7d346c6-9451-4300-892c-eb286e7f4677 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | none |
| Ingredient | updated | 82fb6f26-40f7-4f7e-af5a-96af0d2f9a18 | PUBLISHED | bakehouse_retail_sales / supply | mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | none |
| Payment Card Number | unchanged | e242d6fc-5991-457b-bdd9-3a13a5046ea3 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Payment Method | unchanged | f367c5f2-2c6d-4754-93bc-920dcaed94bf | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Payment Mix Share | unchanged | ac0091dd-19ac-41f1-9c2d-e589b66c657f | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Product Mix | unchanged | debf3fb4-75f6-4d0f-b2a2-a2e81bb1e823 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Purchase Frequency | unchanged | b0d504b8-cd39-4410-90f8-b4dd39fc46df | PUBLISHED | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Repeat Customer Rate | unchanged | deebcbf8-5493-4b63-8484-763163cc06cf | PUBLISHED | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Revenue | unchanged | 1339f4e8-2c92-4649-ad50-70428130a5f5 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Revenue Growth | unchanged | a2bf6b7a-a4ad-4d9b-a1a5-02ed78a202e2 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Sales Transaction | unchanged | f950b24b-49e6-4fe0-86e5-019fce733847 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Same-Store Sales Growth | unchanged | d300489c-8fb0-4b71-b174-f2340edc5804 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | none |
| Supplier | updated | 66ba254c-60fd-4d58-9f87-1df879616bcb | PUBLISHED | bakehouse_retail_sales / supply | mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage, mv_bakehouse_retail_sales_customer_activity | none |
| Supplier Coverage | unchanged | 3c6a0541-d7ef-4773-af35-8c4327b64ccb | PUBLISHED | bakehouse_retail_sales / supply | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | none |
| Unit Price | unchanged | 1069db3f-bcfd-4c8c-a02e-c638141dab15 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Units per Transaction | unchanged | bee8de88-5a0a-40a3-8fcf-ec54726169a2 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Units Sold | unchanged | bd7433dd-65a2-4272-87fb-059db8fd1f18 | PUBLISHED | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |

All 24 pages already existed in the domain from build run 491469137478902 (matched by title within the domain only; no page in another domain was read for update or written). The 3 updated pages (Approved Supplier, Ingredient, Supplier) now also link `mv_bakehouse_retail_sales_sales`, which joins `sales_suppliers` through a nested join.
