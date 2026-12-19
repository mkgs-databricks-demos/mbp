# Inputs report

Project `bakehouse2`, domain `bakehouse_retail_sales`. Written by build session 01 (wave 0, run 776400573968368) with the installed `genie_ontology_modeled_knowledge_sdk` 0.2.0 wheel (`config.load_config`, `validate_config`, `expand_tables`, `check_access`).

## Config

`validate_config` result: **0 errors**.

| Field | Value |
|---|---|
| `target_catalog` | `hls_fde_dev` (exists) |
| `target_schema` | `bakehouse2_ontology` (not created yet; the `ontology-metric-views` bundle schema resource creates it at deploy) |
| `domain_name` | `bakehouse_retail_sales` |
| `source_tables` | 4 explicit tables (no `source_catalogs` / `source_schemas`) |
| `warehouse_id` | `24087b85239cacac` |
| `max_metric_views_per_agent` | 50 |
| `skills` | `hls_fde_dev.dev_matthew_giglia_ontology_sdk` |
| `pages_domain_id` | `domains/03bc5dd2-aefe-4081-acc3-570eb6e6c78b` |
| `sdk_distribution` / `sdk_version` | `wheel` / `0.2.0` |
| `features.previews` | all `off` (default_mode `off`) |
| `regulated_domain`, `bi_import_dirs`, `cross_domain_agents` | not set / empty |

## Source tables

`expand_tables` returned 4 tables (all MANAGED):

* `samples.bakehouse.sales_customers` - 12 columns
* `samples.bakehouse.sales_franchises` - 10 columns
* `samples.bakehouse.sales_suppliers` - 10 columns
* `samples.bakehouse.sales_transactions` - 10 columns

## Supplemental inputs

* `supplemental_volume_dirs`: none provided
* `dashboard_inputs`: none provided

## Access problems

none

`check_access` returned no problems; every source table's metadata was readable and the target catalog resolves.

## Date

2026-12-19T08:44:40+00:00

<!-- previews:start -->
## Preview features

Probed 2026-12-19T08:12:31+00:00. A failed probe is a warning, never a failure: `apply` drops to `suggest` (D4). Details: `docs/previews/capabilities.json`.

| Feature | Requested | Mode | Probe | Note |
|---|---|---|---|---|
| `mv_relationships` | off | off | unknown | DDL probe not run (allow_ddl=False): re-run check_previews(allow_ddl=True) in wave 0 |
| `query_time_joins` | off | off | enabled | warehouse version: DBSQL 2026.49 (meets 2026.47) |
| `wikis` | off | off | enabled | wikis API answers (no wiki on the probe table yet) |
| `pages_publish` | off | off | enabled | MANAGE PAGES held: Pages domain listable (Domain Admin / curator) |
| `domain_creation` | off | off | unknown | no probe: B17 did not check domain creation |
| `subagents_mode` | off | off | disabled | no API or bundle path attaches sub-agents yet (B17 C21 not checked: preview unavailable) |
| `local_mv_mode` | suggest | suggest | not_required | GA, opt-in; not probe-gated (D7) |

Companion dashboard (GA): enabled = true, relationships = true, publish = false
<!-- previews:end -->
