# UC Pages Dry Run (bakehouse_retail_sales)

* Session 07, wave 4, build run `872999132933741` (re-run of run 1 from `w4_sync` on SDK 0.2.1), 2026-12-19. First dry run: build run `776400573968368` on SDK 0.2.0 (22 planned creates).
* SDK `genie_ontology_modeled_knowledge_sdk` 0.2.1 (installed wheel from `releases/0.2.1/`), `upsert_pages(terms, RestPagesClient(ws), domain_id=pages_domain_id, dry_run=True)`
* Domain: `sdk_config.json` `pages_domain_id` = `domains/03bc5dd2-aefe-4081-acc3-570eb6e6c78b`
* Terms: 22 parsed from `docs/semantics/` (`docs/context/glossary_candidates/` does not exist, so nothing merged)
* Result: 22 unchanged (`exists_in_domain`, no changed fields), 0 creates, 0 updates, 0 errors. Every term matches the page created by run `776400573968368` (same page ids).

`collision_other_domain` means pages with the same title exist in other Discover domains. They are reported only; the upsert never reads or writes pages outside the target domain.

| Term | Planned action | Note | Same-title pages in other domains |
|---|---|---|---|
| Active Customers | unchanged | - | 0 |
| Approved Supplier Share | unchanged | - | 0 |
| Average Transaction Value | unchanged | collision_other_domain | 1 |
| Average Unit Price | unchanged | - | 0 |
| Customer | unchanged | collision_other_domain | 15 |
| Customer Retention Rate | unchanged | - | 0 |
| Franchise | unchanged | collision_other_domain | 2 |
| Gross Sales Revenue | unchanged | - | 0 |
| Payment Method Mix | unchanged | collision_other_domain | 2 |
| Point of Sale Transaction | unchanged | - | 0 |
| Product | unchanged | collision_other_domain | 6 |
| Product Sales Mix | unchanged | - | 0 |
| Purchase Frequency | unchanged | collision_other_domain | 1 |
| Repeat Purchase Rate | unchanged | collision_other_domain | 1 |
| Revenue per Customer | unchanged | collision_other_domain | 2 |
| Sales per Store | unchanged | - | 0 |
| Same-Store Sales Growth | unchanged | - | 0 |
| Supplier | unchanged | collision_other_domain | 7 |
| Supplier Coverage | unchanged | collision_other_domain | 1 |
| Transaction Count | unchanged | - | 0 |
| Units per Transaction | unchanged | collision_other_domain | 1 |
| Units Sold | unchanged | collision_other_domain | 2 |
