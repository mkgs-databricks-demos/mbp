# Session 08b (wave 4): Companion Dashboard Curation (SDK 0.2.1) - PASS

* Run: `872999132933741` (job `666197277893038`, task `w4_session`), continuation 0. Re-run after the SDK 0.2.1 fix (`2026-12-19_owner-sdk-0.2.1.md`); supersedes the blocked run `776400573968368` (`2026-12-19_w4-08b-companion-dashboard.md`).
* Branch: `genie-build-bakehouse2` (checked read-only before and after the write).
* Skill source: the UC id `hls_fde_dev.dev_matthew_giglia_ontology_sdk.ontology_dashboard` did not load ("Skill file not found"), so I used the SDK checkout fallback `/Users/matthew.giglia@databricks.com/mbp/genie-ontology-modeled-knowledge-sdk/skills/ontology-dashboard/SKILL.md`.
* SDK: `genie_ontology_modeled_knowledge_sdk` 0.2.1 wheel from `/Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/releases/0.2.1/`.

## Resolved settings

* `features.companion_dashboard`: not in `sdk_config.json`; resolved in `docs/previews/capabilities.json` as `enabled: true, relationships: true, publish: false`. The session runs, with relationships.
* `local_mv_mode`: `suggest` (capabilities.json, source default). No local metric view specs were given, so the file has no local metric views and no `docs/previews/local_metric_views.md` or `docs/recommendations/local_mv_backlog.md` was written.
* Seed: `docs/context/bi_import/` does not exist, so there is no seed mapping.
* Style: `token` (default): `${target_catalog}.${target_schema}.<view>`.

## Changes

* `gos-render-dashboards build --metric-views ontology-metric-views/metric_views --relationships ontology-metric-views/relationships/bakehouse_retail_sales.yml --local-mv-mode suggest` (built in `/tmp`, exit 0): 6 datasets, 4 pages (Overview, Customer, Sales, Supply), 9 widgets. All three subdomains (customer activity, sales, supplier coverage) have datasets.
* Wrote the unmodified SDK output to `ontology-genie-agents/dashboards/bakehouse_retail_sales.lvdash.json` with the workspace dashboard file writer (accepted this time). The saved file parses JSON-equal to the SDK output (no hand edits).
* SDK 0.2.1 fixes confirmed in the file: the 3 counter widgets have `spec.data.queryName: main`; the longest widget name is 63 characters (`..._customer_t_7fd5dd70`, `..._supplied_f_65190c0a`).

## Relationships

* Rendered 2 (both `CARDINALITY_MANY_TO_ONE` on `franchise_id`): `customer_activity_to_supplier_coverage_by_franchise`, `sales_to_supplier_coverage_by_franchise`.
* Skipped relationships: none (`BuildResult.skipped_relationships == []`).

## Checks

| Check | Result |
|---|---|
| `gos-render-dashboards validate <workspace file> --metric-views ontology-metric-views/metric_views` | pass: 6 datasets, 0 errors |
| `EXPLAIN` every dataset of `dataset_queries` on warehouse from `sdk_config.json`, target from `docs/registration/resolved_target.json` (`dev_matthew_giglia_bakehouse2_ontology`) | pass: 6 of 6 SUCCEEDED, none starting with `Error occurred during query planning` |
| Tokenization: no literal catalog, schema or warehouse id | pass: 0 matches |
| No publish, run-as, embed credentials, warehouse or companion Genie keys | pass: none present (top-level keys `datasets`, `relationshipGraphs`, `pages`) |
| Exactly one dashboard file for the domain | pass: `dashboards/` holds only this file and `README.md` |

## Decisions

* The resolved dev schema (bundle-prefixed) from `resolved_target.json` is used for EXPLAIN only; nothing resolved is written to committed files.
* No deploy, no dashboard API writes (session 09 deploys).

## Files modified

* `ontology-genie-agents/dashboards/bakehouse_retail_sales.lvdash.json` (new)
* This summary and `.build-status/872999132933741/08b.json`

## Requests

* None.
