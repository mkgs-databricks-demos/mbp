# Session 70: Query-time Joins, KPI Agreement and Routing Benchmarks (B24, B28, B32)

## Scope
A cross-metric-view benchmark category scored separately and `docs/previews/query_time_joins.md` (B24); the `kpi_agreement` check that compares each KPI tile's dataset query with the SDK agent's answer (B28); the routing benchmark category for routers (B32). Mocked tests only.

## Context
* [REQUESTS B24](REQUESTS.md#b24-query-time-joins-beta), [B28](REQUESTS.md#b28-dashboard-and-genie-agreement), [B32](REQUESTS.md#b32-genie-sub-agent-routers-and-the-50-source-agent-limit) (routing benchmarks, L200-M wave 8).
* B28 uses the SDK's own agent, never the dashboard's auto-created Genie (D6); against the dev dashboard (D5: published with viewer credentials); `dash_` measures link to `local_mv_backlog.md` rows. Read dashboards with `dashboard.py` functions; do not edit `dashboard.py`.

## Tasks
1. `benchmark.py`: `cross_view` category scored separately; `kpi_agreement(dashboard, agent, ws) -> list[Mismatch]`; `routing` category (expected sub-agent per question).
2. Skills `ontology-agent-curation` (query-time-join example SQL in `apply`) and `ontology-tuning` (agreement mismatches are tuning inputs).
3. Plans 08, 10, 13 text.
4. Tests with fixtures.

## Acceptance Criteria
- [ ] B24, B28 and routing acceptance criteria as mocked tests; `pytest` and `lint` pass.

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/benchmark.py`, `skills/ontology-tuning/**`, `skills/ontology-agent-curation/**`, `templates/run/plans/08_agent_curation.md`, `templates/run/plans/10_benchmark_authoring.md`, `templates/run/plans/13_report_simulation.md`, `tests/test_benchmark.py`, `tests/fixtures/benchmark/**`

## Dependencies
- Sessions 62, 67, 68, 69.
