# 2026-12-19 — Wave 1, Session 02: Domain Research & Glossary

Run: 776400573968368. Mode: edit. Status: pass.

## Problems
* The UC session-runner skill and the UC `ontology_domain_research` skill could not be loaded.
* The first `write_terms` pass did not set `values_from_eda`: the flag is a front-matter key, not a marker line inside the `Values from EDA` section.

## Root causes
* The UC skill ids were not found; fallbacks were used (see Decisions).
* The skill text puts `values_from_eda: true` in the `extra_sections` body; the SDK 0.2.0 parser reads it from front matter only (`values_from_eda` term key).

## Changes
* Wrote research docs 01-05 under `docs/research/` with the skill's file names (they differ from the plan's names).
* Wrote 22 glossary term files under `docs/semantics/` with `pages.write_terms`, then re-wrote them with `values_from_eda=True` on 7 coded-column terms.

## Decisions
* Skill sources: session runner from the genie-build-waves checkout fallback; domain research from the SDK checkout fallback `skills/ontology-domain-research/SKILL.md` (UC id not found).
* Web searches: 5 of the 10 budget (terminology, KPI formulas, regulatory, benchmarks, dataset provenance). Stopped early: each of 01-04 had at least 3 sources.
* Subdomains: `sales` (sales_transactions; home of shared sales_franchises), `customer` (sales_customers), `supply` (sales_suppliers). About 3 metric views total, below `max_metric_views_per_agent` (50).
* Dataset provenance: 03 says `samples.bakehouse` is Databricks sample data; no Databricks page found calls it synthetic, so that is not claimed.
* `cardNumber` and customer direct identifiers are excluded from dimensions and examples (PCI DSS, GDPR, CCPA context in 03).
* Proxy KPIs: Same-Store Sales Growth (comparable = franchises with sales in both periods), Customer Retention Rate (active in two consecutive windows), Supplier Coverage (domain convention), Approved Supplier Share (approval code from EDA). Not computable: Sales per Square Foot (`size` is categorical).
* Coded columns flagged for EDA values, with no meanings guessed: paymentMethod, product, size, approved, gender, continent.
* UC domain creation is left as an opt-in owner decision in 05; nothing was created.

## Files
* docs/research/01_domain_overview.md
* docs/research/02_kpi_definitions.md
* docs/research/03_regulatory_context.md
* docs/research/04_industry_benchmarks.md
* docs/research/05_domain_subdomain_proposal.md
* docs/semantics/*.md (22 term files)

## Checks
* research_docs_exist_with_urls: pass. Files 01-05 exist and each has inline https links and a Sources list.
* parse_glossary: pass. 22 of 22 term files parse; domain is `bakehouse_retail_sales`; subdomains are sales, customer and supply (all in 05); each has at least one https source and a `Source tables:` first line.
* no_workspace_identifiers: pass. Scanned for catalog, user, schema and host identifiers; the only long-number hit is a public Lightspeed article id inside a URL.
* values_from_eda_flags: pass. 7 terms flagged.

## Requests
* Session 03 (deep EDA): fill observed values for the flagged coded columns; confirm `totalPrice = quantity * unitPrice`, one product per transaction, the date range for same-store and retention windows, and the approval code.
* Owner: decide whether `gender` is an exposed dimension; opt in or out of UC domain creation.
