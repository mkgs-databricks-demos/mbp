# Benchmark group B notes (session 10b)

Date checked: 2026-12-19. Run 557758343291315, wave 6.

* View group B = second half of `ontology-metric-views/metric_views/manifest.json` by name (`names[n//2:]` of 3 views, same rule as the earlier bakehouse build): `mv_bakehouse_retail_sales_sales`, `mv_bakehouse_retail_sales_supplier_coverage`.
* Questions: 54 (`b-001`..`b-054`): 34 on sales, 20 on supplier coverage. All single-view; cross_view questions belong to 10c.
* expected_sql rendered `${target_catalog}.${target_schema}` -> `hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology` (docs/registration/resolved_target.json) and ran read-only (SELECT only) on SQL warehouse `24087b85239cacac` via the Statement Execution API.
* Filter literals checked against the views before use: product `Golden Gate Ginger`, payment `visa`, franchise country `US`, franchise size `XL`, supplier continent `Europe`, supplier size `L` all exist.
* Tags qualify measures and dimensions as `<view>.<column>` because both views have `Franchise ID`, `Franchise Name`, `Franchise Country`, `Franchise Size`.
* KPI tiles (companion dashboard `bakehouse_retail_sales.lvdash.json`): `tile:kpi_bakehouse_retail_sales_sales` on b-001, `tile:kpi_bakehouse_retail_sales_supplier_coverage` on b-035. `kpi_bakehouse_retail_sales_customer_activity` is left to group A (10a).
* Agent instructions and sample questions were not read (plan 10 rule); synonym questions use YAML synonyms or business wording, never the measure display name.

## Statement states

| id | view | state | rows |
| --- | --- | --- | --- |
| b-001 | sales | SUCCEEDED | 1 |
| b-002 | sales | SUCCEEDED | 1 |
| b-003 | sales | SUCCEEDED | 1 |
| b-004 | sales | SUCCEEDED | 1 |
| b-005 | sales | SUCCEEDED | 1 |
| b-006 | sales | SUCCEEDED | 1 |
| b-007 | sales | SUCCEEDED | 1 |
| b-008 | sales | SUCCEEDED | 1 |
| b-009 | sales | SUCCEEDED | 6 |
| b-010 | sales | SUCCEEDED | 6 |
| b-011 | sales | SUCCEEDED | 3 |
| b-012 | sales | SUCCEEDED | 3 |
| b-013 | sales | SUCCEEDED | 3 |
| b-014 | sales | SUCCEEDED | 6 |
| b-015 | sales | SUCCEEDED | 6 |
| b-016 | sales | SUCCEEDED | 17 |
| b-017 | sales | SUCCEEDED | 3 |
| b-018 | sales | SUCCEEDED | 1 |
| b-019 | sales | SUCCEEDED | 1 |
| b-020 | sales | SUCCEEDED | 1 |
| b-021 | sales | SUCCEEDED | 1 |
| b-022 | sales | SUCCEEDED | 1 |
| b-023 | sales | SUCCEEDED | 10 |
| b-024 | sales | SUCCEEDED | 47 |
| b-025 | sales | SUCCEEDED | 9 |
| b-026 | sales | SUCCEEDED | 5 |
| b-027 | sales | SUCCEEDED | 1 |
| b-028 | sales | SUCCEEDED | 1 |
| b-029 | sales | SUCCEEDED | 1 |
| b-030 | sales | SUCCEEDED | 1 |
| b-031 | sales | SUCCEEDED | 1 |
| b-032 | sales | SUCCEEDED | 4 |
| b-033 | sales | SUCCEEDED | 6 |
| b-034 | sales | SUCCEEDED | 27 |
| b-035 | supplier_coverage | SUCCEEDED | 1 |
| b-036 | supplier_coverage | SUCCEEDED | 1 |
| b-037 | supplier_coverage | SUCCEEDED | 1 |
| b-038 | supplier_coverage | SUCCEEDED | 1 |
| b-039 | supplier_coverage | SUCCEEDED | 1 |
| b-040 | supplier_coverage | SUCCEEDED | 1 |
| b-041 | supplier_coverage | SUCCEEDED | 1 |
| b-042 | supplier_coverage | SUCCEEDED | 9 |
| b-043 | supplier_coverage | SUCCEEDED | 5 |
| b-044 | supplier_coverage | SUCCEEDED | 27 |
| b-045 | supplier_coverage | SUCCEEDED | 27 |
| b-046 | supplier_coverage | SUCCEEDED | 6 |
| b-047 | supplier_coverage | SUCCEEDED | 5 |
| b-048 | supplier_coverage | SUCCEEDED | 2 |
| b-049 | supplier_coverage | SUCCEEDED | 21 |
| b-050 | supplier_coverage | SUCCEEDED | 9 |
| b-051 | supplier_coverage | SUCCEEDED | 1 |
| b-052 | supplier_coverage | SUCCEEDED | 1 |
| b-053 | supplier_coverage | SUCCEEDED | 1 |
| b-054 | supplier_coverage | SUCCEEDED | 1 |

Writing check: b-032 wording was changed after the run ("Some store names are used by more than one franchise..."); its SQL is unchanged.

## Coverage (SDK 0.2.1 `benchmark.coverage`)

Run on this file alone against the two group B views. View definitions came from copies in `/tmp` holding only the dimension and measure names from the view YAMLs, because the session may not read workspace files from code.

* per_view: sales 34, supplier_coverage 20 (minimum 12 each: met).
* Every measure (16 sales, 7 supplier coverage) and every dimension (15 sales, 9 supplier coverage) tagged at least once; no unknown tags.
* type_mix: breakdown 10, edge 6, filter 7, ratio 9, simple 7, synonym 8, time 7.
* Problems reported apply to the whole benchmark set, not this file: "54 questions; need at least 100", "cross-view share 0.0%; need at least 25%", "question types not used: cross_view". They are expected to clear once group A (10a) and cross_view (10c) files are added; the wave gate checks the combined set.

## Data observations for tuning

* Average Unit Price is 3.0 overall (b-007); the view YAML states unitPrice is constant, so b-033 tests that the agent reports no variation by product.
* 21 of 48 franchises have no supplier record; Supplier Coverage is NULL for them (b-054) and Supplier Record Match Rate is 0.5625 overall (b-041).
* Approved Supplier Share is 1.0 (every supplier approved).
* Sales data cover May 2024 only (one month, one quarter, one year), so month/quarter/year questions return one row.
