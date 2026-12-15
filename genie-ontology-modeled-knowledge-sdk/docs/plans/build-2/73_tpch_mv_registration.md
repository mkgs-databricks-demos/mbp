# Session 73: TPC-H Metric View Registration with Relationships (dogfood B19, B23, B35, B37)

## Scope
Resolve the TPC-H preview modes, dry-run, deploy the TPC-H metric-views bundle and run `register_metric_views` (with the relationships task when `mv_relationships` is `apply`); always write the suggest outputs.

## Context
* Modes: `check_previews` (session 57) on this workspace plus the B17 go / no-go table; write the resolved modes to `examples/tpch/sdk_config.json` `features` (never `apply` where B17 said no-go or the probe fails).
* Metric views changed in session 66; relationship file from session 58; task from session 63.
* Run `deploy_guard` on `bundle plan` before deploy.

## Tasks
1. `check_previews`; write `examples/tpch/docs/previews/capabilities.json` (no ids) and the modes.
2. `gos-mv-dry-run` on the 7 views; all pass.
3. Deploy; run `register_metric_views` (`enable_mv_relationships` from the mode).
4. Write `examples/tpch/docs/previews/mv_relationships.md` and `relationships/rendered/*.sql`; update `examples/tpch/docs/registration/registration_results.md`.

## Acceptance Criteria
- [ ] Gate checks `registration_job` (SUCCESS run in this build run) and `relationships` (in `apply`: constraints in `INFORMATION_SCHEMA.TABLE_CONSTRAINTS` match the file; in `suggest`: the rendered SQL and preview file exist).

## Owned Paths / Assets
- `examples/tpch/sdk_config.json`, `examples/tpch/ontology-metric-views/**`, `examples/tpch/docs/registration/**`, `examples/tpch/docs/previews/**`, `tests/test_manifest.py`
- `bundle:examples/tpch/ontology-metric-views (target dev)`, `register_metric_views job of examples/tpch/ontology-metric-views (target dev)`

## Dependencies
- Sessions 56, 61, 63, 66, 71, 72.
