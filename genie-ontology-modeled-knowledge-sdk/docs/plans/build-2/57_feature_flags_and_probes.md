# Session 57: Feature Flags, Preview Probes and Build-2 Config Keys (B18)

## Scope
The `features` block and every build-2 top-level config key in the schema and `config.py`; `previews.py` with `check_previews(ws, cfg)`; mode resolution per D4 and D7; guided notebook `enable_previews` widget and per-feature overrides. Mocked tests only.

## Context
* [REQUESTS B18](REQUESTS.md#b18-feature-flags-and-preview-detection) and its [features block](REQUESTS.md#features-block-in-sdk_configjson); D4 (default `suggest`, failed probe on `apply` drops to `suggest` with a warning and an owner request, never a failure), D7 (`local_mv_mode` default `suggest`, `off` when `regulated_domain: true` unless set).
* B17 go / no-go table and API error shapes: `docs/research/platform-pattern-checks.md` (sessions 48, 55). Probe semantics (feature-disabled vs not-found) come from there; where a check was "not checked", the probe returns `unknown` and the mode stays `suggest`.
* Confirmed key names (owner 2026-12-15): top-level `regulated_domain` (bool), `bi_import_dirs` (array), `cross_domain_agents` (array of logical refs per D16: `domain`, `agents_bundle`, `agent_key`; never ids or titles), `features.previews.subagents_mode`. Also add `sdk_version` (request from session 52) and write it from `scaffold_project` only through `config.py` helpers (do not edit `scaffold.py`; record a request if a call site is needed).
* Probe objects use the B35 scratch naming (`scratch_<project>_*`) and sweep.

## Tasks
1. `sdk_config.schema.json` + `config.py`: `features` (`default_mode`, per-feature modes incl. `subagents_mode`, `local_mv_mode`, `pages_publish`), `regulated_domain`, `bi_import_dirs`, `cross_domain_agents`, `sdk_version`; `resolve_modes(cfg, capabilities) -> dict`.
2. New `previews.py`: `check_previews(ws, cfg) -> dict` with one probe per feature; writes `docs/previews/capabilities.json` and the inputs-report section.
3. `setup_project.check_prereqs` calls `check_previews`; a failed probe is a warning, never `action`.
4. Guided notebook: `enable_previews` widget plus per-feature overrides, written into `sdk_config.json`.
5. Tests: schema round-trip with every new key; mode resolution table (default, override, failed `apply`, regulated domain); `check_previews` with a fake client for enabled, disabled and unknown.

## Acceptance Criteria
- [ ] B18 acceptance criteria pass as mocked tests; `pytest` and `lint` pass.
- [ ] An existing build-1 `sdk_config.json` (TPC-H) still validates unchanged.

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/config.py`, `src/genie_ontology_modeled_knowledge_sdk/schemas/**`, `src/genie_ontology_modeled_knowledge_sdk/previews.py`, `src/genie_ontology_modeled_knowledge_sdk/setup_project.py`, `notebooks/init_ontology_project.ipynb`, `tests/test_config.py`, `tests/test_previews.py`, `tests/test_setup_project.py`

## Dependencies
- Sessions 51 (setup_project), 52 (scaffold version request), 55 (go / no-go table).
