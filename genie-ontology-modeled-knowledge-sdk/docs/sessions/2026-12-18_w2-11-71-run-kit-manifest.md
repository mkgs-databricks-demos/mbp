# Session 71 (wave 2-11): run kit manifest for build 2

Run 605072441871957, plan `docs/plans/build-2/71_run_kit_manifest.md`, branch `mg-genie-ontology-build-2-plan` (head d02c2d49 at start). Mode edit, no deploy, no Git.

## Problem

The run kit manifest (`templates/run/waves.json`) did not wire the build-2 sessions and gate checks: 08c and 20 were only exempted in `tests/test_run_kit.py` (`PENDING_PLANS`), session 19 and the B35/B39/B40/B7 checks were missing, and the owned paths of 05, 06, 07, 10c lagged their plans.

## Changes

* `templates/run/waves.json`
  * New wave `4b` (Sub-agent Router Curation, session 08c) right after wave 4, and new waves `15` (Preview Recommendations, session 19) and `16` (Cross-domain Router, session 20, deploys `ontology-genie-agents`). Existing wave ids unchanged; wave 4 concurrency 2 -> 4.
  * Gate checks added: `mv_dry_run` (2, B35), `relationships` (3, B23), `pages_data_usage` and `dashboard_file` (4, B40/B20), `router_plan` (4b, 16), `dashboard_probe` and `subagent_grants` (5, 16), `routing_benchmark` and `kpi_agreement` (6), `kpi_agreement` (14), `benchmark_frozen` (8-13, B39), `preview_report` (15, B27). B39 owner request point `P-benchmark-review` as a wave 8 `manual_prereqs` entry, plus a wave 7 gate line on `benchmark_defect` tags.
  * Every deploying session (06, 09, 11, 12-17, 20) starts its scope with the B7 `setup_project.deploy_guard` step.
  * Per-feature sessions state their `off` no-op (06, 07, 07b, 08b, 08c, 19, 20).
  * Owned paths per plans: 05 (+relationships, seed review, dry-run report, `sql.ddl` on `scratch_<project>_*` views), 06 (+rendered relationships, `mv_relationships.md`), 07 (+`pages_publish.md`), 10c (+followups, routing). Session 09 depends on 08, 08b, 08c and its scope covers the dashboard (D1).
* `templates/run/INDEX.md`: wave map with 07b/08b/08c/19/20 and waves 4b/15/16, a Preview Features table, ownership, contracts, required checks, deploy guard note, dependency graph; fixed the validate_bundles sentence (waves 2-3 are metric-views only).
* `tests/test_run_kit.py`: removed `PENDING_PLANS` (on-disk plans must equal referenced plans); deploy-guard structural rule with a negative case (`deploy_without_guard`); new tests `test_wave_ids_append_only`, `test_build2_sessions_wired`, `test_build2_gate_checks`, `test_preview_sessions_gated_on_mode`, `test_deploying_plans_name_deploy_guard` (run_kit_plans); updated report-wave order and both-roots wave list (+4b, 16).

## Decisions

* 08c runs in wave `4b`, not wave 4: it reads session 08's agent plans (a same-wave `depends_on` is a validator warning) and its router files sit under session 08's `agents/**` and `resources/**`.
* Session 20 deploys in wave 16 (D16, and session 72 added the deploy guard to plan 20). Plan 20 line 4 still says "Files only; deployment is session 09"; raised as a request.
* `benchmark_frozen` gate line uses `benchmark.frozen_changes` (exists in the SDK).

## Checks (from a /tmp copy, GENIE_BUILD_WAVES_DIR set)

* `tests/test_run_kit.py`: 34 passed, 0 skipped (validate_manifest and scaffolded kit validate with 0 errors, 0 warnings).
* Full suite: 943 passed, 3 skipped (live CLI checks only).
* `ruff check`, `ruff format --check`: clean. `mypy src`: no issues.
* Negative probe: removing the guard text from plan 20 fails `test_deploying_plans_name_deploy_guard`.

## Files modified

* `templates/run/waves.json`
* `templates/run/INDEX.md`
* `tests/test_run_kit.py`
