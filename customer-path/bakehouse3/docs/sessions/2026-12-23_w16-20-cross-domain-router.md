# Wave 16 / Session 20: Cross-domain Router (run 780404945425020)

Skip note: not triggered because `sdk_config.json` has no `cross_domain_agents` (empty), so no cross-domain router was planned, written or deployed.

## Context checked
* Branch: Git folder `/Workspace/Users/matthew.giglia@databricks.com/mbp-bakehouse3` is on `genie-build-bakehouse3` (read-only check).
* `sdk_config.json`: `cross_domain_agents` absent, `regulated_domain` absent (false), `features.previews.subagents_mode` = `suggest`. Plan 20 and the manifest scope say to skip with a one-line note when `cross_domain_agents` is empty.
* Plan file read: `docs/plans/plans/20_cross_domain_router.md`. The `ontology-agent-curation` skill was not loaded, because the skip condition comes before any section 6 work.

## Changes
* No project files changed. No router file, no `.rendered/cross_domain_agents.*.json`, no `genie_agents.yml` entry, no `docs/previews/subagents.md` cross-domain section.
* No bundle plan, deploy guard run or deploy. The owner's `bundle.deploy` approvals for build_root (dev) and ontology-genie-agents (dev) were not used.

## Checks
* router_plan: pass (not triggered: cross_domain_agents is empty in sdk_config.json)
* subagent_grants: pass (not triggered: no router)
* deploy_guard: pass (not triggered: no deploy)

## Requests
* None. To enable a cross-domain router later, the owner adds `cross_domain_agents` entries (logical references: `domain`, `agents_bundle`, `agent_key`) to `sdk_config.json` and re-runs this session.
