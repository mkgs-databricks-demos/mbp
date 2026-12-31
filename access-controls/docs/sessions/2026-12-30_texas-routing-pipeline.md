# 2026-12-30 - Texas routing SDP pipeline added to abac_policies_bundle

Matthew Giglia | Field Engineering

## Done
- Added a real Spark Declarative Pipelines pipeline for the Texas residency routing pattern (posture 3) to
  `examples/abac_policies_bundle`, matching the pipeline card in the Fine-Grained Access Control Best Practices artifact.
- Metadata-driven: `src/pipelines/texas_routing/config/routing.yml` drives Bronze sources, residency SCD2, routing targets,
  typed Silver columns and expectations.
- New job `texas_routing`: setup SQL (09) -> fictional sample data -> pipeline -> column tags (10) -> leak check (11).
- `run_sql.py` now substitutes `ingest_catalog`, `tx_catalog`, `nontx_catalog` (only when referenced) and collects SELECTs
  so `assert_true` checks fail the task.
- New variables `ingest_catalog`, `tx_catalog`, `nontx_catalog` (default `${var.catalog}`).
- Checked in the sandbox: every .py parses, every .yml loads, routing.yml substitution works, and the sticky-Texas +
  release rule returns the expected routing on the fictional members (M-1002 Texas without release, non-Texas with
  release; a self-approved release is ignored).

## Not done / next
- `databricks bundle validate / deploy / run texas_routing` from the web terminal (CLI unavailable in Genie sandbox).
- Verify the items under "Not yet validated" in the bundle README.
- Persona tests on the routed MVs with the composite policy applied.
- Separate-catalog run with `scripts/bind_texas_catalogs.sh`.
- Commit on `mg-access-controls` (still untracked; Git folder is on `mg-genie-ontology-build-2-plan`).
