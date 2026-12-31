# Session 62: Companion AI/BI Dashboard Generation (B20)

## Scope
`dashboard.py` builds exactly one `.lvdash.json` per domain over the SDK metric views, with a validator and a console script; new `ontology-dashboard` skill and plan `08b_dashboard_curation.md`; the TPC-H dashboard file. No deploy (session 68 wires it, session 74 deploys).

## Context
* [REQUESTS B20](REQUESTS.md#b20-companion-aibi-dashboard-generation); D2 (one per domain), D5 (no publish, data access or run-as in the file), D6 (no companion Genie config), D7 (local metric views only in `apply_extend`), D9 (seed layout hints from `docs/context/bi_import/seed.yml`, datasets always regenerated).
* Rules: SQL datasets over SDK metric views only; every measure in `MEASURE()`; dashboard parameters bound to metric view parameters; tokens instead of literal catalogs (rule MV004 reused); relationships via `relationships.render_dashboard_model` (session 58).
* B17 verdict for `dataset_catalog` / `dataset_schema` decides token style.

## Tasks
1. New `dashboard.py`: `build_dashboard(manifest, relationships, seed=None) -> dict`, `validate_dashboard(d) -> list[str]`, `write(...)`; console script `gos-render-dashboards` in `pyproject.toml`.
2. New `skills/ontology-dashboard/SKILL.md` and its `ci/skills.yaml` entry; `tests/test_skills.py` expects seven skills.
3. `templates/ontology-genie-agents/dashboards/` (README placeholder); `templates/run/plans/08b_dashboard_curation.md`.
4. Generate `examples/tpch/ontology-genie-agents/dashboards/tpch_supply_chain.lvdash.json`; every dataset `EXPLAIN`s on the warehouse (read-only).
5. Tests: validator rejects a non-`MEASURE()` measure and a literal catalog; fixture round-trip.

## Acceptance Criteria
- [ ] Gate check `dashboard_file`: the TPC-H file passes `validate_dashboard` and every dataset query `EXPLAIN`s.
- [ ] `pytest` and `lint` pass.

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/dashboard.py`, `pyproject.toml`, `skills/ontology-dashboard/**`, `ci/skills.yaml`, `templates/ontology-genie-agents/dashboards/**`, `templates/run/plans/08b_dashboard_curation.md`, `tests/test_dashboard.py`, `tests/fixtures/dashboard/**`, `tests/test_skills.py`, `examples/tpch/ontology-genie-agents/dashboards/**`

## Dependencies
- Sessions 58 (relationships), 60 (seed), 61 (dry run).
