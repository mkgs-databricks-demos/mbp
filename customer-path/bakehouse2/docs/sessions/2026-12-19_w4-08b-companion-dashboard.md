# Session 08b (wave 4): Companion Dashboard Curation — BLOCKED

* Run: `776400573968368` (job `666197277893038`, task `w4_session`), continuation 0
* Branch: `genie-build-bakehouse2` (Git folder checked read-only: on branch)
* Skill source: the UC id `hls_fde_dev.dev_matthew_giglia_ontology_sdk.ontology_dashboard` did not load ("Skill file not found"), so I used the SDK checkout fallback `/Users/matthew.giglia@databricks.com/mbp/genie-ontology-modeled-knowledge-sdk/skills/ontology-dashboard/SKILL.md`
* SDK: `genie_ontology_modeled_knowledge_sdk` 0.2.0 wheel from `/Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/releases/0.2.0/`

## Resolved settings

* `features.companion_dashboard`: not in `sdk_config.json`. The resolved value in `docs/previews/capabilities.json` is `enabled: true, relationships: true, publish: false`, so the session runs and relationships are on.
* `local_mv_mode`: `suggest` (capabilities.json, source default). No local metric view specs exist, so nothing went to `docs/previews/local_metric_views.md` and the build wrote no preview file.
* Seed: `docs/context/bi_import/seed.yml` does not exist, so there was no seed mapping.
* Style: `token` (default), `${target_catalog}.${target_schema}.<view>`.

## What worked (built in a scratch copy at /tmp/bh2, not in the workspace)

* `gos-render-dashboards build` exited 0: `bakehouse_retail_sales.lvdash.json`, 6 datasets, 4 pages (Overview, Customer, Sales, Supply). All three subdomains (customer, sales, supply) have datasets.
* `gos-render-dashboards validate ... --metric-views ontology-metric-views/metric_views` exited 0 with "6 datasets, 0 errors".
* Relationships: 2 rendered (`sales_to_supplier_coverage_by_franchise` and `customer_activity_to_supplier_coverage_by_franchise`, both many-to-one on Franchise ID). Skipped relationships: none (`BuildResult.skipped_relationships == []`).
* `EXPLAIN` on warehouse `24087b85239cacac` passed for 6 of 6 datasets, using `dataset_queries` with the resolved target from `docs/registration/resolved_target.json` (`hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology`). A first attempt with the `sdk_config.json` schema `bakehouse2_ontology` failed with TABLE_OR_VIEW_NOT_FOUND. That is expected: the dev target uses the bundle-prefixed schema.
* Tokenization: the file has no literal catalog, schema or warehouse id, and no warehouse, publish, run_as, embed_credentials or genie keys.

## Problem: the generated file cannot be saved as a dashboard

The workspace dashboard file writer would not save the SDK output. The file is not in `ontology-genie-agents/dashboards/` (that folder still has only README.md).

1. First write (unmodified SDK output) was refused: widgets `kpi_bakehouse_retail_sales_customer_activity`, `kpi_bakehouse_retail_sales_sales` and `kpi_bakehouse_retail_sales_supplier_coverage` on page Overview "have one query but no `spec.data.queryName`, so it can render empty".
2. Second write (only adding `"data": {"queryName": "main"}` to those 3 counter specs) was refused: `dashboard.pages[customer].layout[1].widget.name` and `dashboard.pages[supply].layout[1].widget.name` "exceed length limit of 63". The names are `ds_bakehouse_retail_sales_customer_activity_customer_transaction_count` (70 chars) and `ds_bakehouse_retail_sales_supplier_coverage_supplied_franchise_count` (68 chars).

Root cause: the SDK dashboard generator (`genie_ontology_modeled_knowledge_sdk.dashboard`, outside this session's owned paths) has two defects:
* Widget names are built as `<dataset name>_<measure alias>` with no 63-character limit.
* Counter widgets get no `spec.data.queryName`.

`validate_dashboard` does not check either one. The same output would also fail when session 09 deploys it.

Decision: I did not shorten widget names or patch specs by hand. The skill says to edit the file "only by regenerating", and a hand-patched file would be overwritten by the next regeneration. Fix the generator and re-run this session.

## Requests

* owner (high): fix the SDK generator so that (a) widget names stay at 63 characters or fewer (for example by truncating with a stable hash suffix), (b) counter widgets get `spec.data.queryName: main`, and (c) `validate_dashboard` reports both problems. Then re-run session 08b.

## Files

* No owned files were written. The only files written are this summary and the status file.
