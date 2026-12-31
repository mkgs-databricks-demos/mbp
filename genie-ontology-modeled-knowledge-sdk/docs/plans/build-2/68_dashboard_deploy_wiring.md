# Session 68: Dashboard Deploy Wiring and Relationships in DAB 2 (B21, B22)

## Scope
`resources.dashboards.<domain>` inside the agents bundle (template and TPC-H) with per-target `dashboard_data_access` (default `viewer`, rendered as `embed_credentials: false`; `owner` renders `true`), `dashboard_run_as` and `dashboard_permissions` (default: no grants beyond the deployer and `admins`). No `dashboard_publish` variable: a bundle deploy always publishes (D5, revised 2026-12-15); the dashboard's semantic model rendered only from the relationship file (fallback: suggest); plan 09 deploys agents and dashboard together. Validate only; session 74 deploys.

## Context
* [REQUESTS B21](REQUESTS.md#b21-dashboard-deploy), [B22](REQUESTS.md#b22-dashboard-relationships-ga); D1 (in DAB 2), D3, D5 (dev mode, published with viewer credentials, owned by the developer; revised 2026-12-15).
* B17 verdicts: dev-mode naming and publish state; whether relationships and `dataset_catalog` survive deploy. If relationships did not survive, write the model to `docs/dashboards/` with the Genie Code import step.
* Many-to-One and One-to-Many single equality joins only; others skipped and reported.
* `genie_agents.yml` and agent files are session 67's (same wave).

## Tasks
1. `templates/ontology-genie-agents/databricks.yml`: the dashboard variables next to `agent_permissions`; `resources/dashboards.yml`.
2. `dashboard.py`: semantic model from `relationships.render_dashboard_model`; skip-and-report rules.
3. `setup_project.py`: overrides writer includes the dashboard variables.
4. `templates/run/plans/09_agent_deployment.md`: one deploy for agents and dashboard; `dashboard_probe` check text.
5. TPC-H agents bundle: same resource and variables.
6. Tests: template validates with and without a `dashboard_data_access: owner` override; the rendered dashboard has `embed_credentials: false` by default and no `dashboard_publish` variable exists; cross-subdomain relationship rendered; unsupported cardinality reported.

## Acceptance Criteria
- [ ] `bundle validate --strict -t dev` passes for the template and TPC-H agents bundles; `pytest` and `lint` pass.

## Owned Paths
- `templates/ontology-genie-agents/databricks.yml`, `templates/ontology-genie-agents/resources/dashboards.yml`, `templates/ontology-genie-agents/README.md`, `src/genie_ontology_modeled_knowledge_sdk/dashboard.py`, `src/genie_ontology_modeled_knowledge_sdk/setup_project.py`, `templates/run/plans/09_agent_deployment.md`, `tests/test_template_agent_bundle.py`, `tests/test_dashboard.py`, `tests/test_setup_project.py`, `examples/tpch/ontology-genie-agents/databricks.yml`, `examples/tpch/ontology-genie-agents/resources/dashboards.yml`

## Dependencies
- Sessions 55, 58, 62.
