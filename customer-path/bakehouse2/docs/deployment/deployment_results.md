# Deployment Results: bakehouse_retail_sales (dev)

Session 09, wave 5, build run `557758343291315` (job `666197277893038`). Bundle `ontology-genie-agents` (`bakehouse2-ontology-genie-agents`), target `dev`, Git `genie-build-bakehouse2` at `0826642`. One `bundle deploy --target dev` at 2026-12-19T17:50Z (UTC) deployed the agent and the companion dashboard together: `Resources: 2 created, 0 changed, 0 deleted`.

Pre-deploy: agents rendered with `geniespace render --params docs/registration/resolved_target.json --check` (target schema and 3 identifiers resolve); dashboard rendered with `gos-render-dashboards render`; `check_dashboard_data_access` returned no problems (`viewer`, `embed_credentials: false`); `bundle validate --strict --target dev` OK; `bundle plan --target dev -o json`: 2 creates (`resources.dashboards.bakehouse_retail_sales`, `resources.genie_spaces.bakehouse_retail_sales_agent`), `deploy_guard` returned no problems.

## Agents

| Resource key | Space id | Deploy time (UTC) | Probe question | Attachment type | Query state | Error |
|---|---|---|---|---|---|---|
| `genie_spaces.bakehouse_retail_sales_agent` | `01f1fbd4a723131597ab3ba313b0fddd` | 2026-12-19T17:50:18Z | How many active customers did we have by customer country, and what was revenue per customer? | query (+ text) | SUCCEEDED | none |

The probe query used `mv_bakehouse_retail_sales_customer_activity` (`Customer Country`, `MEASURE(Active Customers)`, `MEASURE(Revenue per Customer)`). Conversation `01f1fbd4bb3d1396bdab5d4f0bd8ce4a`, message `01f1fbd4bb5e1ae28e2fae56d3791f18`.

## Dashboard

| Resource key | Dashboard id | Published | Data access | Run-as | Datasets executed / total | Failed datasets |
|---|---|---|---|---|---|---|
| `dashboards.bakehouse_retail_sales` | `01f1fbd4a70d1adb8d3b06c3c698f213` | yes (published revision 2026-12-19T17:50:18Z) | viewer, `embed_credentials: false` | deploying user (`dashboard_run_as` empty) | 6 / 6 SUCCEEDED | none |

Dataset queries from `dashboard.dataset_queries` on the rendered file, run with `statement_execution` on the target warehouse: `ds_bakehouse_retail_sales_customer_activity` (48 rows), `ds_bakehouse_retail_sales_sales` (48), `ds_bakehouse_retail_sales_supplier_coverage` (48), `ds_bakehouse_retail_sales_customer_activity_kpi` (1), `ds_bakehouse_retail_sales_sales_kpi` (1), `ds_bakehouse_retail_sales_supplier_coverage_kpi` (1).

Relationships kept (`relationshipGraphs`): `customer_activity_to_supplier_coverage_by_franchise`, `sales_to_supplier_coverage_by_franchise` (both many-to-one on `franchise_id`).

## Routers

None. Session 08c took the skip path (subagents_mode off, one agent), so there is no `*_router_agent` entry and `subagent_grants` is skip.
