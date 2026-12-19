# 2026-12-19 w3-06 Metric View Registration (bakehouse_retail_sales)

Session 06, wave 3, mode edit (allow_deploy + allow_execute), run 776400573968368 (job 666197277893038). Branch `genie-build-bakehouse2` at `5de53a4b` confirmed. SDK 0.2.0 wheel installed from `/Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/releases/0.2.0/`.

## Deploy

Bundle `bakehouse2-ontology-metric-views` deployed to `dev` target (first deploy).

* `bundle validate --strict --target dev`: pass
* `deploy_guard`: pass (3 creates: `schemas.ontology_schema`, `schemas.ontology_schema.grants`, `jobs.register_metric_views`; no deletes or renames)
* `bundle deploy --target dev --var enable_mv_relationships=false`: 3 resources created
  * Schema: `hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology`
  * Job: `[dev matthew_giglia] register_metric_views` (id `435492760445664`)
  * Deployment id: `159535215546134`, version 1

## Registration job

Run `405100623786081` — **SUCCESS** (~2 min). Parameter `enable_mv_relationships=false`.

| Task | Result | Detail |
|---|---|---|
| generate_manifest | SUCCESS | 3 views, 0 warnings |
| register_each_mv | SUCCESS | 3/3 registered |
| smoke_test | SUCCESS | 3/3 passed |
| cardinality_test | SUCCESS | 3/3 passed |
| check_mv_relationships | SUCCESS | Condition false (enable_mv_relationships=false) |
| register_relationships | SKIPPED | Excluded by condition |

All 3 manifest.json entries registered as METRIC_VIEW in `hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology`:

* `mv_bakehouse_retail_sales_customer_activity` (15 cols)
* `mv_bakehouse_retail_sales_sales` (31 cols)
* `mv_bakehouse_retail_sales_supplier_coverage` (16 cols)

SDK: installed wheel 0.2.0 (not vendored).

## Relationships

Mode `off` (`modes.mv_relationships` in `docs/previews/capabilities.json`). No relationships rendered or applied. The source file `ontology-metric-views/relationships/bakehouse_retail_sales.yml` (session 05) is preserved for a future `suggest`/`apply` run. See `docs/previews/mv_relationships.md`.

## Resolved target

`docs/registration/resolved_target.json`: catalog `hls_fde_dev`, schema `dev_matthew_giglia_bakehouse2_ontology`, warehouse_id `24087b85239cacac`. Source: `bundle summary`.

## Checks

| Check | Result |
|---|---|
| bundle validate --strict (ontology-metric-views, dev) | pass |
| deploy_guard | pass |
| registration_job (run SUCCESS after build start) | pass |
| mv_smoke (3/3 registered, smoke + cardinality SUCCESS, SDK 0.2.0 wheel) | pass |
| resolved_target (docs/registration/resolved_target.json exists) | pass |
| relationships (mode off; no constraints, no rendered SQL, mv_relationships.md written) | pass (skipped per mode) |
| UC verification (3 METRIC_VIEW in information_schema.tables) | pass |

## Files changed

* docs/registration/registration_results.md
* docs/registration/resolved_target.json
* docs/previews/mv_relationships.md
* docs/sessions/2026-12-19_w3-06-metric-view-registration.md

## Assets changed

* bundle:ontology-metric-views (dev): schemas.ontology_schema `hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology`, jobs.register_metric_views `435492760445664`
* 3 metric views registered in `hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology`
