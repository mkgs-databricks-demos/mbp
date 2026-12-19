# 2026-12-19 w2-05 Metric View Synthesis (bakehouse_retail_sales)

Session 05, wave 2, mode edit, run 776400573968368 (job 666197277893038). Branch `genie-build-bakehouse2` confirmed. SDK 0.2.0 wheel installed from `/Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/releases/0.2.0/`.

## Views (task 1)

| View | Subdomain | Grain | Source | Joins |
|---|---|---|---|---|
| mv_bakehouse_retail_sales_sales | sales | POS transaction | sales_transactions (3,333) | franchise (many_to_one, orphan 0.0, rely) |
| mv_bakehouse_retail_sales_customer_activity | customer | POS transaction | sales_transactions (3,333) | customer (many_to_one, orphan 0.0, rely) |
| mv_bakehouse_retail_sales_supplier_coverage | supply | franchise | sales_franchises (48) | supplier (many_to_one, orphan 0.4375, rely; LEFT OUTER) |

The supplier join is one_to_one in the data model (supplierID unique on both sides); it is modeled as `many_to_one` with `rely.at_most_one_match`, which holds. Metric view joins are LEFT OUTER, so the 21 franchises without a supplier record remain (`Has Supplier Record` = No).

## KPI to view mapping

| KPI | View | Measure(s) |
|---|---|---|
| Gross Sales Revenue | sales | Gross Sales Revenue |
| Transaction Count | sales | Transaction Count |
| Units Sold | sales | Units Sold |
| Average Transaction Value | sales | Average Transaction Value |
| Units per Transaction | sales | Units per Transaction |
| Average Unit Price | sales | Average Unit Price |
| Sales per Store | sales | Store Count, Sales per Store |
| Payment Method Mix | sales | Payment Method Mix (Transactions), Payment Method Mix (Value) (window, range all) |
| Product Sales Mix | sales | Product Sales Mix (Revenue), Product Sales Mix (Units) (window, range all) |
| Same-Store Sales Growth | not modeled | data spans 17 days (2024-05-01 to 2024-05-17); no prior comparable period |
| Active Customers | customer_activity | Active Customers |
| Revenue per Customer | customer_activity | Customer Revenue, Revenue per Customer |
| Purchase Frequency | customer_activity | Customer Transaction Count, Purchase Frequency |
| Repeat Purchase Rate | not modeled | needs per-customer transaction count in window; owner window decision open |
| Customer Retention Rate | not modeled | needs start/end cohorts; 17 days of data; owner decision open |
| Supplier Coverage | supplier_coverage | Supplied Franchise Count, Supplier Count, Supplier Coverage |
| Approved Supplier Share | supplier_coverage | Approved Supplier Count, Approved Supplier Share (1.0, approved constant) |
| Sales per Square Foot | not modeled | no square footage in source (size is a category) |

## Dimension coverage (task 2b)

`docs/research/02_kpi_definitions.md` has no "Persona slice list" section, so coverage is taken from the KPI slices and data model.

| Slice | sales | customer_activity | supplier_coverage |
|---|---|---|---|
| Date / Week / Month (+ yyyy-MM label) / Quarter (+ yyyy-Qn label) | yes (plus Year) | yes | n/a (no date) |
| Product | yes | no | n/a |
| Payment Method | yes | no | n/a |
| Franchise ID | yes | yes | yes |
| Franchise Name / City / Country / Size | yes | no | Name, Country, Size |
| Customer Country / State / Gender | no | yes | n/a |
| Supplier Name / Ingredient / Continent / Size | n/a | n/a | yes |

Excluded on purpose: customer PII (names, email, phone, address, city, postal code), cardNumber, customer continent (1:1 with country), supplier approved (constant), franchise/supplier coordinates. Customer country (USA) and franchise country (US) are not conformed and are kept as separate dimensions.

## Materialization ranking (task 3)

| Rank | View | Joins | Source rows | joins x rows | Block |
|---|---|---|---|---|---|
| 1 | sales | 1 | 3,333 | 3,333 | none |
| 2 | customer_activity | 1 | 3,333 | 3,333 | none |
| 3 | supplier_coverage | 1 | 48 | 48 | none |

No materialization blocks: every source is far below the SDK threshold (source >= 10M rows); materializing would add a pipeline with no query benefit.

## Owner decision notes

* Payment Method Mix basis: transaction count vs sales value. Both exposed as `Payment Method Mix (Transactions)` and `Payment Method Mix (Value)`.
* Product Sales Mix basis: revenue vs units. Both exposed; since unitPrice is constant they are equal in this data.
* Repeat Purchase Rate and Customer Retention Rate window: open (17 days of data). Not modeled until the owner chooses.
* Same-Store Sales Growth: no comparable prior period; not modeled.

## Validation and dry run

* `python -m genie_ontology_modeled_knowledge_sdk.mv_yaml validate metric_views`: 3 files, 0 errors, 0 warnings.
* manifest.json: `build_manifest` entries, `validate_manifest_json` returned [], sorted by name, 3 entries = 3 YAMLs.
* No literal catalog in `source:` / `joins[].source` (grep for `samples.` found none).
* Relationships: 2 relationships (`sales_to_supplier_coverage_by_franchise`, `customer_activity_to_supplier_coverage_by_franchise`, using `Franchise ID`, many_to_one), validate 0 errors. No sales <-> customer_activity relationship: both are transaction grain with different dimensions and no shared key dimension.
* Registration dry run (task 7): first run failed supplier_coverage with DIVIDE_BY_ZERO; fixed with TRY_DIVIDE on Supplier Coverage and Approved Supplier Share; rerun 3 pass. Report: `docs/registration/dry_run.md`.

## Scratch views (owner authorization)

Authorization quoted: "`sql.ddl` on `scratch_bakehouse2_* metric views in the SDK schema (registration dry run; created and dropped by gos-mv-dry-run)` ... including reruns after a fix in this session." `gos-mv-dry-run` created and dropped the scratch_bakehouse2_* views for the three manifest views in `hls_fde_dev.dev_matthew_giglia_ontology_sdk`, in two runs. Post-check: 0 `scratch_bakehouse2_%` objects remain.

## BI seed review (task 6)

Skipped: `docs/context/bi_import/seed.yml` does not exist (no supplemental inputs per 00_source_inventory). `docs/context/bi_import/seed_review.md` not written.

## Files changed

* ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_sales.yml
* ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_customer_activity.yml
* ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_supplier_coverage.yml
* ontology-metric-views/metric_views/manifest.json
* ontology-metric-views/relationships/bakehouse_retail_sales.yml
* docs/registration/dry_run.md
* docs/sessions/2026-12-19_w2-05-metric-view-synthesis.md
