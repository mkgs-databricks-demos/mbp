# Benchmark group A notes (session 10a, wave 6, run 557758343291315)

Checked 2026-12-19. File: `docs/tuning/benchmark/group_a.yml` (26 questions, benchmark version 1).

## Scope

* Group A = first half by name of `ontology-metric-views/metric_views/manifest.json`, names[:n//2] of 3 views = `mv_bakehouse_retail_sales_customer_activity` (26 questions, a-001..a-026).
* This matches session 10b, which already passed with group B = names[n//2:] = `mv_bakehouse_retail_sales_sales` + `mv_bakehouse_retail_sales_supplier_coverage`. A first draft also covered the sales view (a-101..a-134); those questions were removed so the groups do not overlap and the sales KPI tile is not tagged twice. Cross-view questions are left to 10c.
* KPI tile tagged: `kpi_bakehouse_retail_sales_customer_activity` (a-001) only. The sales and supplier coverage tiles are tagged once each in group_b.yml.
* Wording was written from the metric view YAML and data profiles only; agent instructions and sample questions were not read.

## Execution

Each `expected_sql` was rendered with `hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology` (docs/registration/resolved_target.json) and run read-only through the Statement Execution API on warehouse `24087b85239cacac`. The SQL was run before the file was written and again from the final saved file: 26/26 SUCCEEDED.

| Question id | Statement state |
| --- | --- |
| a-001 | SUCCEEDED |
| a-002 | SUCCEEDED |
| a-003 | SUCCEEDED |
| a-004 | SUCCEEDED |
| a-005 | SUCCEEDED |
| a-006 | SUCCEEDED |
| a-007 | SUCCEEDED |
| a-008 | SUCCEEDED |
| a-009 | SUCCEEDED |
| a-010 | SUCCEEDED |
| a-011 | SUCCEEDED |
| a-012 | SUCCEEDED |
| a-013 | SUCCEEDED |
| a-014 | SUCCEEDED |
| a-015 | SUCCEEDED |
| a-016 | SUCCEEDED |
| a-017 | SUCCEEDED |
| a-018 | SUCCEEDED |
| a-019 | SUCCEEDED |
| a-020 | SUCCEEDED |
| a-021 | SUCCEEDED |
| a-022 | SUCCEEDED |
| a-023 | SUCCEEDED |
| a-024 | SUCCEEDED |
| a-025 | SUCCEEDED |
| a-026 | SUCCEEDED |

## Coverage (own file only)

Command: `python -m genie_ontology_modeled_knowledge_sdk.benchmark coverage <dir containing only group_a.yml> ontology-metric-views/metric_views` (SDK 0.2.1). Exit code 1, as expected for one partial group.

* questions: 26; types: breakdown=5, edge=3, filter=4, ratio=2, simple=3, synonym=4, time=5
* per view: customer_activity 26 (>= 12), sales 0, supplier_coverage 0
* customer_activity: all 5 measures and all 10 dimensions are tagged at least once; no unknown tags.
* Remaining problems are outside group A scope: total below 100, sales and supplier_coverage have 0 questions (group B), cross-view share 0% and type `cross_view` unused (10c).
* Combined check of group_a.yml + group_b.yml: 80 questions; per view 26 / 34 / 20; each of the 3 KPI tiles is tagged exactly once; the only problems left are total < 100 and cross-view, which 10c supplies.

## Data caveats seen while authoring

* The data covers only 2024-05-01 to 2024-05-17, so month, quarter and year breakdowns return one row.
* Average Unit Price is constant (3.0).
* USA customer states include non-state codes (for example `PW`), seen in a-022.
