# Session 74 (wave 2-13): TPC-H Agent and Dashboard Deploy (B20, B21, B22, B32)

Run 766096338990328, branch `mg-genie-ontology-build-2-plan` (checked read-only; working tree clean at start), mode edit (execute and deploy allowed). Plan: `docs/plans/build-2/74_tpch_agents_dashboard_deploy.md`. Status: **pass**.

## What was done

1. **Dashboard (task 1).** `gos-render-dashboards build --metric-views examples/tpch/ontology-metric-views/metric_views --relationships .../relationships/tpch_supply_chain.yml` (to `/tmp`): 7 datasets, 3 pages. The output is byte-identical to the committed `dashboards/tpch_supply_chain.lvdash.json`, so the file was not edited (the session 62 blocker is gone: the committed file has content). `validate_dashboard`: 0 errors. `render --params examples/tpch/docs/registration/resolved_target.json` output equals the existing `.rendered/` copy, with no leftover tokens. `EXPLAIN` of the 7 rendered datasets on the bundle warehouse: 7 of 7 ok.
2. **Agent (task 2).** `geniespace render agents <tmp> --params examples/tpch/docs/registration/resolved_target.json --check`: exit 0, "target schema and 7 identifiers resolve". `validate_space`: 0 errors for the source and the rendered file. The rendered output equals the existing `.rendered/` copy.
3. **Deploy (task 3).** `bundle validate --strict -t dev`: Validation OK. `bundle plan -t dev`: `create dashboards.tpch_supply_chain`, 1 to add, 0 to change, 0 to delete, 1 unchanged (the Genie Agent). `deploy_guard` on those entries, with project resources `dashboards.tpch_supply_chain` and `genie_spaces.tpch_supply_chain_agent`: 0 problems. Negative control (delete of a foreign job): refused. The guard input came from the text plan; the 209k-char JSON plan was not read in full, only its first entry (the dashboard `create`, `published: true`, `embed_credentials: false`). `bundle deploy -t dev`: 1 created, 0 changed, 0 deleted, 1 unchanged. Only this bundle was deployed.
4. **dashboard_probe (task 4).** Dashboard `01f1fac0c6f51e4f900f8209a00e8564` (`[dev matthew_giglia] TPC-H Supply Chain`): ACTIVE, published revision 2026-12-18T08:55:30.727Z (draft update 08:55:30.515Z, during this run), `embed_credentials` false, warehouse `24087b85239cacac`, ACL = developer CAN_MANAGE + `admins` CAN_MANAGE. All 7 dataset queries of the deployed draft SUCCEEDED with rows (7, 7, 7, 1050, 7, 7, 150). Relationships survived: the deployed `relationshipGraphs` equal the rendered file (6 sources, 5 MANY_TO_ONE relationships), so no suggest-model file was written. Recorded in `examples/tpch/docs/dashboards/dashboard_probe.md`.
5. **Router plan (task 5).** `subagents_mode` = suggest (source override). `plan_routers` returned 0 plans: one agent, `tpch_supply_chain_agent` (7 metric views), in domain `tpch_supply_chain`. Written to `examples/tpch/docs/previews/subagents.md` (from `render_subagents_preview` plus a result section).

## Resolved targets (dev)

* Dashboard `dashboards.tpch_supply_chain`: `01f1fac0c6f51e4f900f8209a00e8564`
* Genie Agent `genie_spaces.tpch_supply_chain_agent`: `01f1e8a428241105b01bbc2f4e355e30` (unchanged by this deploy)
* Bundle deployment `3592947509480310`, version 4, commit `8310201`

## Decisions

* Rendering went to `/tmp` and was compared with the gitignored `.rendered/` copies. Both were identical, so no SDK or shell write touched the workspace tree.
* No `docs/deployment/` file was written: the project rule keeps workspace ids in `docs/sessions/` only, so they are recorded here.

## Files changed

* examples/tpch/docs/dashboards/dashboard_probe.md (new)
* examples/tpch/docs/previews/subagents.md (new)

## Checks

| Check | Result |
|---|---|
| dashboard build identical / validate_dashboard / EXPLAIN 7 | pass |
| agent_check (render --check + validate_space) | pass |
| bundle validate --strict -t dev | pass |
| deploy_guard (+ negative control) | pass |
| bundle deploy -t dev | pass |
| dashboard_probe (7/7 rows, published in this run, viewer credentials) | pass |
| router_plan (no router) | pass |

No pytest run: no code or test file changed in this session.

## Requests

* none
