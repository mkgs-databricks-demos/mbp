# Session 58: Relationship Model from EDA (B19, B41 skill text)

## Scope
One relationship file per domain, `relationships/<domain>.yml`, validated and rendered by a new `relationships.py` into both idempotent UC SQL and the dashboard relationship model; EDA emits candidates and synthesis writes the file; the TPC-H relationship file.

## Context
* [REQUESTS B19](REQUESTS.md#b19-relationship-model-from-eda); D2 (one file per domain, cross-subdomain entries record source and target subdomain), D3 (both outputs from this file only).
* Rules from B19: names unique per schema; no measures, aggregates or windows in `on`; `on` at most 1,024 characters; `using` 1-20 columns; cardinality enum; query-time-join eligibility refused when the source has `one_to_many` YAML joins.
* B17 checks (session 48) on whether relationships survive `CREATE OR REPLACE VIEW` decide whether the SQL renders as drop-then-add after every registration (expected) — read the verdict.
* B41: `ontology-deep-eda` fills `## Values (from EDA)` for terms with `values_from_eda: true` (field added by session 53).
* Contracts: `load(path) -> RelationshipSet`, `validate(rs, metric_views) -> list[str]`, `render_sql(rs, catalog, schema) -> list[str]`, `render_dashboard_model(rs, datasets) -> dict` (used by sessions 62, 63, 68).

## Tasks
1. New `relationships.py` with the contracts above and a JSON-schema-like validator.
2. `skills/ontology-deep-eda/SKILL.md`: relationship candidates (keys proven unique by profiling) and the B41 values section.
3. `skills/ontology-mv-synthesis/SKILL.md`: single-grain rule, `rely` only for EDA-proven unique keys, writes `relationships/<domain>.yml`.
4. Plans `templates/run/plans/04_deep_eda.md` and `05_metric_view_synthesis.md`: the new outputs.
5. `examples/tpch/ontology-metric-views/relationships/tpch_supply_chain.yml` from the TPC-H profiles in `examples/tpch/docs/data_profiles/` (read-only) and the 7 metric views.
6. Tests with fixtures: each rule rejects a bad entry; render is idempotent and deterministic; TPC-H file validates.

## Acceptance Criteria
- [ ] B19 acceptance criteria; gate check `relationships_file` (TPC-H file validates against its metric views).
- [ ] `pytest` and `lint` pass.

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/relationships.py`, `skills/ontology-deep-eda/**`, `skills/ontology-mv-synthesis/**`, `templates/run/plans/04_deep_eda.md`, `templates/run/plans/05_metric_view_synthesis.md`, `tests/test_relationships.py`, `tests/fixtures/relationships/**`, `examples/tpch/ontology-metric-views/relationships/**`

## Dependencies
- Sessions 53 (`values_from_eda`), 55 (B17 verdicts).
