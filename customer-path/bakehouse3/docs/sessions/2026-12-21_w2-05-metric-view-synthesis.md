# Session 05 (wave 2): Metric View Synthesis

Date: 2026-12-21. Job 570254609566374, run 491469137478902, task w2_session, branch genie-build-bakehouse3, mode edit. Status: pass.

## Skill sources

* Runner: the UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` did not load, so the workspace fallback `/Workspace/Users/matthew.giglia@databricks.com/mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md` was used.
* Synthesis: the UC skill `ontology-mv-synthesis` did not load by its UC id, so the workspace folder copy was used: `/Workspace/Users/matthew.giglia@databricks.com/mbp-bakehouse3/genie-ontology-modeled-knowledge-sdk/skills/ontology-mv-synthesis/SKILL.md` plus `references/yaml-patterns.md`. The built-in metric-views skill (window measures) was used for window syntax.
* SDK wheel 0.2.3 (`genie_ontology_modeled_knowledge_sdk`).

## Files written

* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_sales.yml` (subdomain sales)
* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_customer_activity.yml` (subdomain customer)
* `ontology-metric-views/metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_supplier_coverage.yml` (subdomain supply)
* `ontology-metric-views/metric_views/manifest.json` (written with `manifest.build_manifest` / `write_manifest`)
* `ontology-metric-views/relationships/bakehouse_retail_sales.yml` (2 relationships)
* `docs/registration/dry_run.md` (written by the dry run)
* `docs/context/bi_import/seed_review.md` was not written: `docs/context/bi_import/seed.yml` does not exist.

## Views and grain

| View | Subdomain | Source (grain) | Joins |
| --- | --- | --- | --- |
| mv_bakehouse_retail_sales_sales | sales | sales_transactions (one row per transaction) | customer, franchise, franchise.supplier (nested) |
| mv_bakehouse_retail_sales_customer_activity | customer | sales_transactions (one row per transaction) | customer, franchise |
| mv_bakehouse_retail_sales_supplier_coverage | supply | sales_franchises (one row per store) | supplier |

All joins are declared `cardinality: many_to_one` with `rely: {at_most_one_match: true}` and a `# verified:` line. The franchise to supplier join is one_to_one with orphan_rate 0.4375 (21 of 48 stores have no supplier record); metric view joins are left joins, so supplier fields are null for those stores and their sales still count.

Deviation from the domain proposal: the proposed `mv_bakehouse_retail_sales_franchise_performance` view was folded into the sales view. It has the same source and grain (transactions), and the franchise KPIs (Franchise Sales per Location, revenue by store, size, city, district, country) are measures and dimensions of the sales view. Sales by Supplier also lives in the sales view through the nested supplier join, because it is a transaction-grain sales measure; the supply view stays at store grain.

## KPI to view mapping

| KPI (02_kpi_definitions.md) | View | Measure(s) |
| --- | --- | --- |
| Revenue | sales | Revenue |
| Units Sold | sales | Units Sold |
| Transaction Count | sales | Transaction Count |
| Average Transaction Value | sales | Average Transaction Value |
| Units per Transaction | sales | Units per Transaction |
| Average Unit Price | sales | Average Unit Price |
| Product Mix Share | sales | Product Mix Share (Revenue), Product Mix Share (Units) |
| Payment Mix Share | sales | Payment Mix Share (Transactions), Payment Mix Share (Revenue) |
| Franchise Sales per Location | sales | Franchise Sales per Location, Selling Franchise Count |
| Revenue Growth | sales | Revenue Growth (Day over Day / Month over Month / Quarter over Quarter) with current and prior window measures |
| Same-Store Sales Growth | not modeled | see owner decisions |
| Sales by Supplier | sales | Revenue sliced by Supplier Name / Ingredient / Continent / Approved |
| Active Customers | customer_activity | Active Customers |
| Purchase Frequency | customer_activity | Purchase Frequency (plus Revenue per Customer) |
| Repeat Customer Rate | customer_activity | Repeat Customers (INCLUDE LOD on Customer ID), Repeat Customer Rate |
| Supplier Coverage | supplier_coverage | Supplied Franchise Count, Supplier Count, Franchise Count, Supplier Record Coverage Rate |

Share-of-total measures use `window` with `range: all` on Product or Payment Method for the denominator. Growth measures use `range: current` plus `offset` at the period grain (day, month, quarter = -3 month).

## Dimension coverage

