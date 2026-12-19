# 2026-12-19 w5-09 Genie Agent Deployment & Probe (bakehouse_retail_sales) - BLOCKED

Session 09, wave 5, mode edit (allow_execute, allow_deploy), run 872999132933741 (job 666197277893038, task `w5_session`), continuation 0. Owner authorizations: `bundle.deploy` on `ontology-genie-agents` (dev). Not used: no deploy ran.

## Skill source

The UC skill id `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` returned "skill file not found". I followed `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md` instead (same as sessions 08 and 08c).

## Branch

I checked the Git folder `mbp-bakehouse2` read-only through the Repos API. It is on `genie-build-bakehouse2` at `49a048f`, the same as `wave_5_sync.json`.

## Problem

Plan 09 and the wave 5 gate need the agent and the companion dashboard deployed together in one `bundle deploy` (B21). The `dashboard_probe` check then needs the published dashboard id. The bundle cannot do that yet:

* `docs/previews/capabilities.json` has `companion_dashboard.enabled: true`. Session 08b wrote `ontology-genie-agents/dashboards/bakehouse_retail_sales.lvdash.json`, so the dashboard is in scope. `dashboard_probe` cannot be skipped.
* `ontology-genie-agents/resources/dashboards.yml` still has `resources: dashboards: {}`. Nobody wrote the `bakehouse_retail_sales` entry from `dashboard.bundle_resource("bakehouse_retail_sales")`. `bundle validate --strict --target dev -o json` confirms that `resources.dashboards` is `{}` and only `genie_spaces.bakehouse_retail_sales_agent` is defined.
* `ontology-genie-agents/databricks.yml` has no `sync: exclude: ["**/*.lvdash.json"]`, and resolved `sync.paths` is `["."]`. The README says this exclude must be added once the first dashboard file exists. Without it, a deploy would sync the `.lvdash.json` as a second dashboard object in the bundle files folder.

## Root cause

The hand-off between wave 4 sessions has a gap. Session 08b owns `ontology-genie-agents/dashboards/**` and wrote only the dashboard file (its plan does not mention the resource entry). Session 08 owns `ontology-genie-agents/resources/**` and added only the `genie_spaces` entry. No session owns `databricks.yml`. The wave 4 gate did not check for a `dashboards` resource entry, so it passed.

## Decision

I did not deploy. Deploying now would publish the agent without the dashboard and could create a stray dashboard object from the synced file. The gate still could not pass, because it needs both in the same deploy. Neither file is in this session's `owned_paths` (`docs/deployment/**`), so I did not edit them (guardrail 7). Status: `blocked` until session 08 (or the owner) adds the dashboard entry and the owner adds the sync exclude. Then re-run session 09.

Because nothing will be deployed, I skipped the render step (`.rendered/`), `check_dashboard_data_access`, `bundle plan` + `deploy_guard`, the agent probe and the dashboard probe. `docs/deployment/deployment_results.md` was not written.

## Checks

| Check | Result |
|---|---|
| branch check (`genie-build-bakehouse2`) | pass |
| bundle validate --strict --target dev (ontology-genie-agents) | pass, but `resources.dashboards` is `{}` (the defect above) |
| deploy_guard | skipped: no deploy |
| agent_probe | skipped: not deployed |
| dashboard_probe | fail: the bundle has no dashboard resource, so there is nothing to deploy or probe |
| subagent_grants | skip: no router (session 08c: subagents_mode off, 1 agent) |

## Requests

* To session 08 (owner of `ontology-genie-agents/resources/**`), high: add `resources.dashboards.bakehouse_retail_sales` to `resources/dashboards.yml` in the documented shape: `display_name`, `file_path: ../.rendered/bakehouse_retail_sales.lvdash.json`, `warehouse_id: ${var.warehouse_id}`, `dataset_catalog: ${var.catalog}`, `dataset_schema: ${var.schema}`, `embed_credentials: ${var.dashboard_data_access.embed_credentials}`, `permissions: ${var.dashboard_permissions}`. Plan 08 (or 08b with `resources/dashboards.yml` added to its `owned_paths`) needs a task for this.
* To owner, high: add `sync: exclude: ["**/*.lvdash.json"]` to `ontology-genie-agents/databricks.yml` (no session owns it).
* To owner, normal: add a wave 4 gate check that `resources.dashboards` has the domain entry when the companion dashboard is enabled.
* To owner, normal: the UC skill `genie_build_session_runner` still does not load by its UC id for the build identity.

## Files modified

None, apart from this summary and `.build-status/872999132933741/09.json`.
