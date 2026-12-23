# Session 04 Job Configuration (wave 1) - run 1049578435549844

* Mode: edit. Skill source: `mcp:hls_fde_dev.scratch_gbw_mon_e2e.genie_build_session_runner`.
* Continuation: 0. No earlier status file or prior seed for session 04 in this run.
* Branch check: `.git/HEAD` of `build_root` is `refs/heads/mg-genie-mon-e2e-scratch`, checked at start and after the work.

## Context read

* Manifest `waves.json` (wave 1, session 04: owned path `scratch-mon-e2e-app/resources/orchestration.job.yml`, `allow_deploy: false`).
* `docs/plans/INDEX.md`, `docs/plans/04_jobs.md`, dependency summary `2026-12-23_w0-01-bundle-scaffold.md`, `databricks.yml`.
* `PROJECT_MEMORY.md` and `hi_genie/` do not exist at `repo_root` (checked by path). Manifest has no `context_files`.

## Changes

* Created `scratch-mon-e2e-app/resources/orchestration.job.yml`: job resource key `scratch_mon_e2e_job`, name `scratch-mon-e2e-orchestration`, no schedule or trigger, one task `refresh_orders_daily` with `pipeline_task.pipeline_id: ${resources.pipelines.scratch_mon_e2e_pipeline.id}`.

## Checks

* `databricks bundle validate --strict --target dev` from `scratch-mon-e2e-app`: pass ("Validation OK!"). Session 03's `resources/pipeline.pipeline.yml` was already present with resource key `scratch_mon_e2e_pipeline`, so the pipeline reference resolved during validation.

## Decisions / notes

* Nothing deployed or run (`allow_deploy: false`). No files outside owned paths touched. No requests for other sessions.
