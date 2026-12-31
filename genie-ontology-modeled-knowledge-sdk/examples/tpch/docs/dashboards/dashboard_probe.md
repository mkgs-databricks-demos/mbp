# TPC-H companion dashboard probe (dev)

Build 2, wave 2-13, session 74. Bundle `examples/tpch/ontology-genie-agents`, target `dev`, resource `dashboards.tpch_supply_chain`. Workspace ids are in the session summary only.

## Deployment

| Item | Result |
|---|---|
| `bundle plan -t dev` | 1 to add (`dashboards.tpch_supply_chain`), 0 to change, 0 to delete, 1 unchanged (the Genie Agent) |
| `deploy_guard` | 0 problems (negative control: a delete of a foreign job is refused) |
| `bundle deploy -t dev` | 1 created, 0 changed, 0 deleted, 1 unchanged; deployed in this build run |
| `bundle summary` | lists the dashboard and the agent |
| Published | yes; the published revision was created at deploy time (same second as the draft update) |
| `embed_credentials` | `false` (viewer credentials, D5) |
| Permissions | deploying developer CAN_MANAGE, `admins` CAN_MANAGE; no other grants |
| Warehouse | the bundle `warehouse_id` override |

## Dataset probe

Each dataset query of the deployed dashboard (draft `serialized_dashboard`) run read-only as the developer on the dashboard's warehouse.

**Result: 7 of 7 datasets SUCCEEDED and returned rows.**

| Dataset | Status | Rows |
|---|---|---|
| `ds_tpch_supply_chain_fulfillment` | SUCCEEDED | 7 |
| `ds_tpch_supply_chain_market_share` | SUCCEEDED | 7 |
| `ds_tpch_supply_chain_orders` | SUCCEEDED | 7 |
| `ds_tpch_supply_chain_profit` | SUCCEEDED | 1050 |
| `ds_tpch_supply_chain_returns` | SUCCEEDED | 7 |
| `ds_tpch_supply_chain_revenue` | SUCCEEDED | 7 |
| `ds_tpch_supply_chain_supply_cost` | SUCCEEDED | 150 |

## Relationships

Relationships survived the deploy: the deployed draft has 1 `relationshipGraphs` entry with 6 sources and 5 relationships (all `CARDINALITY_MANY_TO_ONE`; 4 on `order_year` to the orders dataset, 1 on `part_type` from profit to supply cost), the same as the committed file. No suggest-model fallback file was needed.

## Pre-deploy checks

* `gos-render-dashboards build` from the registered metric views and `relationships/tpch_supply_chain.yml`: 7 datasets, 3 pages; output identical to the committed `dashboards/tpch_supply_chain.lvdash.json`.
* `validate_dashboard`: 0 errors. `EXPLAIN` of the 7 rendered datasets: 7 of 7 ok.
