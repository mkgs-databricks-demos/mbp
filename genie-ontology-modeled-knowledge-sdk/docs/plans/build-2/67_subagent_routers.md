# Session 67: Genie Sub-agent Routers and the 50-Source Limit (B32)

## Scope
`MAX_DATA_SOURCES` from the B17 verdict, `subagents.py` router plans with nesting and count checks, per-domain `<domain>_router_agent` files, cross-domain refs per D16, router grants, the curation skill and router plans. Mocked tests only; no deploy.

## Context
* [REQUESTS B32](REQUESTS.md#b32-genie-sub-agent-routers-and-the-50-source-agent-limit) (read the full numbered change list), D11-D16; design `docs/design/L200-M-genie-subagent-router.md`.
* D14: one constant `geniespace.MAX_DATA_SOURCES` (50, or 30 if B17 said so); `config.AGENT_DATA_SOURCE_LIMIT` follows it; default `max_metric_views_per_agent` stays 50.
* D16: `cross_domain_agents` entries are logical refs; per-domain routers use `${resources.genie_spaces.<key>.id}`; cross-domain ids resolve per target via `bundle summary -t <target>` into gitignored `.rendered/cross_domain_agents.<target>.json`; complex var `cross_domain_agent_ids` override; a missing domain is skipped with a warning and an owner request.
* `regulated_domain: true` forces `subagents_mode: off`. If B17 found no programmatic attach path, `apply` writes the router file and an owner request with the UI steps.
* Routing benchmark category is session 70's.

## Tasks
1. `geniespace.py`: `MAX_DATA_SOURCES`, `validate_space` 1-N, router file render; `config.py` follows.
2. New `subagents.py`: `plan_routers(cfg, agents) -> list[RouterPlan]`, `resolve_cross_domain(cfg, target, summary_json)`, nesting and count checks.
3. `previews.py`: subagents preflight.
4. Templates: router entry in `resources/genie_agents.yml`, `agents/<domain>_router_agent.geniespace.json` pattern; `CAN VIEW` grants on subagents via `agent_permissions`.
5. `skills/ontology-agent-curation/SKILL.md`; plans `08c_router_curation.md`, `20_cross_domain_router.md`.
6. `docs/customer-path/sdk_config.example.json`: 50.
7. Tests: 49, 50, 51, 120 metric views; regulated domain; D16 resolution with a missing domain.

## Acceptance Criteria
- [ ] B32 acceptance criteria that do not need a live deploy pass as mocked tests (gate check `router_plan`).
- [ ] Grep finds one numeric literal for the limit in `src/`.

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/geniespace.py`, `src/genie_ontology_modeled_knowledge_sdk/config.py`, `src/genie_ontology_modeled_knowledge_sdk/subagents.py`, `src/genie_ontology_modeled_knowledge_sdk/previews.py`, `skills/ontology-agent-curation/**`, `templates/ontology-genie-agents/agents/**`, `templates/ontology-genie-agents/resources/genie_agents.yml`, `templates/run/plans/08c_router_curation.md`, `templates/run/plans/20_cross_domain_router.md`, `docs/customer-path/sdk_config.example.json`, `tests/test_geniespace.py`, `tests/test_config.py`, `tests/test_subagents.py`, `tests/test_previews.py`

## Dependencies
- Sessions 55, 57, 63 (D13: relationships first), 65 (previews.py).
