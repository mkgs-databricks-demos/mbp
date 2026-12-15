# Session 56 (wave 2-4): TPC-H Renamed Bundles Deploy and Registration Check (B13, B30)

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
