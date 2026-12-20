# Inputs report

Project `bakehouse3`, domain `bakehouse_retail_sales`. Written by build session 01 (wave 0) with Genie Ontology Modeled Knowledge SDK `0.2.3` (installed wheel): `config.load_config`, `validate_config` (0 errors), `expand_tables`, `check_access`.

## Config

| Field | Value |
|---|---|
| `target_catalog` | `hls_fde_dev` (exists) |
| `target_schema` | `bakehouse3_ontology` (does not exist yet; created by the `ontology-metric-views` bundle schema resource in wave 3) |
| `domain_name` | `bakehouse_retail_sales` |
| `domain_context` | Bakehouse retail franchise sales: customers buy baked goods at franchise stores; each franchise sources ingredients from one supplier. Model sales revenue, quantity, basket and payment mix by product, franchise, city, country and time, plus customer and supplier coverage. |
| `source_tables` | 4 entries (explicit, no wildcards) |
| `warehouse_id` | `24087b85239cacac` (exists) |
| `max_metric_views_per_agent` | 50 |
| `skills` | `hls_fde_dev.dev_matthew_giglia_ontology_sdk` |
| `pages_domain_id` | set |
| `sdk_distribution` / `sdk_version` | `wheel` / `0.2.3` |
| `features.previews` | see Preview features below |

`validate_config`: 0 errors.

## Source tables

Expanded by `expand_tables` (4 tables):

* `samples.bakehouse.sales_customers` — 12 columns
* `samples.bakehouse.sales_franchises` — 10 columns
* `samples.bakehouse.sales_suppliers` — 10 columns
* `samples.bakehouse.sales_transactions` — 10 columns

## Supplemental inputs

None: `sdk_config.json` sets no `supplemental_volume_dirs` and no `dashboard_inputs`.

## Access problems

none

`check_access` returned no problems; a read-only `SELECT 1 ... LIMIT 1` probe on each source table also succeeded.

## Date

2026-12-20T23:46:37Z

<!-- previews:start -->
## Preview features

Probed 2026-12-20T23:08:39+00:00. A failed probe is a warning, never a failure: `apply` drops to `suggest` (D4). Details: `docs/previews/capabilities.json`.

| Feature | Requested | Mode | Probe | Note |
|---|---|---|---|---|
| `mv_relationships` | apply | suggest | unknown | mv_relationships: apply requested but the capability probe is unknown: DDL probe not run (allow_ddl=False): re-run check_previews(allow_ddl=True) in wave 0; using suggest |
| `query_time_joins` | apply | apply | enabled | warehouse version: DBSQL 2026.49 (meets 2026.47) |
| `wikis` | apply | apply | enabled | wikis API answers (no wiki on the probe table yet) |
| `pages_publish` | apply | apply | enabled | MANAGE PAGES held: Pages domain listable (Domain Admin / curator) |
| `domain_creation` | apply | suggest | unknown | domain_creation: apply requested but the capability probe is unknown: no probe: B17 did not check domain creation; using suggest |
| `subagents_mode` | suggest | suggest | disabled | no API or bundle path attaches sub-agents yet (B17 C21 not checked: preview unavailable) |
| `local_mv_mode` | suggest | suggest | not_required | GA, opt-in; not probe-gated (D7) |

Companion dashboard (GA): enabled = true, relationships = true, publish = false

Owner requests (normal priority):

* enable the mv_relationships preview (or grant the rights its probe needs), then re-run previews.check_previews; until then the feature runs in suggest
* enable the domain_creation preview (or grant the rights its probe needs), then re-run previews.check_previews; until then the feature runs in suggest
<!-- previews:end -->
