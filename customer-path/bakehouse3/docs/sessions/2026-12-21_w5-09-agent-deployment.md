# Session 09 (wave 5): Genie Agent Deployment & Probe

Date: 2026-12-21. Job 570254609566374, run 457528214461507, task w5_session, branch genie-build-bakehouse3 (confirmed), mode edit (allow_execute, allow_deploy), continuation 0. Status: **fail** (dashboard_probe).

The runner UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` did not load, so the workspace fallback `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md` was used. SDK 0.2.3 was installed from the `sdk_wheels` volume (`releases/0.2.3/`).

## What was done

1. Rendered the agent with `geniespace render agents .rendered --params ../docs/registration/resolved_target.json --check`. The schema and 3 identifiers resolve. Rendered the dashboard with `gos-render-dashboards render`.
2. `check_dashboard_data_access` on the overrides value returned no problems (viewer, embed_credentials false). The overrides were read but not printed or edited.
3. `bundle validate --strict --target dev` passed. `bundle plan -o json` had one create, for `resources.genie_spaces.bakehouse_retail_sales_agent`. `deploy_guard` returned `[]`.
4. `bundle deploy --target dev` ran under owner authorization (1) and (2) ("`bundle.deploy` on the bundle ontology-genie-agents (dev target)"). It created 1 resource. Genie space id: `01f1fd09fe151831b3c5692dc3371949`.
5. Probe: "What is the average transaction value by payment method?" returned a query attachment with state SUCCEEDED and 3 rows (conversation `01f1fd0a09d31e8bb7cf54bf29c324fe`).
6. dashboard_probe: no dashboard was deployed. I ran all 6 dataset queries of the rendered file on the target warehouse, and all 6 SUCCEEDED.

## Problem and root cause

`features.companion_dashboard.enabled` is true and the dashboard file exists (session 08b), but `ontology-genie-agents/resources/dashboards.yml` still has `dashboards: {}`. No session wrote the `dashboard.bundle_resource("bakehouse_retail_sales")` entry. Session 08 owns `ontology-genie-agents/resources/**`, but its plan only writes genie_spaces entries. Session 08b owns only `dashboards/**`. The `sync: exclude: ["**/*.lvdash.json"]` block in `databricks.yml` is also still commented out, and no session owns `databricks.yml`. This session cannot edit either file because it owns only `docs/deployment/**`. So the deploy could not publish the dashboard, and no dashboard id exists.

## Decisions

* I deployed the agents anyway. The guard was clean and the deploy was authorized, and the agent probe needs a deployed space. When session 09 re-runs after the fix, one deploy will update the agent and create the dashboard together, which meets the gate.
* The plan was recorded as a resource/action summary in `docs/deployment/deployment_results.md` and not as raw JSON. The raw JSON contains a literal catalog and schema.

## Checks

| Check | Result |
| --- | --- |
| branch | pass |
| render --check (agents) | pass |
| dashboard render | pass |
| dashboard_data_access | pass |
| bundle validate --strict (ontology-genie-agents dev) | pass |
| deploy_guard | pass |
| bundle deploy | pass |
| agent_probe | pass |
| dashboard_probe | fail: dashboard not in bundle resources |
| subagent_grants | skipped: no router |

## Files modified

* `docs/deployment/deployment_results.md` (new)

## Assets changed

* Genie space `01f1fd09fe151831b3c5692dc3371949` (created by the bundle deploy)

## Requests

* Session 08: add the `bakehouse_retail_sales` entry from `dashboard.bundle_resource` to `ontology-genie-agents/resources/dashboards.yml`.
* Owner: uncomment `sync: exclude: ["**/*.lvdash.json"]` in `ontology-genie-agents/databricks.yml` once the dashboards entry exists. Also update plan 08 so it writes the dashboards entry, then re-run session 09.
