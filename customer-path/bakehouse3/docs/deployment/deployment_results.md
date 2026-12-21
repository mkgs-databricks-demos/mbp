# Deployment Results: bakehouse_retail_sales (dev)

Session 09, wave 5, build run 392865100863850 (started 2026-12-21T12:51:07.990Z), 2026-12-21. Bundle `ontology-genie-agents`, target `dev`, CLI 1.32.0, direct engine, SDK 0.2.3 (wheel). Branch `genie-build-bakehouse3` at commit `f37b4c446d3a`. Supersedes the run 840835739704265 results.

**Freshness: fresh: unchanged in this run's bundle plan.** This run's `bundle plan` (accepted by `deploy_guard`) lists both resources as `skip` (unchanged), so the deployed space and dashboard already match what this commit renders. The deploy was a no-op (0 created, 0 changed, 2 unchanged). Earlier deploy times: space `update_time` 2026-12-21T06:45:02.195Z (run 457528214461507); dashboard published revision 2026-12-21T07:12:44.983Z (run 303143592144033). Per the wave 5 gate, this counts as fresh; all probes below ran in this run.

## Deploy

| Step | Result |
| --- | --- |
| geniespace render --check | pass: target schema and 3 identifiers resolve |
| gos-render-dashboards render | pass: `.rendered/bakehouse_retail_sales.lvdash.json` written |
| check_dashboard_data_access | pass: `{mode: viewer, embed_credentials: false}`, no problems |
| bundle validate --strict --target dev | pass |
| bundle plan --target dev -o json | `resources.dashboards.bakehouse_retail_sales` skip; `resources.genie_spaces.bakehouse_retail_sales_agent` skip (unchanged) |
| deploy_guard | pass: no problems (project_resources = `resources.dashboards.bakehouse_retail_sales`, `resources.genie_spaces.bakehouse_retail_sales_agent`) |
| bundle deploy --target dev | command succeeded at 2026-12-21T12:55:26Z: 0 created, 0 changed, 0 deleted, 2 unchanged (no-op); one deploy for agent and dashboard |

## Agents

| Resource key | Space id | Deploy time (UTC) | Probe question | Attachment | Query state | Error |
| --- | --- | --- | --- | --- | --- | --- |
| bakehouse_retail_sales_agent | 01f1fd09fe151831b3c5692dc3371949 | fresh: unchanged in this run's bundle plan (earlier deploy: update_time 2026-12-21T06:45:02.195Z) | What is the average transaction value by payment method? | query (+ text) | SUCCEEDED (3 rows; conversation 01f1fd3dd6f81cab839e9a4f32d05510, 12:56:12Z) | none |

## Dashboard

| Resource key | Dashboard id | Published | Data access | Run-as | Datasets executed / total | Failed datasets |
| --- | --- | --- | --- | --- | --- | --- |
| bakehouse_retail_sales | 01f1fd0deb251ffa99619cd986bcca00 | yes (fresh: unchanged in this run's bundle plan; earlier publish 2026-12-21T07:12:44.983Z; lifecycle ACTIVE) | viewer (embed_credentials false) | deploying user (matthew.giglia@databricks.com; dashboard_run_as empty) | 6 / 6 SUCCEEDED on warehouse 24087b85239cacac | none |

`dashboard_probe`: **pass**. The dashboard is fresh: unchanged in this run's bundle plan (earlier publish 07:12:44.983Z). In this run, all 6 dataset queries of `.rendered/bakehouse_retail_sales.lvdash.json` (customer_activity, sales, supplier_coverage and their 3 KPI datasets) returned SUCCEEDED through the Statement Execution API. The rendered file keeps 1 relationship graph over the 3 metric view datasets.

## Routers

None: session 08c planned a single agent, so no `*_router_agent.geniespace.json` exists. `subagent_grants`: pass (not triggered: no router).
