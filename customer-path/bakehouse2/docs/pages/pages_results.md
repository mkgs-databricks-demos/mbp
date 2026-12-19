# UC Pages Results (bakehouse_retail_sales)

* Session 07, wave 4, build run `776400573968368`, 2026-12-19
* Live upsert: `upsert_pages(..., domain_id=pages_domain_id, dry_run=False, status="DRAFT")`, SDK 0.2.0
* Domain: `domains/03bc5dd2-aefe-4081-acc3-570eb6e6c78b` (`sdk_config.json` `pages_domain_id`). No domain or subdomain was created; the subdomain column is the glossary term's `subdomain` field.
* `pages_publish` mode: `off` (`features.previews.pages_publish`), so every page stays DRAFT and `docs/previews/pages_publish.md` is not written. No page was certified.
* Result: 22 terms, 22 created, 0 updated, 0 unchanged, 0 errors.
* Metric views are in schema `${target_catalog}.${target_schema}` (dev: `hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology`). Each page body's Data usage has a `Metric views:` line with the full names.
* Verified after the write with `GET /api/2.0/knowledge/pages/{id}` for every page: title matches, `state` DRAFT, `domain` is the target domain, and the body contains `Metric views:` with every linked view.

| Term | Action | Page id | Status | Domain / subdomain | Linked metric views | Error |
|---|---|---|---|---|---|---|
| Active Customers | created | `c2fc1e65-a593-4b1d-b8c9-6f156059e40a` | DRAFT | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Approved Supplier Share | created | `3875f351-05a3-4f12-8ac4-4a3c37bcf5c7` | DRAFT | bakehouse_retail_sales / supply | mv_bakehouse_retail_sales_supplier_coverage | none |
| Average Transaction Value | created | `935642e3-5b2c-4078-9c96-d514d04b347f` | DRAFT | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Average Unit Price | created | `5e08e71e-d18b-415a-94c7-c2c00539e0c2` | DRAFT | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Customer | created | `3e5f0154-0a0f-421e-984a-ae71b623a6fb` | DRAFT | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity | none |
| Customer Retention Rate | created | `f70290d5-e9c6-45b7-a929-0581921856fc` | DRAFT | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Franchise | created | `df7c8708-a695-4636-aa2f-27b356f630ec` | DRAFT | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | none |
| Gross Sales Revenue | created | `264397dc-ca5d-4194-a864-9854288a3877` | DRAFT | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Payment Method Mix | created | `fbbd7859-68c5-47a1-97e0-0c587d74644a` | DRAFT | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Point of Sale Transaction | created | `77806417-5d15-40ee-b5e6-79df69e68514` | DRAFT | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Product | created | `cd38f844-7e3a-46bf-a32e-0a9aea6c274d` | DRAFT | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Product Sales Mix | created | `aaab94c5-ea25-41e0-90fc-9f3c6fcdc313` | DRAFT | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Purchase Frequency | created | `b0d504b8-cd39-4410-90f8-b4dd39fc46df` | DRAFT | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Repeat Purchase Rate | created | `32ce7c4a-fcef-4a5b-a3c9-c70ae215ac48` | DRAFT | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Revenue per Customer | created | `5cce79a0-eb69-4d26-a03f-3ed78bbd03a6` | DRAFT | bakehouse_retail_sales / customer | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Sales per Store | created | `6c5987e8-5408-4e25-9f54-1782f2f55e8a` | DRAFT | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | none |
| Same-Store Sales Growth | created | `d300489c-8fb0-4b71-b174-f2340edc5804` | DRAFT | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | none |
| Supplier | created | `66ba254c-60fd-4d58-9f87-1df879616bcb` | DRAFT | bakehouse_retail_sales / supply | mv_bakehouse_retail_sales_supplier_coverage | none |
| Supplier Coverage | created | `3c6a0541-d7ef-4773-af35-8c4327b64ccb` | DRAFT | bakehouse_retail_sales / supply | mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage | none |
| Transaction Count | created | `82fd5c9a-75ef-4755-a8ad-fd68e7c32b8b` | DRAFT | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Units per Transaction | created | `bee8de88-5a0a-40a3-8fcf-ec54726169a2` | DRAFT | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
| Units Sold | created | `bd7433dd-65a2-4272-87fb-059db8fd1f18` | DRAFT | bakehouse_retail_sales / sales | mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales | none |
