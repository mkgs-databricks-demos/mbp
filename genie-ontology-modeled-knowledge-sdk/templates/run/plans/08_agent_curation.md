# Session 08: Genie Agent Curation

## Scope
Organize the registered `{{domain_name}}` metric views into Genie Agents. Use one agent unless the views exceed `max_metric_views_per_agent`; otherwise split by subdomain. Write tokenized `.geniespace.json` files, one `genie_spaces` resource entry per agent, and `docs/domain_manifest.yml`. This session writes files only; deployment is session 09.

## Context
* Skill: load `ontology-agent-curation` by its Unity Catalog id `<catalog>.<schema>.ontology_agent_curation` from `sdk_config.json` `skills` (B11: `readSkillFile("skills/<catalog>.<schema>.ontology_agent_curation/SKILL.md")`; setup's `check_prereqs` `skill_load` check proved that one id loads as the build identity), and follow its MV-first, minimal-instruction rules. If the id is not in this session's skill list, read `skills/ontology-agent-curation/SKILL.md` in the SDK checkout, and say in the summary which source you used.
* SDK functions (`genie_ontology_modeled_knowledge_sdk.geniespace`): `plan_agents(mvs, max_per_agent=50)`, `build_space(plan, ...)`, `validate_space(doc)`, `write_domain_manifest(plans, path)`, and the render CLI `python -m genie_ontology_modeled_knowledge_sdk.geniespace render <src> <dst> --params <json>`.
* Inputs: `ontology-metric-views/metric_views/manifest.json`, `docs/registration/registration_results.md` (curate registered views only), `docs/research/**`, `docs/context/**`, `docs/data_profiles/data_model_summary.md`, and the `ontology-genie-agents/README.md` resource pattern.
* Committed agent files stay tokenized (`${target_catalog}.${target_schema}.<view>`). Never write a resolved catalog, schema or warehouse id.
* No deploys, and no Genie API writes.
* Query-time joins (B24, `features.previews.query_time_joins`): `benchmark.query_time_join_examples(relationships.load(...), relationships.load_metric_views(...))` turns the metric view relationships into example SQL for cross-view questions. Query-time joins are Beta (DBR 19+) and need `MEASURE()`; a relationship touching a metric view with a `one_to_many` join never gets an example.

## Tasks
1. Build the metric view list from the manifest, keeping only registered views, and call `plan_agents`.
2. For each plan, run `build_space` and write `ontology-genie-agents/agents/<agent>.geniespace.json`. Each file must pass `validate_space`.
3. Add one `genie_spaces` resource entry per agent in `ontology-genie-agents/resources/genie_agents.yml` (`resources/dashboards.yml` is session 08b's), following the template's existing entry. Remove the template placeholder agent once real agents replace it.
4. Run `write_domain_manifest(plans, 'docs/domain_manifest.yml')`.
4b. Always run `benchmark.write_query_time_joins_md('.', examples, '{{domain_name}}')` (writes `docs/previews/query_time_joins.md`, also when it lists nothing). Only when `query_time_joins` is `apply`, pass `benchmark.to_space_example_sqls(examples, mvs)` into `build_space(example_sqls=...)` for the agent holding both views.
5. From `ontology-genie-agents/`, run the README's render step (if any), then `bundle validate --strict --target {{bundle_target}}`. Validate only; do not deploy.

## Acceptance Criteria
- [ ] Every agent file passes `validate_space` and references at most `max_metric_views_per_agent` registered views.
- [ ] Agent files contain no literal catalog, schema or warehouse id.
- [ ] `bundle validate --strict` passes for the agents bundle.
- [ ] `docs/domain_manifest.yml` exists.
- [ ] `docs/previews/query_time_joins.md` exists; in `apply` mode its examples are in the agent file and none reads a `one_to_many` metric view.

## Owned Paths
- `ontology-genie-agents/agents/**`
- `ontology-genie-agents/resources/genie_agents.yml`
- `docs/domain_manifest.yml`
- `docs/previews/query_time_joins.md`

## Dependencies
- Session 05: `manifest.json`. Session 06: registration results.
