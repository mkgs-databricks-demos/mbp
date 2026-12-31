# Session 74: TPC-H Agent and Dashboard Deploy (dogfood B20, B21, B22, B32)

## Scope
Regenerate the TPC-H dashboard from the registered metric views, render the agent with `--check`, and deploy the TPC-H agents bundle once (agent and dashboard together, D1, D5). The TPC-H domain has 7 metric views, so no router is created; record the `router_plan` result.

## Context
* Sessions 62 and 68 produced the dashboard file and the bundle resource. Run `deploy_guard` before deploy.
* In dev mode the deploy publishes the dashboard with viewer credentials (`embed_credentials: false`), owned by the developer, with no grants beyond the deployer and `admins` (D5, revised 2026-12-15). Record the publish state, `embed_credentials` and permissions.

## Tasks
1. `gos-render-dashboards`; `validate_dashboard`; every dataset `EXPLAIN`s.
2. `geniespace render --params examples/tpch/docs/registration/resolved_target.json --check`.
3. `bundle plan` + guard; `bundle deploy -t dev`.
4. `dashboard_probe`: run each dataset query of the deployed dashboard as the developer (read-only) and record row counts in `examples/tpch/docs/dashboards/dashboard_probe.md`; record whether relationships survived (else write the suggest model to `examples/tpch/docs/dashboards/`).
5. `subagents.plan_routers` result for TPC-H in `examples/tpch/docs/previews/subagents.md` (expected: no router).

## Acceptance Criteria
- [ ] Gate checks `dashboard_probe` (deployed in this run, every dataset returns rows) and `agent_check`.

## Owned Paths / Assets
- `examples/tpch/ontology-genie-agents/**`, `examples/tpch/docs/deployment/**`, `examples/tpch/docs/dashboards/**`, `examples/tpch/docs/previews/subagents.md`
- `bundle:examples/tpch/ontology-genie-agents (target dev)`

## Dependencies
- Session 73.
