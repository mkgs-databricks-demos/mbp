# 2026-12-21 w6 session 10b: benchmark group B (revalidation, already completed)

Run 126033531509731, wave 6, mode edit, continuation 0, branch genie-build-bakehouse3 (Git folder head 5f03afc6, checked read-only through the Repos API; wave 6 sync SYNC_UP_TO_DATE).

Skill source: the UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` did not load. The workspace fallback `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md` was followed instead.

## Problem
Session 10b already passed in run 392865100863850 (summary 2026-12-21_w6-10b-benchmark-group-b.md, status pass). This run applies the runner's "session already done" edge case: revalidate and record a new status, with no edits.

## Changes
None. group_b.yml and group_b_notes.md were not edited in this run.

## Validation (this run)
* benchmark.coverage (SDK 0.2.3 wheel from /Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/releases/0.2.3/) on group_b.yml against the two group B metric view YAMLs: 73 questions. mv_bakehouse_retail_sales_sales has 49 and mv_bakehouse_retail_sales_supplier_coverage has 24 (both at least 12). Every measure and dimension is tagged, with no unknown tags. The remaining problems apply to the whole benchmark (73 < 100 questions, 0% cross-view, cross_view type unused). They are covered by group_a.yml, cross_view.yml and followups.yml at the wave gate. This matches the earlier run.
* Read-only screen: all 73 expected_sql are a single SELECT/WITH statement with no DDL or DML keywords.
* expected_sql re-run: 73 of 73 SUCCEEDED on warehouse 24087b85239cacac, with tokens rendered to hls_fde_dev.dev_matthew_giglia_bakehouse3_ontology (docs/registration/resolved_target.json).
* KPI tile tags still present: b-001 has tile:kpi_bakehouse_retail_sales_sales and b-035 has tile:kpi_bakehouse_retail_sales_supplier_coverage.

## Open items carried from the earlier run
* Owner: confirm the benchmark_version 7 addition of b-058..b-073 in docs/tuning/benchmark_review.md.
* Tuning signal for session 11 or later: per-customer measures (b-055) and the sales-view Supplier Size / Has Supplier Record dimensions (b-056, b-057).

## Files modified
None. This summary and the status file are the only new files.
