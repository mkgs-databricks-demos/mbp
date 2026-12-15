# Session 66: Report-Driven Dimension Coverage and Measure Naming (B37, B41 skill text)

## Scope
Synthesis checks dimension coverage against the report and question themes, names the basis of ambiguous measures, labels quarter and month dimensions; `mv_yaml` warns on an unlabeled quarter dimension; tuning triages report-simulation failures MV-first; apply to the TPC-H metric view YAML (registered in session 73).

## Context
* [REQUESTS B37](REQUESTS.md#b37-report-driven-dimension-coverage-and-measure-naming); build-1 report simulation scored 83.75% (`examples/tpch/docs/evaluation/report_simulation_results.md`, read-only).
* B41: `ontology-domain-research` sets `values_from_eda: true` when it defers coded values to EDA.
* Persona slice list comes from `ontology-domain-research` (`02_kpi_definitions`, persona questions).

## Tasks
1. `skills/ontology-mv-synthesis/SKILL.md` and `references/yaml-patterns.md`: coverage check (time grain, geography, party dimensions, or a recorded reason); basis-named measures (`Return Rate (Quantity)`); `yyyy-Qn` / `yyyy-MM` labels.
2. `skills/ontology-domain-research/SKILL.md`: persona slice list; `values_from_eda`.
3. `skills/ontology-tuning/SKILL.md`: report-simulation triage, MV fixes first.
4. `mv_yaml.py`: warning `MV0xx` for a date-truncated quarter without a label; tests.
5. Plans 05 and 13 text.
6. TPC-H metric view YAML: add the missing labels and basis names the coverage check reports (validate with `mv_yaml validate`; do not register).

## Acceptance Criteria
- [ ] `mv_yaml validate examples/tpch/ontology-metric-views/metric_views` exits 0 with no unlabeled-quarter warning.
- [ ] `pytest` and `lint` pass.

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/mv_yaml.py`, `skills/ontology-mv-synthesis/**`, `skills/ontology-domain-research/**`, `skills/ontology-tuning/**`, `templates/run/plans/05_metric_view_synthesis.md`, `templates/run/plans/13_report_simulation.md`, `tests/test_mv_yaml.py`, `tests/test_manifest.py`, `tests/fixtures/metric_views/**`, `examples/tpch/ontology-metric-views/metric_views/**`

## Dependencies
- Sessions 59, 61.
