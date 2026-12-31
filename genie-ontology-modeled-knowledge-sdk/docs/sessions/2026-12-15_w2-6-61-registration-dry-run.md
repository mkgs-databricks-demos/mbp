# Session 61 (wave 2-6): Registration Dry Run in a Scratch Schema, Seed Review Rules (B35, B31)

Build run `605072441871957`, branch `mg-genie-ontology-build-2-plan` (checked read-only; `bundle summary` reports `actual_branch` = branch), mode `edit` (allow_execute). Plan: [build-2/61](../plans/build-2/61_registration_dry_run.md). Status: pass.

## Problem

Static checks and `EXPLAIN` do not catch metric view errors that only registration reports (B35, build-1 obs 16). Build-1 left `scratch_*` views in the SDK schema. The synthesis stage had no rules for the B31 BI import seed.

## Changes

1. **New `src/genie_ontology_modeled_knowledge_sdk/dry_run.py`**: `dry_run(metric_view_dir, catalog, schema, project, ws, *, params, warehouse_id, run_sql, keep_materialization=False, query=True, sweep_older_than=1 day) -> list[Result]`, `sweep(catalog, schema, project, ws, *, older_than=1 day, now) -> list[str]`, `scratch_name`, `strip_materialization`, `statement_runner` (polls `PENDING`/`RUNNING`, cancels on timeout), `render_report` / `write_report`, CLI `run` / `sweep`. For each view it registers `scratch_<project>_<view>_<hash6>`, runs `SELECT` on the first dimension plus any window order dimensions and every `MEASURE()` with `LIMIT 1`, and drops the view in `finally` (also after a create or query error). It then sweeps `scratch_<project>_*` views older than a day. Catalog and schema must match `[A-Za-z0-9_]+` (injection guard), and error text has them redacted.
2. **`pyproject.toml`**: console script `gos-mv-dry-run`.
3. **`skills/ontology-mv-synthesis/SKILL.md`**: new section 5c (BI seed review: SDK rules for every candidate, accept / modify / reject in `docs/context/bi_import/seed_review.md`, relationships only through `relationships.merge_candidates`, never register seed views as-is). Section 6 is rewritten as a required registration dry run before hand-over, gated on an `sql.ddl` authorization for `scratch_<project>_*`. Old text that said "never DROP, cleanup is an owner step" is replaced. The unattended-rule and checklist items are updated.
4. **`templates/run/plans/05_metric_view_synthesis.md`**: tasks 6 (seed review) and 7 (dry run, report `docs/registration/dry_run.md`), two acceptance items, owned paths `docs/context/bi_import/seed_review.md` and `docs/registration/dry_run.md`.
5. **`tests/test_dry_run.py`** (fake statement client): name shape and hash, create/drop pairs, query shape, materialization stripped or kept, drop after create and query errors, failure forced midway leaves no live view, render errors, drop failure recorded, sweep by age and prefix, sweep after the run, identifier guard, no schema names in the report, runner polling and failure, CLI.
6. **`examples/tpch/docs/registration/dry_run.md`**: TPC-H report (no schema names).

## Decision: materialization stripped by default

A manual probe (`scratch_tpch_test_orders_manual`, orders view with its materialization block) registered, queried and dropped fine. However, `DROP VIEW` left behind the materialization pipeline objects: a `MATERIALIZED_VIEW`, a `__materialization_mat_*` table and an `event_log_*` table, still there 65 s after the drop. The dry run therefore removes the top-level `materialization:` block by default (MV007 still checks it statically). `keep_materialization=True` / `--keep-materialization` registers it where the caller can clean up. Caveat: materialization-only registration errors (for example an undefined materialization dimension) are not caught by the default dry run.

## Assets

* TPC-H dry run on the SDK schema (from `bundle summary -t dev`): 7 of 7 pass, all 7 scratch views dropped. Afterwards `information_schema.tables` had no `scratch_tpch_*` view, and no new non-scratch objects (the count stayed at the 3 probe orphans).
* Dropped the 5 leftover build-1 views: `scratch_filter_ratio`, `scratch_nested_join`, `scratch_share_fixed_lod`, `scratch_share_naive`, `scratch_share_window`. Kept `scratch_b17_lineitem` and `scratch_b17_orders`.
* **Owner request:** drop the 3 orphan materialization objects from the manual probe (names in the status file) and their pipeline. The approval covers `scratch_*` views only.

## Checks (in a `/tmp/gos-61` copy)

| Check | Result |
|---|---|
| `pytest` full suite | 735 passed, 3 skipped, 2 failed. Both failures are in `tests/test_bi_seed.py` (session 60, same wave, in flight): `test_context_stage_no_longer_extracts_bi_files_itself` and `test_plan_03_reads_bi_import_dirs`, both `AssertionError: bi_import_dirs`; the `/tmp` copy may predate session 60's final edits. None in `test_dry_run.py` |
| `ruff check` + `ruff format --check` on my Python files | pass |
| `ruff check .` / `ruff format --check .` | only `bi_seed.py` (session 60): 3 E501, formatting |
| `mypy src` | only `bi_seed.py` (session 60): 3 union-attr errors |
| `gos-mv-dry-run --help` (installed entry point) | pass |
| `dry_run_tpch` | pass: 7/7 pass, no `scratch_tpch_*` view |

## Requests

* Session 60: fix `bi_seed.py` lint/format/mypy findings and the 2 failing `test_bi_seed.py` tests before the wave gate.
* Owner: orphan materialization objects (above). Also, templates/run/waves.json wave 2 check on the dry-run report (B35 files list) is not owned here.
* Session 66 (also owns the synthesis skill and plan 05): keep sections 5c and 6.
