# B13 rebind: TPC-H renamed bundles (dev)

Record for build-2 wave 2-4, session 56. Runbook: [b13_tpch_bundle_rename.md](../../../../docs/runbooks/b13_tpch_bundle_rename.md). No resource ids are recorded here.

## Status: PASS, both bundles deployed (build run 605072441871957)

Owner item P2-4 (bind) is done (`tpch_rebind: done`). The owner bound the job, schema and Genie space and deployed the metric-views bundle once before this run (see the build-2 hand-off summary).

## Pre-deploy plan, rebind check (2026-12-15, CLI 1.31.0)

| Bundle | `bundle plan -t dev` | Creates | Updates | Deletes | `deploy_guard` |
|---|---|---|---|---|---|
| `tpch-ontology-metric-views` | `0 to add, 1 to change, 0 to delete, 2 unchanged` | 0 | 1: `jobs.register_metric_views` (only `edit_mode` UI_LOCKED -> EDITABLE; name unchanged) | 0 | `[]` (no problems) |
| `tpch-ontology-genie-agents` | `0 to add, 0 to change, 0 to delete, 1 unchanged` | 0 | 0 (`genie_spaces.tpch_supply_chain_agent`: skip) | 0 | `[]` (no problems) |

`rebind_clean`: both plans had 0 creates and 0 deletes. `deploy_guard` ran on the actions and changes from the `-o json` plans (negative control: a `delete` of an unowned resource was refused).

## Deploy and registration

| Step | Result |
|---|---|
| `bundle deploy -t dev` metric views | `0 created, 1 changed, 0 deleted, 2 unchanged` |
| `register_metric_views` run (started after the build run) | SUCCESS; `generate_manifest`, `register_each_mv`, `smoke_test`, `cardinality_test` SUCCESS; `register_each_mv` 7 of 7 iterations succeeded, 0 failed |
| `bundle deploy -t dev` Genie agents | `0 created, 0 changed, 0 deleted, 1 unchanged` |
| `bundle validate --strict -t dev` (both) | Validation OK |

The job, schema and Genie space are the same objects as before the rename. The ids are compared in the session summary, not here.

## Earlier blocked attempt (build run 1052560486948722)

| Bundle | `bundle plan -t dev` | Creates | Deletes | deploy_guard |
|---|---|---|---|---|
| `tpch-ontology-metric-views` | ran | 3 (`jobs.register_metric_views`, `schemas.ontology_schema`, `schemas.ontology_schema.grants`) | 0 | not needed: creates alone stop the deploy (plan 56) |
| `tpch-ontology-genie-agents` | failed before planning: `.rendered/tpch_supply_chain_agent.geniespace.json` missing (render step not run) | n/a | n/a | n/a |

The metric-views plan shows `create` for the job and the schema, meaning the renamed bundle's state under `~/.bundle/tpch-ontology-metric-views/dev` is empty and nothing is bound. Deploying would create a second registration job and try to create the schema again.

Resolved by the owner's P2-4 binds; see the status above.
