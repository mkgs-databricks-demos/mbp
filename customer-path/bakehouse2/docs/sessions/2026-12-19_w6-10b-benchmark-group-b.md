# Session 10b (wave 6): benchmark group B

Run 557758343291315, job 666197277893038, task w6_session, branch `genie-build-bakehouse2` (head c8934449d01262c69db468279f2534427a2039f2), continuation 0.

## Skill sources

* `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` UC skill did not load; followed the fallback `/Workspace/Users/matthew.giglia@databricks.com/mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md`.
* The ontology-tuning UC skill did not load; used the workspace SDK checkout `mbp-bakehouse2/genie-ontology-modeled-knowledge-sdk/skills/ontology-tuning/SKILL.md`. Benchmark checks used SDK wheel 0.2.1 from `/Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/releases/0.2.1/`.

## Work

* View group B = `names[n//2:]` of the 3 manifest views: `mv_bakehouse_retail_sales_sales`, `mv_bakehouse_retail_sales_supplier_coverage` (same split as the earlier bakehouse build's group_b.yml).
* Wrote `docs/tuning/benchmark/group_b.yml`: 54 questions `b-001`..`b-054` (34 sales, 20 supplier coverage), types simple/breakdown/time/filter/ratio/synonym/edge, tokenized `MEASURE()` SQL over `${target_catalog}.${target_schema}`.
* Ran all 54 expected_sql read-only on warehouse 24087b85239cacac against `hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology`: 54/54 SUCCEEDED, each with at least one row. Filter literals checked against the data first.
* KPI tiles tagged once each: `kpi_bakehouse_retail_sales_sales` (b-001), `kpi_bakehouse_retail_sales_supplier_coverage` (b-035).
* Wrote `docs/tuning/benchmark/group_b_notes.md` with every id, state, row count, coverage result and data observations.

## Checks

* `benchmark.coverage` on group_b.yml: per_view sales 34, supplier_coverage 20; every measure and dimension of both views tagged; no unknown tags. Problems reported are whole-set ones (54 < 100 total, 0% cross-view, no cross_view type) owned by the combined a/b/x set.
* Read back group_b.yml: 607 lines, matching the validated copy; header and last question match.

## Decisions and assumptions

* Measure/dimension tags qualified as `<view>.<column>` because the two views share four dimension names.
* Agent instructions and sample questions not read (plan 10 rule), so synonym wording was checked only against measure display names.
* Coverage ran on `/tmp` copies of the view YAMLs holding only measure and dimension names (code may not read workspace files).

## Files changed

* `docs/tuning/benchmark/group_b.yml` (new)
* `docs/tuning/benchmark/group_b_notes.md` (new)
* `docs/sessions/2026-12-19_w6-10b-benchmark-group-b.md` (new)
* `.build-status/557758343291315/10b.json`
