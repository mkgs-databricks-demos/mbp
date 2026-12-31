# Build-2 Plan Index

## Overview

Build 2 hardens the SDK release and setup path, adds the modeled knowledge feature set (relationships, companion dashboard, wikis, Pages publishing, sub-agent routers, preview gating) behind `off | suggest | apply` flags, dogfoods it on TPC-H, releases SDK 0.2.0 and reruns the customer path. Source: [REQUESTS B1-B41 and D1-D16](REQUESTS.md).

* **Manifest:** [`docs/plans/waves.json`](../waves.json). Build-0 and build-1 waves stay as history with `"archived": true`; build-2 waves are `2-0`..`2-19` with `"build": "2"`, sessions `46`-`83`.
* **Workflow:** `hybrid`; `build_root` = this SDK folder; top-level `branch` = `mg-genie-ontology-build-2-plan`.
* **Executor:** external monitor at level 4 as in build 1; `authorization_policy.monitor_may_authorize` unchanged.
* **Workspace-specific values** only in gitignored files and `docs/sessions/`: SDK and TPC-H bundle overrides, `.local/build-2.json` (`pages_domain_id`, `bi_import_sample_dir` or `bi_import_sample: "skipped"`, `subagent_probe`, `tpch_rebind`, later `customer_path_root`).
* **Wave placement vs REQUESTS steps:** waves follow the REQUESTS [sequencing](REQUESTS.md#sequencing) order, except that requests whose files are disjoint from everything before them run earlier (B3-B7, B11-B13, B15, B34, B40, B41 in wave 2-2). Release (B1) runs in wave 2-17 so the customer path uses 0.2.0.

## Wave Map

| Wave | Name | Sessions (mode) | Requests |
|---|---|---|---|
| 2-0 | Hygiene & CI pin | 46, 47 (edit) | B33, B12 |
| 2-1 | Platform spike A (deploy) | 48 (allow_deploy) | B17 |
| 2-2 | Release tooling & setup hardening | 49, 50, 51, 52, 53, 54 (edit) | B30; B1, B2, B14, B15, B16; B3, B4, B5, B6, B7, B11, B15, B40; B34, B40, B14; B6, B40, B41; B13 |
| 2-3 | Platform spike B (deploy) | 55 (allow_deploy) | B17 |
| 2-4 | TPC-H rebind (deploy) | 56 (allow_deploy) | B13, B30 |
| 2-5 | Flags, relationship model, eval scoring | 57, 58, 59 (edit) | B18; B19, B41; B36 |
| 2-6 | BI seed & dry run | 60, 61 (edit) | B31; B35, B31 |
| 2-7 | Generators | 62, 63, 64, 65, 66 (edit) | B20, B23, B25, B26, B37 |
| 2-8 | Routers & dashboard deploy wiring | 67, 68 (edit) | B32; B21, B22 |
| 2-9 | Benchmark chains & versions | 69 (edit) | B38, B39 |
| 2-10 | Benchmark joins, agreement, routing | 70 (edit) | B24, B28, B32 |
| 2-11 | Run kit integration | 71, 72 (edit) | run kit wiring; B7, B11, B27, B39, B40 |
| 2-12 | TPC-H metric views (deploy) | 73 (allow_deploy) | dogfood B19, B23, B35, B37 |
| 2-13 | TPC-H agent + dashboard (deploy) | 74 (allow_deploy) | dogfood B20-B22, B32 |
| 2-14 | TPC-H Pages & wikis | 75, 76 (edit) | dogfood B26, B40, B41; B25 |
| 2-15 | TPC-H evaluation (deploy) | 77 (allow_deploy) | dogfood B24, B28, B36, B38, B39 |
| 2-16 | TPC-H report simulation & recommendations | 78, 79 (edit) | dogfood B37; B27 |
| 2-17 | SDK 0.2.0 release (deploy) | 80 (allow_deploy) | B1, B14, B16, B30 |
| 2-18 | Customer path report & design docs | 81, 82 (edit) | customer path on 0.2.0; B29 |
| 2-19 | Build-2 docs & observations | 83 (edit) | wrap-up |

Deploying waves (2-1, 2-3, 2-4, 2-12, 2-13, 2-15, 2-17) have exactly one session (single-writer rule).

## Owner Prerequisites (manual_prereqs)

| Id | Before wave | What |
|---|---|---|
| P2-1 | 2-0 | Retarget the genie-build-waves instance: vars file `build_branch` = `mg-genie-ontology-build-2-plan`, redeploy with `scripts/deploy_instance.py` from the web terminal, run setup |
| P2-2 | 2-0 | Write `.local/build-2.json` with `pages_domain_id`, and `bi_import_sample_dir` (native BI import output) or `"bi_import_sample": "skipped"` |
| P2-3 | 2-3 | Attach `scratch_b17_child` to `scratch_b17_parent` in the Genie UI (ids in session 48's summary) and set `subagent_probe` to `attached`, or `unavailable` if the preview is off |
| P2-4 | 2-4 | Run `docs/runbooks/b13_tpch_bundle_rename.md` bind commands from the web terminal; set `tpch_rebind: done` |
| P2-5 | 2-18 | Child build on a second domain with SDK 0.2.0 (previews off, then on in a preview-enabled workspace) following `docs/customer-path/run_plan.md`; set `customer_path_root` |

## Owner Items Outside the Manifest

* B8: orphan event-log schema decision (drop with `CASCADE` or keep and record why).
* B9, B10 and the gate-only mode of B16 are genie-build-waves changes (outside `build_root`): plan them on a genie-build-waves branch.
* Delete `templates/ontology-genie-agents/agents/ontology_agent.geniespace.json` after session 52 (sessions cannot delete files).
* After session 55: `bundle destroy -t dev` in `spikes/b17` and drop any remaining `scratch_b17_*` views.
* Move `ci/github/workflows/` to the repository `.github/workflows/` (session 47 documents the commands).
* Close PR #19 with the note from session 49.

## Shared Files (owner per wave)

| File | Owners by wave |
|---|---|
| `src/.../setup_project.py` | 51 (2-2), 57 (2-5), 68 (2-8) |
| `src/.../config.py`, `schemas/**` | 57 (2-5); `config.py` 67 (2-8) |
| `src/.../previews.py` | 57 (2-5), 65 (2-7), 67 (2-8) |
| `src/.../pages.py` | 53 (2-2), 65 (2-7) |
| `src/.../benchmark.py` | 59 (2-5), 69 (2-9), 70 (2-10) |
| `src/.../dashboard.py` | 62 (2-7), 68 (2-8) |
| `pyproject.toml` | 46 (2-0), 61 (2-6), 62 (2-7), 80 (2-17) |
| `skills/ontology-mv-synthesis/**` | 58 (2-5), 61 (2-6), 66 (2-7) |
| `skills/ontology-tuning/**` | 59 (2-5), 66 (2-7), 69 (2-9), 70 (2-10) |
| `skills/ontology-deep-eda/**` | 58 (2-5), 64 (2-7) |
| `templates/run/plans/05_*.md` | 58 (2-5), 61 (2-6), 66 (2-7) |
| `templates/run/waves.json`, `INDEX.md` | 71 (2-11) only |
| `templates/run/plans/**` (all) | 72 (2-11); single plans earlier as listed in each plan |

## Cross-Session Contracts

* `pages.title_collisions(client, domain_id, terms) -> list[str]`, `pages.link_metric_views(terms, registered) -> list[Term]` (53; used by 51, 75).
* `setup_project.deploy_guard(plan_json, project_resources) -> list[str]` (51; used by 56, 73, 74, 77, run kit plans).
* `previews.check_previews(ws, cfg) -> dict`, `config.resolve_modes(cfg, capabilities) -> dict` (57; used by 65, 67, 73).
* `relationships.load / validate / render_sql / render_dashboard_model` (58; used by 62, 63, 68).
* `bi_seed.ingest(dirs) -> Seed`, `write_seed` (60; used by 61, 62).
* `dry_run.dry_run(...)`, `sweep(...)`, console script `gos-mv-dry-run` (61).
* `dashboard.build_dashboard / validate_dashboard`, console script `gos-render-dashboards` (62).
* `subagents.plan_routers / resolve_cross_domain` (67).
* `benchmark.eval_timeout_s(n)`, scoring `basis` (59); `followup` type, `benchmark_version` (69); `cross_view`, `routing`, `kpi_agreement` (70).
* `release.compare_wheel_to_src / compare_published_skills / needs_version_bump` (50; used by 80).
* B17 go / no-go table in `docs/research/platform-pattern-checks.md` (55): every feature session reads it before choosing `apply` behavior.
