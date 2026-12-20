# Session 01 (wave 0): Inputs Check & Report

* Run: `491469137478902` (job `570254609566374`, task `w0_session`), continuation 0
* Mode: edit + allow_execute. Branch `genie-build-bakehouse3` verified read-only (Git folder head `60378bd835d2`).
* Date: 2026-12-20

## What was done

1. Installed SDK wheel `0.2.3` from `/Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/releases/0.2.3/` into the serverless scratch session (not installed by default).
2. `config.load_config` + `validate_config(sdk_config.json)` -> 0 errors.
3. `expand_tables(cfg, WorkspaceClient())` -> 4 tables: `samples.bakehouse.sales_customers` (12 cols), `sales_franchises` (10), `sales_suppliers` (10), `sales_transactions` (10).
4. `check_access(cfg, ws)` -> no problems. Cross-checked with a read-only `SELECT 1 ... LIMIT 1` on each table (all succeeded) and `tables.get` for column counts.
5. `target_catalog` `hls_fde_dev` exists. `target_schema` `bakehouse3_ontology` does not exist yet; expected, since the `ontology-metric-views` bundle schema resource creates it in wave 3. Not an access problem. Warehouse `24087b85239cacac` exists (STOPPED; serverless auto-start).
6. No `supplemental_volume_dirs` / `dashboard_inputs` configured.
7. Wrote the Config, Source tables, Supplemental inputs, Access problems (`none`) and Date sections of `docs/inputs_report.md`, above the existing setup-written `<!-- previews:start -->` block, which was left unchanged.

## Checks

| Check | Result |
|---|---|
| validate_config 0 errors | pass |
| inputs_report lists every expanded table | pass |
| Access problems says `none` | pass |
| Report has all required sections and previews block intact | pass |

## Notes for later sessions

* The previews block records `mv_relationships` and `domain_creation` downgraded from apply to suggest (probes unknown); owner requests are listed there. No action for session 01.
* The UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` could not be loaded by name in this session; the workspace fallback SKILL.md was used.

## Files modified

* `docs/inputs_report.md`

No Unity Catalog writes, no Git commands, no deploys.
