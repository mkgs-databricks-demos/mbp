# UC Pages Dry Run (bakehouse_retail_sales)

* Session 07, wave 4, build run `776400573968368`, 2026-12-19
* SDK `genie_ontology_modeled_knowledge_sdk` 0.2.0 (installed wheel), `upsert_pages(terms, RestPagesClient(ws), domain_id=pages_domain_id, dry_run=True)`
* Domain: `sdk_config.json` `pages_domain_id` = `domains/03bc5dd2-aefe-4081-acc3-570eb6e6c78b`
* Terms: 22 parsed from `docs/semantics/` (`docs/context/glossary_candidates/` does not exist, so nothing merged)
* Result: 22 planned creates, 0 updates, 0 errors. No page with these titles exists in the domain yet.

`collision_other_domain` means pages with the same title exist in other Discover domains. They are reported only; the upsert never reads or writes pages outside the target domain.

| Term | Planned action | Note | Same-title pages in other domains |
|---|---|---|---|
| Active Customers | created | - | 0 |
| Approved Supplier Share | created | - | 0 |
| Average Transaction Value | created | collision_other_domain | 1 |
| Average Unit Price | created | - | 0 |
| Customer | created | collision_other_domain | 15 |
| Customer Retention Rate | created | - | 0 |
| Franchise | created | collision_other_domain | 2 |
| Gross Sales Revenue | created | - | 0 |
| Payment Method Mix | created | collision_other_domain | 2 |
| Point of Sale Transaction | created | - | 0 |
| Product | created | collision_other_domain | 6 |
| Product Sales Mix | created | - | 0 |
| Purchase Frequency | created | collision_other_domain | 1 |
| Repeat Purchase Rate | created | collision_other_domain | 1 |
| Revenue per Customer | created | collision_other_domain | 2 |
| Sales per Store | created | - | 0 |
| Same-Store Sales Growth | created | - | 0 |
| Supplier | created | collision_other_domain | 7 |
| Supplier Coverage | created | collision_other_domain | 1 |
| Transaction Count | created | - | 0 |
| Units per Transaction | created | collision_other_domain | 1 |
| Units Sold | created | collision_other_domain | 2 |
