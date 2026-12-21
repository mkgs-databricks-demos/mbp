# Session 09 (wave 5, re-run): Genie Agent Deployment & Probe

Date: 2026-12-21. Job 570254609566374, run 303143592144033 (started 07:09:11Z), task w5_session, branch genie-build-bakehouse3 at 92de975 (confirmed), mode edit (allow_execute, allow_deploy), continuation 0. Status: **pass**.

The runner UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` did not load, so I used the workspace fallback SKILL.md. I installed SDK 0.2.3 from `sdk_wheels/releases/0.2.3/`.

## Context

Run 457528214461507 failed `dashboard_probe` because `resources/dashboards.yml` was empty. Its two requests have since been fixed: the `bakehouse_retail_sales` dashboards entry exists, and `sync.exclude: ["**/*.lvdash.json"]` is set in `ontology-genie-agents/databricks.yml`.

## What was done

1. Rendered the agent with `geniespace render agents .rendered --params ../docs/registration/resolved_target.json --check`. The schema and 3 identifiers resolve. Rendered the dashboard with `gos-render-dashboards render`.
2. Ran `check_dashboard_data_access` on the overrides value (viewer, embed_credentials false). It returned []. I read the overrides but did not print or edit them.
3. `bundle validate --strict --target dev` returned OK. `bundle plan -o json` showed the dashboard as create and the genie space as skip. `deploy_guard(plan, [dashboards.bakehouse_retail_sales, genie_spaces.bakehouse_retail_sales_agent])` returned [].
4. Ran one `bundle deploy --target dev` at 07:12:43Z under owner authorization (2) ("`bundle.deploy` on the bundle ontology-genie-agents (dev target)"). It produced deployment 159535215550143 v2: 1 created, 1 unchanged. Dashboard id `01f1fd0deb251ffa99619cd986bcca00`, published 07:12:44.983Z, embed_credentials false. Space id `01f1fd09fe151831b3c5692dc3371949` (unchanged).
5. Agent probe: "What is the average transaction value by payment method?" returned a query attachment with state SUCCEEDED and 3 rows (conversation `01f1fd0df9a810269725b52569d27be1`).
6. dashboard_probe: I ran all 6 dataset queries of the rendered file on warehouse 24087b85239cacac. All 6 returned SUCCEEDED. 1 relationship graph is kept. Run-as is the deploying user.
7. Updated `docs/deployment/deployment_results.md`.

## Decisions and notes

* The space definition did not change, so the deploy in this run left the space as is. Its `update_time` (06:45:02Z) is from run 457528214461507 and is earlier than this run's start. The deployed space matches the final code, and it was included in this run's deployment v2 as unchanged. I did not edit the agent file to force an update: that file belongs to session 08, and an edit just to change the timestamp would hide the issue rather than fix it. If the gate strictly requires a space `update_time` newer than the run start, it will flag this. That needs an owner decision, not a code fix.
* subagent_grants: skipped, because there is no router (session 08c planned a single agent).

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
| dashboard_probe | pass (6/6) |
| subagent_grants | skipped: no router |

## Files modified

* `docs/deployment/deployment_results.md`

## Assets changed

* Dashboard `01f1fd0deb251ffa99619cd986bcca00` (resources.dashboards.bakehouse_retail_sales, created and published by the bundle deploy)

## Requests

None.
