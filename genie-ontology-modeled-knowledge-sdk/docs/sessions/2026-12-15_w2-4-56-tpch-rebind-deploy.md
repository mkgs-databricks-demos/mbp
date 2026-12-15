# Session 56 (wave 2-4): TPC-H Renamed Bundles Deploy and Registration Check (B13, B30)

## Run 605072441871957 (re-run after P2-4): **pass**

Mode `edit` (allow_execute, allow_deploy). Git folder on `mg-genie-ontology-build-2-plan` at HEAD `0b84ed9`. `.local/build-2.json` has `tpch_rebind: done`.

### Rebind check (`rebind_clean`)
* `bundle plan -t dev -o json`, metric views: `jobs.register_metric_views` update (the only real change is `edit_mode` UI_LOCKED -> EDITABLE; the name is the same), and `schemas.ontology_schema` and `schemas.ontology_schema.grants` skip. Text plan: `0 to add, 1 to change, 0 to delete, 2 unchanged`.
* Agents: `genie_spaces.tpch_supply_chain_agent` skip. Text plan: `0 to add, 0 to change, 0 to delete, 1 unchanged`.
* `setup_project.deploy_guard(plan, project_resources)` returned `[]` for both. Negative control: a `delete` of an unowned job returned a problem, as expected.
* The CLI cannot run from a serverless notebook shell (`only supported for interactive use from the web terminal`), so the plans came from the build's CLI tool. The guard was fed each resource's `action` and the non-skip `changes` from that JSON.

### Deploy and registration (`registration_job`)
* Metric-views deploy: `0 created, 1 changed, 0 deleted, 2 unchanged` (deployment version 6).
* `register_metric_views` run `696993718502510` (job `1000154254892119`). It started at 1797340697687 ms, after the build run's start at 1797340412450, and ended TERMINATED/SUCCESS. Tasks `generate_manifest`, `register_each_mv`, `smoke_test` and `cardinality_test` were all SUCCESS. `register_each_mv` for_each stats: 7 total, 7 succeeded, 0 failed. The B30 notebook registers every MV.
* Agents deploy: `0 created, 0 changed, 0 deleted, 1 unchanged`.
* `bundle validate --strict -t dev`: Validation OK for both bundles.

### Task 3: ids before and after the rename
| Resource | Before (owner P2-4, old bundles) | After (`bundle summary`, renamed bundles) |
|---|---|---|
| `register_metric_views` job | `1000154254892119` | `1000154254892119` |
| `ontology_schema` | `hls_fde_dev.dev_matthew_giglia_ontology` | `hls_fde_dev.dev_matthew_giglia_ontology` |
| `tpch_supply_chain_agent` Genie space | `01f1e8a428241105b01bbc2f4e355e30` | `01f1e8a428241105b01bbc2f4e355e30` |

All unchanged. Neither bundle created or deleted anything.

### Files
* `examples/tpch/docs/deployment/b13_rebind.md`: updated to PASS, with the plan and deploy tables (no ids). The earlier blocked record is kept below them.

### Notes for the owner
* Runbook cleanup is now unblocked: delete `/tmp/tpch-state-backup` and the old `~/.bundle/ontology-metric-views/dev` and `~/.bundle/ontology-genie-agents/dev` folders by hand. Never run `bundle destroy` on the old bundles. Session 56 did not do this (outside its scope).
* The job is now `EDITABLE` rather than `UI_LOCKED`. The bundle config sets `edit_mode: EDITABLE` (plan `new_state`). Whether that comes from the source-linked deploy default was not checked.

---

## Run 1052560486948722 (earlier): blocked

Run `1052560486948722`, mode `edit` (allow_execute, allow_deploy), branch `mg-genie-ontology-build-2-plan` (Git folder confirmed on it, HEAD `85992c0`). Status: **blocked**.

## Problem

Manual prerequisite P2-4 is not done. `.local/build-2.json` holds `pages_domain_id`, `bi_import_sample`, `subagent_probe` but no `tpch_rebind`. Plan 56 and the runbook say not to deploy on an empty state.

## Evidence

* `bundle plan -t dev -o json` in `examples/tpch/ontology-metric-views`: `create` for `resources.jobs.register_metric_views`, `resources.schemas.ontology_schema` and `resources.schemas.ontology_schema.grants`; 0 deletes. The state path is `~/.bundle/tpch-ontology-metric-views/dev/state`, so the renamed bundle has no bound resources.
* `bundle plan -t dev` in `examples/tpch/ontology-genie-agents`: failed before planning, `.rendered/tpch_supply_chain_agent.geniespace.json` missing (runbook step 4 renders it; session 56 did not render it because `.rendered/` is outside its owned paths and the bind is not done).
* `deploy_guard` not run: the plan's creates already stop the deploy under plan 56, whatever the guard says.

## Actions not taken

* No `bundle deploy` of either bundle, no `register_metric_views` run (all approved, but the plan forbids deploying over creates).
* Task 3 (compare job and Genie space ids before/after) not possible without the bind.

## Files

* `examples/tpch/docs/deployment/b13_rebind.md` (new): blocked record, plan table, unblock steps. No ids.

## Requests

* Owner (high): run runbook `docs/runbooks/b13_tpch_bundle_rename.md` steps 1-5 for both bundles, confirm 0 creates / 0 deletes, set `"tpch_rebind": "done"` in `.local/build-2.json`, then re-run session 56.
