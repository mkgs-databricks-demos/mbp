# Session 08c: Sub-agent Router Curation

## Scope
When agent curation (session 08) split `bakehouse_retail_sales` into more than one Genie Agent, write one sub-agent router for the domain: `ontology-genie-agents/agents/bakehouse_retail_sales_router_agent.geniespace.json`, its `genie_spaces` entry and `docs/previews/subagents.md` (B32). This session writes files only; deployment is session 09. Sub-agents are attached by hand: no API, `serialized_space` field or bundle path attaches them yet (B17 C21).

## Context
* Skill: load `ontology-agent-curation` by its Unity Catalog id `<catalog>.<schema>.ontology_agent_curation` from `sdk_config.json` `skills` (B11: `readSkillFile("skills/<catalog>.<schema>.ontology_agent_curation/SKILL.md")`; setup's `check_prereqs` `skill_load` check proved that one id loads as the build identity), section 6. If the id is not in this session's skill list, read `skills/ontology-agent-curation/SKILL.md` in the SDK checkout, and say in the summary which source you used.
* SDK (`genie_ontology_modeled_knowledge_sdk.subagents`): `subagents_mode(cfg, capabilities)`, `plan_routers(cfg, plans, mv_details=..., page_terms=..., relationships=..., sensitive_values=...)`, `write_router_files(routers, agents_dir)`, `router_resource_entry(plan)`, `check_subagent_grants(genie_spaces, parent, subagents, variables)`, `write_subagents_preview(routers, info, project_dir)`.
* Inputs: `sdk_config.json` (`features.previews.subagents_mode`, `regulated_domain`), `docs/previews/capabilities.json` (probes), the agent plans from session 08 (`geniespace.plan_agents`), the metric view YAML (measures, synonyms), Pages terms when published, `ontology-metric-views/relationships/bakehouse_retail_sales.yml`.
* Skip this session (one-line note in the summary) when there is a single agent, `subagents_mode` resolves to `off`, or `regulated_domain` is `true` (forces `off`).
* `apply` drops to `suggest` with a warning and a normal-priority owner request.
* The router carries exactly one anchor metric view (the platform refuses an agent with no data sources, B17 C19). Routers only route (D13); subdomain agents keep their `related_agents` (D12).
* Guidance never holds data values or identifiers: pass known identifier values as `sensitive_values`.
* Committed files stay tokenized. No deploys, no Genie API writes.

## Tasks
1. Resolve the mode with `subagents_mode`; stop here when it is `off`.
2. `plan_routers` over the session 08 plans; `write_router_files` into `ontology-genie-agents/agents/`.
3. Add `router_resource_entry(plan)` to `ontology-genie-agents/resources/genie_agents.yml` (permissions `${var.agent_permissions}` like every agent) and run `check_subagent_grants`: 0 errors.
4. `write_subagents_preview`: router summary, guidance per subagent, manual attach checklist (CAN EDIT on the router, CAN VIEW on each subagent), owner request.
5. Record warnings (sensitive-data guard, cross-subagent relationships) and the owner request in the session summary.

## Acceptance Criteria
- [ ] One router per domain with more than one agent; none for a single agent, `off` or a regulated domain.
- [ ] `validate_space` returns no errors for the router file; it has exactly one data source.
- [ ] Router entry shaped like every other agent; `check_subagent_grants` returns no errors.
- [ ] `docs/previews/subagents.md` lists every subagent with its guidance, the attach checklist and the owner request.
- [ ] No PII or identifier values in guidance.

## Owned Paths
- `ontology-genie-agents/agents/*_router_agent.geniespace.json`
- `ontology-genie-agents/resources/genie_agents.yml` (router entries only)
- `docs/previews/subagents.md`

## Dependencies
- Session 08: agent plans and files. Session 01/02: preview probes (`docs/previews/capabilities.json`).
