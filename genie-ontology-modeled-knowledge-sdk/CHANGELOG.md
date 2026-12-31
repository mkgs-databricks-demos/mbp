# Changelog

All notable changes to the Genie Ontology Modeled Knowledge SDK. The version has one source, `pyproject.toml`; `genie_ontology_modeled_knowledge_sdk.__version__` reads it (see `tests/test_version.py`).

## 0.2.5 (build 2, P2-5, 2026-12-22)

Nested joins in the UC page Data usage links (observation 27). Plan 07 task 2 built the source table to metric view map from "each metric view YAML `source` and `joins`", which sessions read as top-level joins only; in `bakehouse3` the terms on a table reached only through `franchise.supplier` lost their sales view link and the wave 4 check `pages_data_usage` failed.

* New `mv_yaml.referenced_tables(mv, params=None)`: the `source` and every join `source` at any nesting depth (built on the recursive join walk the validator already used), SQL sources included, tokens substituted when `params` is given.
* New `pages.registered_view_map(mv_bundle_dir, params, *, registered=None)`: the `{table: [view full names]}` map for `link_metric_views`, read from `metric_views/manifest.json` (or the YAML files), accepting `resolved_target.json` keys (`catalog`, `schema`) for the target pair.
* Plan 07 task 2 calls `registered_view_map` instead of describing the walk, and says nested joins count; the wave 4 `pages_data_usage` gate names the helper.
* Tests: a fixture metric view whose nested join reaches a table no top-level join does; `link_metric_views` lists both views for that table; plan 07 wording.

## 0.2.4 (build 2, P2-5, 2026-12-22)

Run kit fixes found by the customer-path child build (`bakehouse3`), released as a patch so new and re-scaffolded children get them. Each fix has a run kit or unit test that fails on the 0.2.3 templates.

* Coverage is a tuning target (observations 33 and 35): wave 6 lists coverage gaps in `docs/tuning/coverage_gaps.md` (session 10c owns it, not a wave 6 blocker); tuning closes them under one rule (new questions in the tuning split, one `benchmark_version` per iteration, none in iteration 6); waves 10-13 converge only with no gaps; wave 13 requires `coverage_closed`.
* Not-triggered required checks (observation 31): a required gate check whose condition does not apply (no router, no dashboard, relationships off) reports `pass` with detail `not triggered: <reason>`, never `skip`, because the gate accepts only `pass`.
* Deploy freshness (observation 32): a no-op deploy counts as fresh when this run's `bundle plan` lists the agent or dashboard as unchanged; the probes still run in this run (wave 5 gate, plan 09).
* Owned paths (observation 28): session 03 owns `docs/previews/bi_import.md` and session 08 owns `docs/previews/query_time_joins.md`, as their plans already said. A run kit test checks that every plan's Owned Paths is owned in `waves.json`.
* Companion dashboard wiring (observations 15, 30 and 36): session 08b writes `resources/dashboards.yml` with `dashboard.bundle_resource(<domain>)` and `sync.exclude: ["../**/*.lvdash.json"]` (`dashboard.SYNC_EXCLUDE`), and owns that file (session 08 now owns only `resources/genie_agents.yml`). The included-file pattern is relative to `resources/`; the CLI merges it as `**/*.lvdash.json` at the bundle root. The wave 4 `dashboard_file` check requires both; plan 09 checks the merged config after rendering and stops before deploying if either is missing. No owner sync prerequisite or edit to the agents `databricks.yml` is needed. Fresh scaffolds keep the dashboard map empty and no sync mapping until the dashboard file exists, avoiding an unmatched-pattern strict-validation error.
* Metric view relationships on every deploy (observation 29): new `setup_project.enable_mv_relationships(project_dir)` and `setup_project.metric_views_deploy_args(project_dir)`. Plans 06 and 12 pass the same `--var` from the helper, so a tuning deploy no longer resets the job parameter and drops the relationships; plan 12 checks the constraints after each registration run.
* Scaffold `.gitignore` (observation 16): `scaffold_project` creates the project-root `.gitignore` with `.build-status/`, or appends the line to an existing file without rewriting it.

