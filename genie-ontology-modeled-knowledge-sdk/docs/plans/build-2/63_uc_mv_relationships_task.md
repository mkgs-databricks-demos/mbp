# Session 63: UC Metric View Relationships Task (B23)

## Scope
The DAB 1 `register_relationships` task (`condition_task` on `enable_mv_relationships`) that runs `DROP CONSTRAINT IF EXISTS` then `ADD` after every registration, in the template and the TPC-H bundle; plan 06 always renders `relationships/rendered/*.sql` and `docs/previews/mv_relationships.md`. No deploy (session 73).

## Context
* [REQUESTS B23](REQUESTS.md#b23-uc-metric-view-relationships-beta); D3; SQL from `relationships.render_sql` (session 58) — do not edit `relationships.py`; record a request if it is missing something.
* `enable_mv_relationships` is a bundle variable, default `false`; the run kit sets it from the resolved `mv_relationships` mode (`apply` only).

## Tasks
1. New `notebooks/register_relationships.ipynb` in both bundles (reads the relationship file, renders, executes, verifies `INFORMATION_SCHEMA.TABLE_CONSTRAINTS`, exits with a JSON summary).
2. `register_metric_views.job.yml` in both bundles: the condition task and the relationships task after registration.
3. `templates/run/plans/06_metric_view_registration.md`: suggest vs apply outputs and the wave 3 `relationships` check text.
4. Tests: job YAML has the condition task and dependency; the notebook exits with `notebook.exit`.

## Acceptance Criteria
- [ ] `bundle validate --strict -t dev` passes for both bundles; `pytest` and `lint` pass.

## Owned Paths
- `templates/ontology-metric-views/resources/register_metric_views.job.yml`, `templates/ontology-metric-views/notebooks/register_relationships.ipynb`, `examples/tpch/ontology-metric-views/resources/register_metric_views.job.yml`, `examples/tpch/ontology-metric-views/notebooks/register_relationships.ipynb`, `templates/run/plans/06_metric_view_registration.md`, `tests/test_template_mv_bundle.py`

## Dependencies
- Sessions 55, 58.