| Persona slice | sales | customer_activity | supplier_coverage | Note |
| --- | --- | --- | --- | --- |
| Day | Transaction Date | Transaction Date | n/a | supply view is a store snapshot with no time column |
| Week | Transaction Week | not exposed | n/a | weekly view of customer KPIs not requested by personas |
| Month | Transaction Month + Month Label (yyyy-MM) | same | n/a | only May 2024 in data |
| Quarter | Transaction Quarter + Quarter Label (yyyy-Qn) | same | n/a | only 2024-Q2 in data |
| Year | Transaction Year | Transaction Year | n/a | |
| Hour of day / weekday | Transaction Hour, Day of Week | not exposed | n/a | |
| Franchise ID / name | yes | yes | yes | names not unique; group by ID |
| Franchise city / district / country | yes (all three) | city, country | city, country | district only in sales (persona use) |
| Franchise size | yes | not exposed | yes | |
| Product | yes | not exposed | n/a | product is a sales attribute |
| Payment method | yes | not exposed | n/a | |
| Customer country / continent | yes | yes | n/a | |
| Customer state | not exposed | yes | n/a | mixed full names and abbreviations, recorded in comment |
| Customer city | excluded | excluded | n/a | sensitive address column per discovery |
| Customer gender | excluded | excluded | n/a | owner decision pending |
| Supplier name / ingredient / continent / approved | yes | not exposed | yes | supplier city and size also in supply view |

## Materialization ranking

| View | Joins | Source rows | Score (joins x rows) | Decision |
| --- | --- | --- | --- | --- |
| sales | 3 | 3333 | 9999 | materialized (meets the 3-join threshold and holds the headline KPI Revenue) |
| customer_activity | 2 | 3333 | 6666 | not materialized (below thresholds) |
| supplier_coverage | 1 | 48 | 48 | not materialized |

The sales view has one aggregated materialized view (`revenue_by_month_product_country`: Transaction Month Label, Product, Franchise Country, Payment Method x Revenue, Units Sold, Transaction Count), mode relaxed, every 6 hours, refresh_policy auto, cluster_by auto. Data is tiny, so this is optional; the owner can remove it. The dry run strips materialization blocks, so the block is first exercised at registration (session 06).

## Owner decisions needed

* Product Mix Share basis: revenue (research default) vs units. Both exposed; drop one if not wanted. With a constant unit price of 3 they give identical values on current data.
* Payment Mix Share basis: transaction count (research default) vs revenue. Both exposed.
* Customer gender as a dimension: excluded until approved.
* Same-Store Sales Growth: not modeled. It needs the set of stores with sales in both the current and prior period, which a single measure cannot express safely, and the data has only 17 days (no prior month or quarter). Revenue Growth (Day over Day) is the only growth grain with a prior period today.
* Franchise Sales per Location is a proxy: revenue per selling store over the queried period, not annualized AUV.
* Repeat Customer Rate is computed within the queried slice. On the full data every one of the 300 customers has more than one transaction (reference SQL: 300 active, 300 repeat), so the overall rate is 1.0; it is more informative by day or store.

## Checks

| Check | Result | Detail |
| --- | --- | --- |
| mv_yaml_validate | pass | `python -m genie_ontology_modeled_knowledge_sdk.mv_yaml validate ontology-metric-views/metric_views`: exit 0, 3 files, 0 errors, 0 warnings |
| manifest_valid | pass | JSON array sorted by name, 3 entries = 3 yml files, `validate_manifest_json(base_dir=ontology-metric-views)` returns no errors |
| no_literal_catalog (MV004) | pass | every source uses `${source_catalog}.${source_schema}`; validator clean |
| relationships_validate | pass | `relationships validate ... --metric-views ontology-metric-views/metric_views`: 2 relationships, 0 errors |
| mv_dry_run | pass | 3 pass, 0 error; every scratch view dropped; information_schema query for `scratch_bakehouse3_%` returns 0 rows |

Dry run notes: the `gos-mv-dry-run` console script failed to authenticate in a subprocess on serverless (no notebook context), so it was run in-process with `dry_run.main([...])`, same arguments. The first in-process attempt used `--schema bakehouse3_ontology`, which does not exist yet (SCHEMA_NOT_FOUND, nothing created). The rerun used the SDK schema `hls_fde_dev.dev_matthew_giglia_ontology_sdk`, which matches the owner authorization (scratch views in the SDK schema) and passed. The target schema `hls_fde_dev.bakehouse3_ontology` must exist before registration in session 06.

Not verified: measure values against registered views (the dry run queries LIMIT 1 only, and scratch views are dropped). Reference values from plain SQL: Revenue 66471, Units 22157, Transactions 3333, Active Customers 300.
