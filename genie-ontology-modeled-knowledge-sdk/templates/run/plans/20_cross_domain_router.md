# Session 20: Cross-domain Router

## Scope
When `sdk_config.json` lists `cross_domain_agents`, write one project-level router, `ontology-genie-agents/agents/cross_domain_router_agent.geniespace.json`, over the domain-level agents of other projects (B32, D16), plus the per-target id file and the preview section. This session also renders and deploys the `ontology-genie-agents` bundle to `{{bundle_target}}` (`bundle.deploy`, wave 16) so the router exists after the domain agents (D16); only that bundle and target. Sub-agents are attached by hand (B17 C21).

## Context
* Skill: load `ontology-agent-curation` by its Unity Catalog id `<catalog>.<schema>.ontology_agent_curation` from `sdk_config.json` `skills` (B11: `readSkillFile("skills/<catalog>.<schema>.ontology_agent_curation/SKILL.md")`; setup's `check_prereqs` `skill_load` check proved that one id loads as the build identity), section 6. If the id is not in this session's skill list, read `skills/ontology-agent-curation/SKILL.md` in the SDK checkout, and say in the summary which source you used.
* Deploy guard (B7): before any `bundle deploy` of `ontology-genie-agents`, run `bundle plan --target {{bundle_target}} -o json` in that folder and pass the output to `genie_ontology_modeled_knowledge_sdk.setup_project.deploy_guard(plan, project_resources)` (`project_resources`: the bundle's own `resources.<type>.<key>` from `bundle validate --target {{bundle_target}} -o json`). A non-empty result means: do not deploy, stop with `status: "blocked"`, list the problems in `blocking`, add a high-priority owner request. Record a `deploy_guard` check in the status file. `bundle summary` in the other domains' bundles is read-only.
* SDK (`genie_ontology_modeled_knowledge_sdk.subagents`): `plan_cross_domain_router(cfg, anchor=..., chains=..., dashboard_agents=...)`, `resolve_cross_domain(cfg, target, summary_json, overrides=...)`, `write_cross_domain_ids(resolution, agents_bundle_dir)`, `write_router_files`, `router_resource_entry`, `write_subagents_preview(..., cross_domain=resolution)`.
* `cross_domain_agents` entries are logical references only (`domain`, `agents_bundle`, `agent_key`), never ids or titles.
* Ids per target (D16): run `databricks bundle summary -t <target> -o json` in each `agents_bundle` (read-only) and pass the outputs as `summary_json`; the `cross_domain_agent_ids` complex variable overrides. The result goes to the gitignored `ontology-genie-agents/.rendered/cross_domain_agents.<target>.json`. A domain not deployed in a target is skipped with a warning and an owner request, never a failure.
* Same-bundle routers use `${resources.genie_spaces.<key>.id}`; cross-domain ids come only from the resolved file.
* Limits (`check_router`): at most 50 subagents, at most 5 levels including this router (a domain router below counts its subdomain agents), no agent twice in a chain, no agent created from an AI/BI dashboard, same workspace only.
* Skip (one-line note) when `cross_domain_agents` is empty, `subagents_mode` is `off` or `regulated_domain` is `true`.
* The router needs one anchor metric view of this project (B17 C19). Cross-domain subagents need CAN VIEW for this router's principals in their own bundle: an owner request.

## Tasks
1. `plan_cross_domain_router` with an anchor metric view from this project; fix limit errors in `sdk_config.json` requests, not by hand.
2. For each target: `resolve_cross_domain` and `write_cross_domain_ids`.
3. `write_router_files`, add `router_resource_entry(plan)` to `resources/genie_agents.yml`.
4. `write_subagents_preview` with the resolution; record skipped domains and owner requests in the summary.

## Acceptance Criteria
- [ ] One cross-domain router file that passes `validate_space` with exactly one data source.
- [ ] `check_router` returns no errors; no ids or titles in committed files.
- [ ] `.rendered/cross_domain_agents.<target>.json` per target; missing domains listed as skipped with an owner request.
- [ ] `docs/previews/subagents.md` has the cross-domain section, attach checklist and grants request.

## Owned Paths
- `ontology-genie-agents/agents/cross_domain_router_agent.geniespace.json`
- `ontology-genie-agents/resources/genie_agents.yml` (cross-domain router entry only)
- `ontology-genie-agents/.rendered/cross_domain_agents.*.json`
- `docs/previews/subagents.md`

## Dependencies
- Session 08c: domain routers (when the other domains split). Session 09 of each listed domain: deployed agents.
