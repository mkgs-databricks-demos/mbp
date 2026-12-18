# Session 67 (wave 2-8): Genie Sub-agent Routers and the 50-Source Limit (B32)

Run 605072441871957, branch `mg-genie-ontology-build-2-plan`, mode edit, mocked tests only. Status: **blocked** (one gate test outside owned paths, see Problems).

## Changes

* `geniespace.py`: `MAX_DATA_SOURCES = 50` (was 30), the only numeric literal for the agent data-source limit (current Genie Agent docs, B17 C18). New `ROUTER_AGENT_SUFFIX`, `router_agent_name(domain)`, `build_router_space(...)` (one anchor metric view: the API refuses zero data sources, C19). Docstrings and the `validate_space` message use the constant.
* `config.py`: `AGENT_DATA_SOURCE_LIMIT = MAX_DATA_SOURCES` (imported, no literal); docstrings updated.
* `subagents.py` (new): mode resolution (`regulated_domain` forces `off`; `apply` drops to `suggest` with warning + owner request while `ATTACH_PATH_VERIFIED` is False, C21), `plan_routers` (one `<domain>_router_agent` per domain with more than one agent), guidance per subagent (ask about / don't ask about / prefer for), sensitive-data guard, `check_router` (50 subagents, 5 levels incl. parent, no repeats, no dashboard-created agents), cross-domain router + D16 `resolve_cross_domain` (missing domain skipped with warning + owner request) and `.rendered/cross_domain_agents.<target>.json`, `router_resource_entry`, `check_subagent_grants` (CAN VIEW on each subagent), router files and `docs/previews/subagents.md` (attach checklist, owner request, C22 redeploy note).
* `previews.py`: `preflight_subagents(ws, parent_id, subagent_ids, principals=, capabilities=)` - CAN EDIT on router, CAN VIEW on each subagent via `ws.permissions.get("genie", id)`; never raises. Existing `subagents_mode` probe unchanged.
* `templates/ontology-genie-agents/resources/genie_agents.yml`: comment block with the router entry shape and the grants rule; `genie_spaces: {}` kept. No router file in `agents/` (generated per project).
* `skills/ontology-agent-curation/SKILL.md`: limit read from `geniespace.MAX_DATA_SOURCES`, new section 6 (routers), checklist item.
* New plans `templates/run/plans/08c_router_curation.md`, `templates/run/plans/20_cross_domain_router.md`.
* `docs/customer-path/sdk_config.example.json`: `max_metric_views_per_agent` 30 -> 50.
* Tests: `test_geniespace.py` (49/50/51/120, split, validation, router space), `test_config.py` (limit 50), new `test_subagents.py` (20 tests), `test_previews.py` (2 preflight tests).

## Checks

| Check | Result |
| --- | --- |
| pytest (full tree copy in /tmp) | 1 failed, 894 passed, 5 skipped. Only failure: `tests/test_run_kit.py::test_every_plan_is_referenced` (new plans 08c/20 not yet in `templates/run/waves.json`) |
| ruff check, ruff format --check, mypy src | pass |
| router_plan (`tests/test_subagents.py`) | pass (20/20): 49/50/51/120, regulated off, D16 skip with warning |
| one numeric literal | pass: only `geniespace.py:96 MAX_DATA_SOURCES = 50`; `config.py` aliases it. `DEFAULT_MAX_PER_AGENT` / `DEFAULT_MAX_METRIC_VIEWS_PER_AGENT` = 50 are pre-existing user-default settings, not the limit; `MAX_SUBAGENTS_PER_PARENT = 50` is a separate platform limit |
| bundle validate --strict, templates/ontology-genie-agents (dev) | fail: warning `sync.exclude **/*.lvdash.json` in `databricks.yml` (session 68's file); non-strict validate passes, `genie_agents.yml` parses |
| bundle validate --strict, examples/tpch/ontology-genie-agents (dev) | fail: `.rendered/tpch_supply_chain.lvdash.json` missing for `resources/dashboards.yml` (session 68) |

## Problems and decisions

* The plan requires new run-kit plans 08c and 20, but `tests/test_run_kit.py::test_every_plan_is_referenced` requires every plan file to be referenced from `templates/run/waves.json`, owned by session 71 (wave 2-11). Kept the plans (deliverable) and did not skip the test; request to 71/owner.
* Router has one anchor metric view (C19) with "Routing context only" description.
* `apply` stays `suggest` until an attach API is verified (C21); redeploy may drop attached subagents (C22) - in preview and skill.
* Router files are not added to template `agents/` (template tests require placeholder-only); curation writes them per project.

## Requests

* 71 (high): add sessions 08c (`plans/08c_router_curation.md`, after 08) and 20 (`plans/20_cross_domain_router.md`, after 08c, before 09) to `templates/run/waves.json`, with a `router_plan` check where useful; `tests/test_run_kit.py` then passes.
* 68 (normal): strict validate warnings in `templates/ontology-genie-agents/databricks.yml` (`**/*.lvdash.json` exclude with no files) and missing `.rendered/tpch_supply_chain.lvdash.json` in examples/tpch.
* owner (normal): `cross_domain_agent_ids` complex variable in the agents `databricks.yml`; `setup_project.py` / `docs/usage.md` calling `previews.preflight_subagents` and documenting routers; `templates/ontology-genie-agents/README.md` router note.

## Files modified

src/genie_ontology_modeled_knowledge_sdk/{geniespace,config,subagents,previews}.py; tests/test_{geniespace,config,subagents,previews}.py; templates/ontology-genie-agents/resources/genie_agents.yml; skills/ontology-agent-curation/SKILL.md; templates/run/plans/08c_router_curation.md; templates/run/plans/20_cross_domain_router.md; docs/customer-path/sdk_config.example.json.
