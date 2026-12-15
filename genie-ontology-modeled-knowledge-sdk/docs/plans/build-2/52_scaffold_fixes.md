# Session 52: Scaffold: Valid Agents Bundle, Merge on force, SDK Version (B34, B40, B14)

## Scope
A fresh scaffold's agents bundle validates before curation and has no placeholder agent; a forced re-scaffold keeps `sdk_config.json` keys the inputs do not carry; scaffold writes the SDK version into the project's `sdk_config.json`.

## Context
* [REQUESTS B34](REQUESTS.md#b34-a-fresh-scaffold-validates-before-curation), [B40](REQUESTS.md#b40-scaffold-and-pages-gaps-from-a-consumer-project-build) item 1, [B14](REQUESTS.md#b14-skills-and-templates-carry-a-published-version) (scaffold part).
* `examples/tpch/` no longer tracks `ontology_agent.geniespace.json` (checked 2026-12-15); the template still has `templates/ontology-genie-agents/agents/ontology_agent.geniespace.json`. Sessions cannot delete files: stop copying it and empty the resource map; record the template file deletion as an owner step in your summary.
* `sdk_config.schema.json` has `additionalProperties: false` and is owned by session 57 (wave 2-5), which adds the `sdk_version` key and writes it from scaffold. Here, record the version only where no schema change is needed.

## Tasks
1. `templates/ontology-genie-agents/resources/genie_agents.yml`: an empty `genie_spaces` map (or a comment-only file the CLI accepts; verify with `bundle validate --strict`); scaffold never copies `agents/ontology_agent.geniespace.json`.
2. `scaffold_project(..., force=True)`: merge into an existing `sdk_config.json` (given inputs win, other keys kept); `ScaffoldReport.kept_keys`.
3. B14: record the SDK `__version__` in `ScaffoldReport.sdk_version` and in the scaffolded `PROJECT_MEMORY.md` "SDK" section (session 57 adds the `sdk_config.json` key).
4. Tests: `tests/test_scaffold.py` (merge on force keeps `pages_domain_id`, `skills` and an extra key; no placeholder copied), `tests/test_template_agent_bundle.py` (fresh bundle validates with real dev overrides fixture).

## Acceptance Criteria
- [ ] `bundle validate --strict -t dev` on a freshly scaffolded agents bundle in `/tmp` passes (gate check `fresh_scaffold_validates`).
- [ ] Merge-on-force and no-placeholder tests pass.

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/scaffold.py`, `templates/ontology-genie-agents/**`, `tests/test_scaffold.py`, `tests/test_template_agent_bundle.py`

## Dependencies
- Session 46 (lint).
