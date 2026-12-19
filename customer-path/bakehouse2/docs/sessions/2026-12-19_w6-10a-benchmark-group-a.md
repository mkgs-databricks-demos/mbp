# 2026-12-19 Wave 6 session 10a: benchmark group A

Run 557758343291315 (job 666197277893038), branch genie-build-bakehouse2, mode edit, plan `docs/plans/plans/10_benchmark_authoring.md`.

## What was done

* Wrote `docs/tuning/benchmark/group_a.yml`: 26 single-view questions (a-001..a-026) for `mv_bakehouse_retail_sales_customer_activity`. Types used: simple, breakdown, time, filter, ratio, synonym, edge. All 5 measures and all 10 dimensions are tagged.
* Tagged KPI tile `kpi_bakehouse_retail_sales_customer_activity` on a-001. The tile name comes from `ontology-genie-agents/dashboards/bakehouse_retail_sales.lvdash.json`.
* Rendered every expected_sql with hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology and ran it read-only on warehouse 24087b85239cacac: 26/26 SUCCEEDED, including a second run from the saved file.
* Ran `benchmark coverage` on group_a.yml alone, then on group_a.yml + group_b.yml together. Results are in `docs/tuning/benchmark/group_a_notes.md`.

## Decisions

* Group A = names[:n//2] of the 3 manifest views (customer_activity only). This matches session 10b, which had already passed with group B = sales + supplier_coverage.
* A first draft also covered the sales view. Those 34 questions were removed so the groups do not overlap and the sales KPI tile is not tagged twice.
* Question wording came only from the metric view YAML and data profiles. Agent instructions and sample questions were not read.

## Results / open items

* Together, groups A and B give 80 questions (26 / 34 / 20 per view), with each KPI tile tagged once. The total (100 or more) and the 25% cross-view share still depend on 10c's cross-view file.
* The UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` was not found, so I used the fallback workspace SKILL.md. The UC ontology_tuning skill was also not found, so I used the SDK checkout's `skills/ontology-tuning/SKILL.md`.
* Data caveat: the data covers only 2024-05-01 to 2024-05-17, so month and quarter breakdowns return one row.

## Files modified

* docs/tuning/benchmark/group_a.yml (new)
* docs/tuning/benchmark/group_a_notes.md (new)
* docs/sessions/2026-12-19_w6-10a-benchmark-group-a.md (new)
* .build-status/557758343291315/10a.json
