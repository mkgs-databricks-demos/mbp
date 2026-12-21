# 2026-12-21 — Wave 1 Session 02: Domain Research & Glossary

* Session: 02 (wave 1, mode edit), run 491469137478902
* Plan: docs/plans/plans/02_domain_research.md
* Status: pass

## Skills used
* genie-build-session-runner: the UC skill id could not be loaded via readSkillFile, so the fallback SKILL.md in the genie-build-waves source folder was followed.
* ontology-domain-research: loaded from UC skill path `skills/hls_fde_dev.dev_matthew_giglia_ontology_sdk.ontology_domain_research/SKILL.md`.

## What was done
* Metadata-only read of the 4 source tables (information_schema.columns; 42 columns, no column comments). No data rows were read.
* Web research: 7 of 10 searches used (terminology, KPI formulas, regulation, benchmarks, personas/grain, plus 1 verification search for benchmark and FTC guide URLs).
* Wrote docs/research/01_domain_overview.md, 02_kpi_definitions.md (16 KPIs, proxy column, persona slice list with 17 rows), 03_regulatory_context.md, 04_industry_benchmarks.md, 05_domain_subdomain_proposal.md.
* Installed genie_ontology_modeled_knowledge_sdk 0.2.3 from the project wheel volume on serverless and wrote 24 glossary term files to docs/semantics/ with `pages.write_terms`. `pages.parse_glossary('docs/semantics')` parsed all 24 with no rejects.

## Decisions
* Subdomains: `sales` (sales_transactions; home of shared sales_franchises), `customer` (sales_customers), `supply` (sales_suppliers). One Genie Agent (about 4 candidate metric views, below the 50 limit).
* Proxy KPIs: Franchise Sales per Location (observed period, not annual AUV), Same-Store Sales Growth (franchises with sales in both periods; no open date), Supplier Coverage and Sales by Supplier (derived).
* Sensitive: `cardNumber` (PCI DSS) and customer contact PII are excluded from measures and dimensions; Customer and Payment Card Number terms marked `sensitive`.
* Coded columns flagged `values_from_eda` without guessing codes: paymentMethod, product, franchise size, ingredient, approved.
* Research file names follow the ontology-domain-research skill contract (01_domain_overview, 02_kpi_definitions, 03_regulatory_context, 04_industry_benchmarks).

## Benchmarks not found
Units per transaction (bakery), bakery same-store sales growth, bakery repeat customer rate, supplier coverage.

## Checks
* Each of 01-05 has `## Sources` with https links (13, 15, 6, 7, 3).
* 02 has the proxy column and `## Persona slice list`.
* parse_glossary: 24 terms parsed, 24 files; each term has a "Source tables:" line.
* No warehouse id, user name, host or tracking parameters in the written files.

## Open items for later sessions
* EDA (session 04) to confirm transactionID grain, totalPrice = quantity * unitPrice, date span, currency and coded values.
* Owner decisions: opt-in UC domain/subdomain creation; whether `gender` may be a dimension.

## Files changed
* docs/research/01_domain_overview.md, 02_kpi_definitions.md, 03_regulatory_context.md, 04_industry_benchmarks.md, 05_domain_subdomain_proposal.md
* docs/semantics/*.md (24 term files)
* docs/sessions/2026-12-21_w1-02-domain-research.md
* .build-status/491469137478902/02.json