## 0.2.3 (build 2, P2-5, 2026-12-20)

Benchmark run mode (build-2 observation 19), released as a patch so the customer-path preview run (`bakehouse3`) records the mode of every evaluation. Genie runs benchmarks in Agent mode, Flash (Agent mode with less reasoning) or Chat mode; `run_eval` sent no mode, so every evaluation used the server default (Chat, as the UI shows for every build-2 run) and the history did not say which. On 2026-12-20 the eval-runs API refused Agent and Flash ("not yet supported for benchmark evaluation runs"): Chat is the only mode a build can run.

* `run_eval` takes `execution_mode` (`EXECUTION_MODES`: `agent`, `flash`, `chat`; default `DEFAULT_EXECUTION_MODE` = `chat`, the only mode the API runs today; the API's `GENIE_EVAL_EXECUTION_MODE_*` names are accepted). `None` sends no mode (server default). An unknown mode raises `ValueError` before a run starts.
* `EvalRun.execution_mode` holds the mode the run reports, else the requested one; `history_entry(..., execution_mode=...)` records it in `accuracy_history.json`.
* The `ontology-tuning` skill and run kit plans 11 and 12: tune and gate in Chat mode (the API's only mode) and record `run.execution_mode`; Agent and Flash, from the UI, are a comparison, never separate tuning targets.

## 0.2.2 (build 2, P2-5, 2026-12-20)

Patch for follow-up chain scoring found by the customer-path child build (`bakehouse2`): every chain turn scored 0 in the baseline and all four tuning iterations. `run_chains` ran each turn's committed, tokenized `expected_sql` (`${target_catalog}.${target_schema}.<view>`) on the warehouse as-is, which fails with `PARSE_SYNTAX_ERROR`. Single questions were not affected (space benchmarks are resolved by `geniespace render`). The TPC-H evaluation in build 2 resolved the tokens by hand before `run_chains`.

* `run_chains`, `run_chain` and `run_benchmark` take `params`: a mapping or the path of `docs/registration/resolved_target.json` (the same input as `geniespace render --params`). With `warehouse_id`, tokenized `expected_sql` (chain turns included) is resolved before anything is asked.
* Tokenized `expected_sql` with a `warehouse_id` and no `params` now raises `ValueError` naming the questions, before any Genie call, instead of scoring every turn 0. An unresolved or unsafe value raises the same way (`mv_yaml.substitute`).
* New `benchmark.render_questions(questions, params)` and `benchmark.target_params(params)`.
* The `ontology-tuning` skill and run kit plans 11 and 12 pass `params="docs/registration/resolved_target.json"` to `run_chains` and the `run_benchmark` fallback.

## 0.2.1 (build 2, P2-5, 2026-12-19)

Patch for two companion dashboard defects found by the customer-path child build (`bakehouse2`, run 1, session 08b): the workspace refused to save the generated `.lvdash.json`. The TPC-H names were short enough to hide the first defect.

* Widget names stay at 63 characters or fewer: a longer `<dataset>_<measure alias>` or `kpi_<view>` name keeps a readable prefix and ends in `_` plus 8 hex digits of the full name's SHA-1, so names stay unique and stable across rebuilds. `kpi_widget_name` uses the same rule, so benchmark `tile:<name>` tags keep matching.
* Counter (KPI) widgets get `spec.data.queryName: main`, like the chart widgets; without it a counter can render empty.
* `validate_dashboard` reports both: a widget name over 63 characters, and a widget with queries whose `spec.data.queryName` does not name one of them.
* The committed TPC-H dashboard (`examples/tpch/ontology-genie-agents/dashboards/tpch_supply_chain.lvdash.json`) is regenerated: the only change is `queryName` on its 7 counters.

## 0.2.0 (build 2, 2026-12-18)

Build 2 hardens the release and setup path and adds the modeled knowledge feature set behind `off | suggest | apply` flags. Request numbers refer to [build-2 requests](docs/plans/build-2/REQUESTS.md); the release record is [release_0.2.0.md](docs/distribution/release_0.2.0.md).

**Release and versioning**

* Release checks in the new `release` module: wheel content against `src/` (`compare_wheel_to_src`), published skill hashes (`compare_published_skills`), the version-bump rule (`needs_version_bump`, CI job `version-bump`) and the one-run verdict rule (`release_verdict_errors`, CLI `check-verdict`); a release checklist in [wheel_publish.md](docs/distribution/wheel_publish.md#release-checklist) (B1, B2, B14, B16).
* Published skills carry a `VERSION` file with the SDK version; published skill files are always replaced by the repo version, and "never overwritten" covers local project files only (B14, B15).
* `sdk_release` runs the wheel-content check and reports `checks.wheel_content`; `publish_skills` defaults `sdk_version` to the checkout's version and fails on any published-skill difference (B1).
* Seven skills: `ontology-dashboard` joins the six `ontology-*` skills.

**Setup and scaffold**

* `check_prereqs` finds Git folders returned as `DIRECTORY` and looks for the wheel under `releases/<version>/` (B2, B3).
* The guided notebook writes `pages_domain_id`, `skills` and `branch`, defaults `max_metric_views_per_agent` to 30, can reset widgets and warns inside the SDK folder; `write_vars_file` takes the monitor and skills-schema options (B4, B5, B40).
* Pre-deploy guard `setup_project.deploy_guard` refuses a deploy that deletes or renames another project's resources, named before every deploying run kit plan (B7).
* A fresh scaffold validates before curation (empty `genie_spaces`); `scaffold_project(force=True)` merges `sdk_config.json`; the scaffold report and `PROJECT_MEMORY.md` carry the SDK version (B14, B34, B40).
* UC skills load by id in unattended child sessions (B11).
* TPC-H bundles use project-specific bundle names (B13).

**Modeled knowledge feature set**

* Feature flags and preview detection (`previews.check_previews`, `config.resolve_modes`) with a platform checks go / no-go table (B17, B18).
* Relationship model from EDA (`relationships`), UC metric view relationships (Beta) and query-time join guidance (B19, B23, B24).
* Companion AI/BI dashboard generation (`dashboard`, `gos-render-dashboards`), dashboard deploy wiring in the agents bundle and dashboard relationships (B20, B21, B22).
* UC wikis (Beta, `wikis`) and the Pages publish flag (Beta) (B25, B26).
* Genie sub-agent routers and one limit constant for agent data sources (`subagents`, D11-D16) (B32).
* Native BI import as a Wave 4 seed (`bi_seed`) and a registration dry run in a scratch schema (`dry_run`, `gos-mv-dry-run`) (B31, B35).
* Pages preflight reports title collisions; `values_from_eda` on glossary terms (B6, B41).
* Recommendations wave and local metric view suggestions in the run kit (B27).

**Benchmark and tuning**

* Evaluation scoring on result rows with a per-question `basis` and `eval_timeout_s` (B36).
* Report-driven dimension coverage and measure naming rules (B37).
* Multi-turn benchmark chains, benchmark defect review and versions (B38, B39).
* `cross_view` and `routing` categories and dashboard / Genie KPI agreement (B24, B28, B32).

**Fixes and hygiene**

* `register_single_mv` (template and TPC-H example) no longer calls `dbutils.jobs.taskValues.set` inside the `register_each_mv` `for_each` iteration, which failed every iteration in workspaces without task values in `for_each`; the result is still returned with `dbutils.notebook.exit`. Reported and first fixed in PR #19 by @nulledBrad (B30).
* Repo hygiene: lint coverage, `sync.exclude` and the stale plan index (B33); the publish-skills action is pinned to a reviewed commit (B12).

## 0.1.2 (2026-11-30)

* `databricks-sdk` floor raised to `>=0.171.0,<1` (the latest release on 2026-11-30); the CI floor matrix entry follows.
* Includes the post-0.1.1 build-1 changes outside `src/`: project-specific bundle names in the templates, the run kit fixes (agents bundle validated from wave 4, the wave 13 owner-acceptance path) and the `ontology-tuning` skill text.
* Templates, the TPC-H dogfood and `notebooks/publish_skills` pin `sdk_version` `0.1.2`.
* Versioned wheel releases (closes build-2 request B2): the new `sdk_release` job copies the deployed wheel to `<sdk_volume_path>/releases/<version>/`, which later deploys keep, and verifies the release copy installs. Templates and TPC-H default `sdk_wheel_subpath` to `releases/${var.sdk_version}`. 0.1.1 was rebuilt from `4e7c635` into `releases/0.1.1`. Projects scaffolded before 0.1.2 set `sdk_wheel_subpath` to `releases/<version>` in their overrides ([wheel_publish.md](docs/distribution/wheel_publish.md#versioned-releases-since-012)). `setup_project.check_prereqs` still looks for the wheel in `.internal/` (unchanged `src/`); it finds the latest version there.

## 0.1.1 (build 1, republished 2026-11-26)

The 0.1.0 wheel was published in wave 1-2b and not rebuilt afterwards; 0.1.1 is the first wheel built from the full build-1 source.

* Adds the modules missing from the 0.1.0 wheel: `setup_project` (guided setup, prerequisite checks, overrides and vars files) and `skills_publish` (Unity Catalog skills publishing).
* `benchmark`: the verdict comes from `assessment`; `manual_assessment` is only a flag (0.1.0 scored every result BAD).
* `pages`: synonyms are compared order-insensitively (the Pages API stores them sorted), so a second upsert changes nothing.
* Consumer access per target through complex grant variables (`schema_grants`, `agent_permissions`, `sdk_schema_grants`, `sdk_volume_grants`): the deploying developer in `dev`, `account users` elsewhere, overridable per target; setup takes `readers` / `curators` and checks that groups are account-level.
* Templates and the TPC-H dogfood pin `sdk_version` `0.1.1` (an SDK bundle deploy replaces the volume's artifacts, so the 0.1.0 file is gone).
* The SDK bundle's wheel build removes `build/` and `dist/` first; a stale `build/lib` had shipped old module copies.

## 0.1.0 (build 1)

* Shipped as a versioned pure-Python wheel (`genie_ontology_modeled_knowledge_sdk-0.1.0-py3-none-any.whl`), built by the SDK bundle's `artifacts.sdk_wheel` block and uploaded to the SDK bundle's `sdk_wheels` volume (`workspace.artifact_path`).
* Console scripts: `gos-check-config`, `gos-validate-mv`, `gos-build-manifest`, `gos-render-agents`, `gos-scaffold`, `gos-resolve-target`, `gos-benchmark` (`python -m genie_ontology_modeled_knowledge_sdk.<module>` keeps working).
* `sdk_smoke` job in the SDK bundle: installs the built wheel through a job environment and exits with `__version__`.
* Metric-views template installs the pinned wheel through a job environment (`sdk_version`, `sdk_wheel_subpath`, `sdk_volume_path`, `sdk_wheel`).
* `scaffold_project(..., vendor=False)` by default; `vendor=True` copies the import closure of the SDK modules the template notebooks import and writes `VENDORED_VERSION`.
* Library and template fixes from build-1 waves 1-0 and 1-1 (CI, lint/type config, `databricks-sdk>=0.45.0` floor, SDK bundle, geniespace split and render, domain-scoped pages, required `consumer_group`, `targets.resolve_target`, benchmark library).
* Skills (not in the wheel): the six `skills/ontology-*` reconciled with the platform skills and limited to SDK runs, verified metric view patterns ([platform-pattern-checks](docs/research/platform-pattern-checks.md)), the exhaustive tuning protocol in `ontology-tuning`, a `skills/README.md` index (wave 1-2), and Unity Catalog publishing with a workspace-folder fallback (wave 1-3).
* Run kit and setup (not in the 0.1.0 wheel): `templates/run` fixed and given a `branch` (wave 1-4); guided setup notebooks (wave 1-4), whose `setup_project` module first shipped in 0.1.1.
* Build-1 results and open items: [build-1 observations](docs/build-1-observations.md).

## 0.0.1 (build 0)

* First build: `config`, `mv_yaml`, `manifest`, `geniespace`, `pages`, `benchmark`, `scaffold`, six `skills/ontology-*`, two bundle templates, the run kit and the TPC-H dogfood. Distributed by vendoring modules into projects.
