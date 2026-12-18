# Session 09: Genie Agent Deployment & Probe

## Scope
Render and deploy the `ontology-genie-agents` bundle to the `{{bundle_target}}` target in one `bundle deploy` that deploys the Genie Agents and the companion dashboard together (B21), ask each deployed agent one sample question, check that every dashboard dataset query executes, and record the space ids, the dashboard id and the results in `docs/deployment/`. This is the only session in its wave, because it deploys.

## Context
* Skill: none required. `ontology-genie-agents/README.md` documents the render step, the overrides file and deploy (`genie_spaces` resource, `engine: direct`).
* Workspace values come from the gitignored `ontology-genie-agents/.databricks/bundle/{{bundle_target}}/variable-overrides.json`, written by the owner. Never print, edit or commit it. If it is missing, stop with `status: "blocked"`.
* Approvals: `bundle.deploy` of `ontology-genie-agents` (`{{bundle_target}}`) is in the session's `authorizations`. Asking a question through the Genie conversation API is a read of the deployed agent.
* Deploy guard (B7): before the `bundle deploy`, run `bundle plan --target {{bundle_target}} -o json` in `ontology-genie-agents/` and pass the output to `genie_ontology_modeled_knowledge_sdk.setup_project.deploy_guard(plan, project_resources)`. `project_resources` are the resource keys this bundle defines (agents, routers and dashboards: `resources.<type>.<key>` from `bundle validate --target {{bundle_target}} -o json`). A non-empty result means the plan would delete, recreate or rename a resource this project did not create (for example another project's resources in the same `workspace.root_path` state). Do not deploy: stop with `status: "blocked"`, list the problems in `blocking`, and add a high-priority owner request. Record the result as a `deploy_guard` check in the status file.
* Do not edit agent files here. A defect in an agent file is session 08's: record a `request` and stop with `status: "fail"`.
* Companion dashboard (B20, B21, D5): `dashboards/{{domain_name}}.lvdash.json` (session 08b) is deployed by the `resources.dashboards.{{domain_name}}` entry in `resources/dashboards.yml`. A bundle deploy always publishes it; there is no publish setting. In `dev` it is published with viewer credentials (`dashboard_data_access` `{mode: viewer, embed_credentials: false}`), owned by the deploying developer, with no grants beyond the deployer and `admins` unless `dashboard_permissions` is overridden. Do not edit the dashboard file here; a defect in it is session 08b's (record a `request`, `status: "fail"`). If the feature flag `features.companion_dashboard` is off, the dashboards map is empty and `dashboard_probe` is `skip`.

## Tasks
1. Render the agents with `python -m genie_ontology_modeled_knowledge_sdk.geniespace render <src> <dst> --params docs/registration/resolved_target.json --check` (resolved catalog and schema from session 06), and the dashboard with `gos-render-dashboards render dashboards --params ../docs/registration/resolved_target.json` from `ontology-genie-agents/` (writes `.rendered/{{domain_name}}.lvdash.json`). Check the overrides' `dashboard_data_access` with `setup_project.check_dashboard_data_access` (mode and `embed_credentials` must agree); a mismatch is `status: "blocked"` for the owner. From `ontology-genie-agents/`, run `bundle validate --strict --target {{bundle_target}}`, then `bundle plan --target {{bundle_target}} -o json` and `setup_project.deploy_guard` (Context; stop on any problem), then one `bundle deploy --target {{bundle_target}}` for agents and dashboard.
2. Read each deployed space id and the dashboard id from `bundle summary`.
3. For each agent, run `w.genie.start_conversation_and_wait(space_id, <first sample question>)`. Check that it returns a query attachment and that `get_message_attachment_query_result` is `SUCCEEDED`.
4. `dashboard_probe`: read the dashboard with `w.lakeview.get(dashboard_id)` and `w.lakeview.get_published(dashboard_id)` (published, `embed_credentials` as the target's `dashboard_data_access`), then run every dataset query of the rendered file (`dashboard.dataset_queries(d)`, parameter defaults bound) on the target warehouse with `w.statement_execution.execute_statement`. Pass when every statement is `SUCCEEDED`; record the relationships kept (`relationshipGraphs`) and the run-as identity (the deploying user, or `dashboard_run_as` when set).
5. Write `docs/deployment/deployment_results.md` with one row per agent: resource key, space id, deploy time, probe question, attachment type, query state, error; and one dashboard row: resource key, dashboard id, published (yes/no), data access, run-as, datasets executed / total, failed datasets with errors.
6. Routers (B32; only when sessions 08c or 20 wrote a `*_router_agent` entry): for each router, run `previews.preflight_subagents(w, router_id, {key: agent_id}, principals=[<person who attaches>], capabilities=<docs/previews/capabilities.json>)` with the ids from task 2 (cross-domain ids from `.rendered/cross_domain_agents.{{bundle_target}}.json`). Add a router section to `deployment_results.md` with each check's status and detail. A `disabled` or `unknown` check is an owner request, not a failure: sub-agents are attached by hand in the Genie UI after this session (B17 C21).

## Acceptance Criteria
- [ ] Every agent is deployed after this build run started, and its space id is recorded (also under `resolved_targets` in the status file).
- [ ] Every probe returned a `SUCCEEDED` query attachment. A text-only answer is a failure: record it for session 10.
- [ ] `dashboard_probe`: the dashboard is deployed (published) after this build run started, its id is recorded in `docs/deployment/` (also under `resolved_targets`), and every dataset query executes (`SUCCEEDED`).

## Owned Paths
- `docs/deployment/**`

## Dependencies
- Session 08: agent files and resource entries.
- Session 08b: the companion dashboard file.
