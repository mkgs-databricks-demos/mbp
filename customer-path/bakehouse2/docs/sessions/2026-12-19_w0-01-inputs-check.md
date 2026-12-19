# Session 01 (wave 0): Inputs Check & Report

Run `776400573968368`, branch `genie-build-bakehouse2`, mode `edit` (allow_execute). Date 2026-12-19.

## What was done

* Branch check (read-only, Repos API): Git folder `mbp-bakehouse2` is on `genie-build-bakehouse2`.
* Installed the SDK wheel `genie_ontology_modeled_knowledge_sdk-0.2.0` from `/Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/releases/0.2.0/` into the session (not vendored; the `config` module came from the wheel).
* `load_config` + `validate_config`: 0 errors.
* `expand_tables`: 4 tables (`samples.bakehouse.sales_customers` 12 cols, `sales_franchises` 10, `sales_suppliers` 10, `sales_transactions` 10).
* `check_access`: no problems.
* Target catalog `hls_fde_dev` exists. Target schema `hls_fde_dev.bakehouse2_ontology` does not exist yet; expected, since the `ontology-metric-views` bundle schema resource creates it at deploy (wave 3). Not an access problem.
* No `supplemental_volume_dirs` or `dashboard_inputs` configured, so nothing to list.
* Wrote `docs/inputs_report.md` sections Config, Source tables, Supplemental inputs, Access problems (`none`), Date. Kept the setup-written `<!-- previews:start -->...<!-- previews:end -->` block unchanged below them.

## Checks

| Check | Result |
|---|---|
| validate_config 0 errors | pass |
| inputs_report lists every expanded table | pass (re-read the file and matched all 4 names) |
| Access problems says `none` | pass |

## Decisions / notes

* Read-only on Unity Catalog: no CREATE, no grants, no Git commands.
* The previews block records `mv_relationships` as `unknown` (DDL probe not run). All previews are `off` for run 1, so no action is needed in this session.

## Files modified

* `docs/inputs_report.md`

## Requests

None.
