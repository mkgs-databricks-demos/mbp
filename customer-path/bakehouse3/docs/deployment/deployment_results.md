# Deployment Results: bakehouse_retail_sales (dev)

Session 09, wave 5, build run 303143592144033 (started 2026-12-21T07:09:11Z), 2026-12-21. Bundle `ontology-genie-agents`, target `dev`, CLI 1.32.0, direct engine. Branch `genie-build-bakehouse3` at commit `92de975a81db`. Supersedes the run 457528214461507 results (dashboard_probe fail, dashboards entry missing); the dashboards entry and the `**/*.lvdash.json` sync exclude are now in the bundle.

## Deploy

| Step | Result |
| --- | --- |
| geniespace render --check | pass: target schema and 3 identifiers resolve |
| gos-render-dashboards render | pass: `.rendered/bakehouse_retail_sales.lvdash.json` written |
| check_dashboard_data_access | pass: `{mode: viewer, embed_credentials: false}`, no problems |
| bundle validate --strict --target dev | pass |
| bundle plan --target dev | `resources.dashboards.bakehouse_retail_sales` create; `resources.genie_spaces.bakehouse_retail_sales_agent` skip (unchanged) |
| deploy_guard | pass: no problems (project_resources = `resources.dashboards.bakehouse_retail_sales`, `resources.genie_spaces.bakehouse_retail_sales_agent`) |
| bundle deploy --target dev | pass at 2026-12-21T07:12:43Z: 1 created, 0 changed, 0 deleted, 1 unchanged (deployment 159535215550143, version 2); one deploy for agent and dashboard |

## Agents

| Resource key | Space id | Deploy time (UTC) | Probe question | Attachment | Query state | Error |
| --- | --- | --- | --- | --- | --- | --- |
| bakehouse_retail_sales_agent | 01f1fd09fe151831b3c5692dc3371949 | 2026-12-21T07:12:43Z (deployment v2, resource unchanged; space create_time 06:44:38Z, update_time 06:45:02Z from run 457528214461507) | What is the average transaction value by payment method? | query (+ text) | SUCCEEDED (3 rows; conversation 01f1fd0df9a810269725b52569d27be1) | none |

Note: the agent definition did not change since run 457528214461507, so the deploy in this run kept the space as is (plan `skip`). Its `update_time` is therefore older than this build run's start. The probe above ran in this run against the deployed space.

## Dashboard

| Resource key | Dashboard id | Published | Data access | Run-as | Datasets executed / total | Failed datasets |
| --- | --- | --- | --- | --- | --- | --- |
| bakehouse_retail_sales | 01f1fd0deb251ffa99619cd986bcca00 | yes (published revision 2026-12-21T07:12:44.983Z, lifecycle ACTIVE) | viewer (embed_credentials false) | deploying user (matthew.giglia@databricks.com; dashboard_run_as empty) | 6 / 6 SUCCEEDED on warehouse 24087b85239cacac | none |

`dashboard_probe`: **pass**. Created by the same bundle deploy as the agent (07:12:43Z, after the build run started). All 6 dataset queries of `.rendered/bakehouse_retail_sales.lvdash.json` (customer_activity, sales, supplier_coverage and their 3 KPI datasets) returned SUCCEEDED through the Statement Execution API. The rendered file keeps 1 relationship graph over the 3 metric view datasets.

## Routers

None: session 08c planned a single agent, so no router file exists (`subagent_grants` skip).
