# Using the Genie Ontology Modeled Knowledge SDK

This guide runs the SDK pipeline end to end for one domain: scaffold a project, set the workspace overrides, run the pipeline with a genie-build-waves instance and the run kit, and check the outputs of each wave. The [TPC-H example](../examples/tpch/README.md) is a complete project produced by builds 0-2. This guide describes SDK 0.2.x (0.2.0 is the build-2 release; see [CHANGELOG](../CHANGELOG.md)).

The SDK builds dogfood it through their own manifest ([docs/plans/waves.json](plans/waves.json)); customer projects run the run kit, and the build-1 and build-2 customer-path runs did so ([0.2.x run report](customer-path/run_report_0.2.0.md)). Known gaps are listed in the [build-0](build-0-observations.md), [build-1](build-1-observations.md) and [build-2](build-2-observations.md) observations and in the [build-3 requests](plans/build-3/REQUESTS.md); read them before a customer run.

## 0. Set up the SDK (once per workspace)

Before any project, choose where the SDK lives and deploy it as a bundle. Open `notebooks/setup_sdk` from the SDK folder on serverless and fill its widgets:

| Widget | Meaning |
|---|---|
| `sdk_catalog` | Existing catalog for the SDK schema (required) |
| `sdk_schema` | SDK schema. A **new** schema the SDK bundle creates is recommended (default `ontology_sdk`; the `dev` target prefixes it `dev_<user>_`) |
| `schema_mode` | `new` (recommended; targets `dev` or `prod`) or `existing` (the schema must exist; target `prod_existing_schema` creates only the `sdk_wheels` volume) |
| `readers` | Optional principals granted `USE_SCHEMA` and `READ_VOLUME` (user names, account-level groups, service principal application ids). Empty: the bundle default, which is the deploying developer in `dev` and `account users` in `prod` |
| `warehouse_id` | SQL warehouse (required) |

The notebook calls `setup_project.setup_sdk`: it checks that the catalog exists and that you can create the schema (or that the existing schema exists and you can create a volume in it), then writes the SDK bundle's gitignored `.databricks/bundle/<target>/variable-overrides.json` and prints the exact steps. Nothing is deployed, granted or created by the notebook; a missing catalog writes nothing. Then, from a terminal at the SDK root:

1. `databricks bundle validate --strict -t <target>`
2. `databricks bundle deploy -t <target>`: creates the schema (new mode) and the `sdk_wheels` volume, builds the wheel and uploads it to `<sdk_volume_path>/.internal/`; the `sdk_release` job copies it to `<sdk_volume_path>/releases/<version>/`, which later deploys keep ([wheel publishing](distribution/wheel_publish.md)).
3. `databricks bundle run sdk_smoke -t <target>`: proves the wheel installs and prints its version.
4. `databricks bundle summary -t <target>`: note the resolved SDK schema and the `sdk_wheels` volume path; projects need both.
5. Publish the seven skills into the same schema with `notebooks/publish_skills` ([skills publishing](skills/README.md)).

**After every SDK source change**, follow the [release checklist](distribution/wheel_publish.md#release-checklist) (build-2 request [B1](plans/build-2/REQUESTS.md#b1-release-wave)): bump the version in `pyproject.toml` (the CI `version-bump` job enforces it), redeploy the SDK bundle from a clean tree, run `sdk_release` (its `checks.wheel_content` compares the wheel with `src/`, `release.compare_wheel_to_src`) and rerun `notebooks/publish_skills` (it fails on any published-skill difference, `release.compare_published_skills`). A wheel that still prints the old version lacks the new modules; the guided notebook cannot import them from it.

## Getting the SDK

| Way | When | How |
|---|---|---|
| **Wheel** (default) | Every project | The SDK bundle publishes `genie_ontology_modeled_knowledge_sdk-<version>-py3-none-any.whl` to its `sdk_wheels` volume. Readers need `READ VOLUME` on it (`sdk_volume_grants`: the developer in `dev`, `account users` in `prod` by default; add project run-as principals and the genie-build-waves run-as user if they are not covered). Projects pin `sdk_version` in the metric-views overrides; the job environment installs `<sdk_volume_path>/releases/<sdk_version>/genie_ontology_modeled_knowledge_sdk-<sdk_version>-py3-none-any.whl` (`sdk_wheel_subpath` = `releases/${var.sdk_version}`). In notebooks: `%pip install --upgrade databricks-sdk <wheel path>` then `dbutils.library.restartPython()`. Release copies are kept across SDK deploys, so a project stays on its pinned version until you re-pin it (build-2 request [B2](plans/build-2/REQUESTS.md#b2-keep-older-wheel-versions)). Projects scaffolded before 0.1.2 set `sdk_wheel_subpath` to `releases/<version>` in their overrides |
| **Vendored** (opt-in) | No package egress or locked-down workspaces | `vendor` = `true` in the init notebook, `scaffold_project(..., vendor=True)` or `gos-scaffold --vendor`: copies the SDK modules the project notebooks import into `ontology-metric-views/src/genie_ontology_modeled_knowledge_sdk_vendored/` plus a `VENDORED_VERSION` file. No wheel prerequisite |
| **Editable install** | SDK development | `pip install -e .` at the SDK root (add `.[dev]` for pytest, ruff, mypy). The init notebook falls back to `<sdk>/src` only when the package is not installed and it runs from an SDK checkout |

## 1. Prerequisites

* A Unity Catalog workspace with serverless compute (jobs and notebooks) and a SQL warehouse.
* Genie (Genie Agents) enabled, and Discover domains if you want UC Pages.
* A target catalog where you can create a schema and views. Source tables need `SELECT` only; they are never written.
* Databricks CLI with Declarative Automation Bundles support for `genie_spaces` and `engine: direct` (build-0 used v1.27.0).
* Python 3.10+ with `pyyaml` and `jsonschema` for the local CLIs and tests (`pip install pyyaml jsonschema pytest`).
* A Git folder for the project, on a feature branch (never `main`).
* A [genie-build-waves](../../genie-build-waves/README.md) checkout, to deploy a build instance for the run.
* SDK setup done (step 0): the SDK bundle deployed, the wheel released and the seven SDK skills published in the SDK schema.

## 2. Set up a project with the guided notebook

Open the `notebooks/init_ontology_project` notebook from the SDK folder on serverless and run it top to bottom. It takes a project from inputs to ready to run:

1. The first cells install the dependencies and, when `sdk_wheel` is set, the published SDK wheel, then restart Python.
2. Fill the widgets. They start **empty** and the notebook does nothing until the required inputs are set (`domain_name`, `domain_context`, `target_catalog`, `target_schema`, a source input). The `example` dropdown (`none`, `tpch`) prefills them from `examples/tpch/sdk_config.json`; non-empty widgets win. For the setup step also set `warehouse_id`, `readers`, `curators`, `sdk_volume_path` (from step 0's bundle summary), `skills_catalog` / `skills_schema` (the SDK schema), `branch` and optionally `pages_domain_id`, `vars_file` and `genie_build_waves_dir`. For an external build monitor also set `monitor_principal` (user name or service principal application id) and optionally `monitor_job_level` (default `CAN_MANAGE_RUN` when a principal is set); `create_skills_schema` defaults to `false` because the skills schema is the existing SDK schema. `sdk_version` defaults to the installed SDK version; `vendor` defaults to `false` (see [Getting the SDK](#getting-the-sdk)).
   * **Check every widget value before running.** Widget values persist per user and per notebook, so values from an earlier project (for example the TPC-H example) can reappear with `example` = `none`. The notebook prints every widget value before it scaffolds; set `reset_widgets` to `true` and run once to clear them all (the run stops after the reset; run again).
   * `max_metric_views_per_agent`: a Genie Agent holds at most 50 data sources (build-2 decision D14). Since 0.2.0 the SDK has one limit constant, 50 (`config.AGENT_DATA_SOURCE_LIMIT`, build-2 request [B32](plans/build-2/REQUESTS.md#b32-genie-sub-agent-routers-and-the-50-source-agent-limit)); a domain with more views is split into several agents plus a [sub-agent router](#sub-agent-routers).
   * The `branch` widget is passed to the scaffold for the run kit `waves.json` and written to the vars file (build-2 request [B4](plans/build-2/REQUESTS.md#b4-guided-notebook-writes-every-input-the-run-kit-reads)). SDKs before 0.2.0 wrote `genie-build-<project_name>`; check the scaffolded `docs/plans/waves.json` `branch` on older projects.
   * Run the notebook from a copy outside the SDK Git folder (set `sdk_root` to the SDK checkout), or discard what it changes there before you commit SDK work: on serverless it adds `[tool.databricks.environment]` to the SDK `pyproject.toml`, creates `uv.lock` and saves outputs into the notebook. The notebook prints a warning when it runs inside the SDK folder; it ships with no saved outputs.
3. The notebook runs `config.validate_config` and `config.check_access`, then `setup_project.check_prereqs`, which reports each prerequisite as `pass`, `action`, `warn` or `skip`:
   * target catalog access and CREATE SCHEMA, and the warehouse;
   * `git_folder`: the project folder is in a Git folder on a feature branch (not `main`). Workspaces that return `DIRECTORY` instead of `REPO` for Git folders are checked through the Repos API (build-2 request [B3](plans/build-2/REQUESTS.md#b3-git-folder-prerequisite-for-directory-objects));
   * `skills`: the skills schema and the seven skills; then `skill_load` loads one skill by id (`get_skill` and its `SKILL.md`) as you, the identity the build runs as by default. An `action` names the failing id and the likely cause: a missing grant (USE CATALOG, USE SCHEMA and READ VOLUME on the skill) or the id format (`<catalog>.<schema>.<snake_case id>`) (build-2 request [B11](plans/build-2/REQUESTS.md#b11-uc-skills-load-by-id-in-unattended-child-sessions));
   * `pages_domain` and, when it is readable, `page_titles`: glossary titles that already exist in the domain and are not the project's (`pages.title_collisions`). Before the discovery wave the project has no term files yet, so re-run `check_prereqs` before the Pages wave (build-2 request [B6](plans/build-2/REQUESTS.md#b6-pages-preflight-reports-title-collisions));
   * `bundle_state` (`warn`): a bundle root path (`~/.bundle/<project_name>-ontology-*/<target>` in `dev`) already has deployment state. Expected after this project's own deploys; otherwise another project uses the same bundle name (see [step 4](#4-deploy-genie-build-waves-for-the-run));
   * in wheel mode, the SDK wheel for `sdk_version` at its stable path;
   * `scaffold_committed`: scaffold files are untracked or uncommitted, the branch has no upstream, or it has unpushed commits; the `action` prints the exact `git add` / `commit` / `push` commands (build-2 request [B40](plans/build-2/REQUESTS.md#b40-scaffold-and-pages-gaps-from-a-consumer-project-build)). `skip` when the Git CLI is not available: check the Git folder UI.
4. With `target_dir` set it scaffolds the project (`scaffold.scaffold_project`, `vendor` and `branch` passed through). `pages_domain_id` (as `domains/<id>`) and `skills` (`catalog`, `schema`) from the widgets are written into `sdk_config.json` first (`setup_project.config_with_setup_inputs`), so the file needs no hand edits. Then it writes both gitignored `variable-overrides.json` files from the same inputs (`setup_project.write_overrides`, see step 3), and writes the genie-build-waves vars file when `vars_file` is set (`setup_project.write_vars_file`; it must be outside the project because it holds workspace paths; `monitor_principal`, `monitor_job_level` and `create_skills_schema` are written when set).
5. It checks again that the scaffold is committed and pushed, and ends with a checklist of what is done and what you still have to do, and the exact deploy, setup and run commands. **Commit and push the scaffold on the build branch before the first build**: wave 0 does not commit scaffold files, and its gate fails on untracked ones. The commit is yours.

Re-running with the same inputs changes nothing. **Local files written by setup are never replaced** when they differ (overrides files, vars file): an edited file is kept unless `force` is `true`, and scaffold files follow the scaffold's own `force` rule. Published Unity Catalog skill files are a different rule: `notebooks/publish_skills` always replaces them with the current repo version ([skills publishing](skills/README.md), build-2 request [B15](plans/build-2/REQUESTS.md#b15-say-what-never-overwritten-covers)).

The scaffold is also available from a terminal with the installed SDK:

```bash
gos-scaffold --config <project>/sdk_config.json --target <project> --project-name <name> --sdk-root <sdk checkout>
```

The scaffold writes:

| Path in the project | Contents |
|---|---|
| `sdk_config.json` | validated inputs |
| `PROJECT_MEMORY.md` | run memory starter |
| `ontology-metric-views/` | metric view bundle (DAB 1); installs the SDK wheel (with `vendor=True`, vendored SDK modules under `src/genie_ontology_modeled_knowledge_sdk_vendored/`) |
| `ontology-genie-agents/` | Genie Agent bundle (DAB 2) |
| `docs/plans/` | run kit: `waves.json`, `INDEX.md`, `README.md`, `plans/*.md` |
| `docs/{research,semantics,context,data_profiles,registration,pages,deployment,tuning,sessions}/` | empty output folders |

Re-running the scaffold writes nothing unless `force` is set, and it never touches `.databricks/` or `.rendered/`.

## 3. The overrides files

Both bundles read workspace-specific values from gitignored files. The guided notebook writes them from the same inputs (never commit them):

| File | Keys |
|---|---|
| `ontology-metric-views/.databricks/bundle/<target>/variable-overrides.json` | `catalog`, `schema_name`, `warehouse_id`, `source_catalog`, `source_schema`, optional `schema_grants` (from `readers`); wheel mode adds `sdk_volume_path`, `sdk_version` |
| `ontology-genie-agents/.databricks/bundle/<target>/variable-overrides.json` | `catalog`, `schema`, `warehouse_id`, optional `agent_permissions` (`CAN_RUN` for `readers`, `CAN_EDIT` for `curators`) |

The agents bundle `schema` must be the schema DAB 1 actually registers into. In the `dev` target that is the dev-prefixed schema (`dev_<user>_<schema_name>`, where `schema_name` is the scaffolded `target_schema`); `write_overrides` resolves it from the current user. A mismatch blocked build-0 wave 0-8 once; check it with `information_schema.tables` after registration. Variable details are in the [metric views template README](../templates/ontology-metric-views/README.md) and the [Genie Agents template README](../templates/ontology-genie-agents/README.md).

Check both bundles before the run:

```bash
cd <project>/ontology-metric-views && databricks bundle validate --strict --target dev
cd ../ontology-genie-agents
gos-render-agents render agents .rendered --params .databricks/bundle/dev/variable-overrides.json
databricks bundle validate --strict --target dev
```

**On a fresh scaffold only the metric-views bundle validates.** The agents bundle has no `agents/*.geniespace.json` until the agent curation wave (run kit wave `4`) writes them, so `gos-render-agents` exits 1 ("no *.geniespace.json files found") and its `bundle validate` fails before then. Validate the metric-views bundle now and the agents bundle after wave `4`.

The render step is needed because the bundle CLI does not interpolate `${...}` inside `genie_spaces` space files. Agent files stay tokenized (`${target_catalog}.${target_schema}.<view>`); `.rendered/` is gitignored.

## 4. Deploy genie-build-waves for the run

Commit the scaffolded files on the feature branch, then follow the [run kit README](../templates/run/README.md):

1. Deploy a genie-build-waves instance for the project ([genie-build-waves README](../../genie-build-waves/README.md)) with:
   * `build_root` = the project root (the folder with `sdk_config.json`)
   * `manifest_path` = `<build_root>/docs/plans/waves.json`
   * `branch` = the feature branch
   The guided notebook writes this vars file (`vars_file` widget) and prints the `scripts/deploy_instance.py` commands.
   * Run `deploy_instance.py` (`--check-only`, then the deploy) **from the web terminal**, not from Genie Code: from a Genie Code Python subprocess the SDK runtime auth fails, and with a token the CLI refuses outside the web terminal (build-2 request [B9](plans/build-2/REQUESTS.md#b9-genie-build-waves-deploy_instancepy-docstring)).
   * The vars file carries `monitor_principal` and `monitor_job_level` (`CAN_MANAGE_RUN` by default) when you set a monitor principal, and `create_skills_schema` (`false` by default: the skills schema is the existing SDK schema).
   * Use a `project_name` no other project uses on the same bundle target. Bundles are named `<project_name>-ontology-metric-views` / `<project_name>-ontology-genie-agents`; two projects with the same bundle name share one deployment state, and a deploy of one can repoint or delete the other's jobs, schema and Genie space. Projects scaffolded before SDK commit `cc19637` used the template names: re-render them before deploying. **Before every deploy, run the deploy guard** (build-2 request [B7](plans/build-2/REQUESTS.md#b7-pre-deploy-guard-against-another-projects-bundle-state)): the Databricks CLI cannot run from serverless notebook shells, so in the web terminal run `databricks bundle plan -t <target> -o json > plan.json` in the bundle folder, then `setup_project.deploy_guard(plan, project_resources)` (in a notebook, or Python in the web terminal) with the resource keys the project created (for example `jobs.register_metric_views`, `schemas.ontology`). It returns the problems: a `delete` or `recreate` of a resource the project did not create, or an `update` that renames one. Deploy only when it returns none. `check_prereqs` warns (`bundle_state`) when a bundle root path already has state.
2. The SDK skills are loaded by Unity Catalog id from the SDK schema (step 0); sessions fall back to `<sdk>/skills/<folder>/SKILL.md` if a skill is not in their skill list. In the build-1 customer-path run every session used the fallback (build-2 request [B11](plans/build-2/REQUESTS.md#b11-uc-skills-load-by-id-in-unattended-child-sessions)), so keep the SDK checkout readable by the build identity. Setup also publishes the genie-build-waves runner, integrator and monitor skills into the vars file's `skills_schema`, which the run kit sets to the SDK schema: both skill sets share that schema.
3. Run setup and check that `validate_manifest` reports 0 errors. Review the rendered session authorizations. Deploying sessions need `bundle.deploy` on their bundle, and the registration and tuning sessions also need a run of `register_metric_views` (in build-0, deploy approval alone was not enough).
4. UC Pages need an existing Discover domain. If there is none, the pages session ends `blocked` and **its wave gate fails**, which stops the build: later waves do not run until a domain exists, or the owner defers publishing (marks the session `pass` with a note and repairs the wave from its integrate task). Create or choose a domain before the build, or plan to defer and publish later from the owner cell in `docs/pages/pages_registration.md`. **Page titles are unique per domain**: a glossary term whose title already exists as another project's page is skipped as `exists_not_owned`, the pages session ends `blocked` and the wave fails. Use one Discover domain per project, or tell the discovery wave to qualify shared entity names in `domain_context` (for example `Bakehouse Customer` instead of `Customer`) before the build (build-2 request [B6](plans/build-2/REQUESTS.md#b6-pages-preflight-reports-title-collisions)). Build-1 request [R3 item 3](plans/build-1/REQUESTS.md#r3-fix-the-run-kit) adds a domain prerequisite and a deferred path so the wave passes.
5. Start the build job and watch each wave gate. Review and merge the feature branch PR yourself; sessions never push to `main`.
6. Owner actions a build can stop on, and what to do:
   * **A session's delete of a file in its own folder was refused** (it ends `blocked` with the refused move to Trash): delete the file yourself, set the session's status file to `pass` with an `owner_note`, and repair the wave from its integrate task (build-2 request [B10](plans/build-2/REQUESTS.md#b10-genie-build-waves-deletes-inside-owned_paths)).
   * **Tuning is exhausted** (wave `13` `asymptote` fails after 6 plans): append iterations, or accept the curve by committing `docs/tuning/owner_acceptance.md` on the feature branch and repairing wave `13` from its integrate task; the gate then passes the `asymptote` check (SDK `6313597`, [run kit README](../templates/run/README.md#running-a-build) step 5).

To redo part of a run, start the job with `only` set to the wave task keys you need (for example the deployment and tuning waves after a metric view fix).

## 5. Expected outputs per wave

Wave ids and sessions are those of the run kit ([run kit INDEX](../templates/run/INDEX.md), which also lists each wave's gate checks and the preview feature table). The last column links the matching TPC-H output.

| Wave | Session(s) | Outputs | Gate evidence | TPC-H example |
|---|---|---|---|---|
| `0` Inputs check | 01 | `docs/inputs_report.md` | config valid, sources readable | `examples/tpch/sdk_config.json` |
| `1` Discovery | 02, 03, 04 | `docs/research/*.md`, `docs/semantics/<term>.md`, `docs/context/**`, `docs/data_profiles/*.md` + `data_model_summary.md` | research sources, glossary parses, verified join cardinalities | [data model summary](../examples/tpch/docs/data_profiles/data_model_summary.md) |
| `2` Metric view synthesis | 05 | `ontology-metric-views/metric_views/<domain>/*.yml` + `manifest.json` | `mv_yaml validate` exit 0, no literal source names | [manifest.json](../examples/tpch/ontology-metric-views/metric_views/manifest.json) |
| `3` Registration | 06 | registered metric views; `docs/registration/registration_results.md` | `registration_job`, `mv_smoke` | [registration results](../examples/tpch/docs/registration/registration_results.md) |
| `4` Pages + curation | 07, 07b, 08, 08b | UC Pages with Data usage links; wikis (Beta); `ontology-genie-agents/agents/*.geniespace.json`, `resources/genie_agents.yml`, `docs/domain_manifest.yml`; companion dashboard `dashboards/<domain>.lvdash.json` and `resources/dashboards.yml` | `validate_space` 0 errors, tokenized agent files, `pages_data_usage`, `dashboard_file` | [pages registration](../examples/tpch/docs/pages/pages_registration.md), [domain manifest](../examples/tpch/docs/domain_manifest.yml) |
| `4b` Router curation | 08c | `agents/<domain>_router_agent.geniespace.json` when a domain has more than one agent; `docs/previews/subagents.md` | `router_plan` | [sub-agents preview](../examples/tpch/docs/previews/subagents.md) |
| `5` Agent + dashboard deployment | 09 | deployed Genie Agents, router and dashboard (one deploy); probe answers | `agent_probe`, `dashboard_probe`, `kpi_agreement`, `subagent_grants` | [agent validation](../examples/tpch/docs/deployment/agent_validation.md), [dashboard probe](../examples/tpch/docs/dashboards/dashboard_probe.md) |
| `6` Benchmark authoring | 10a, 10b, 10c | `docs/tuning/benchmark/*.yml` (view groups, `cross_view`, `followups` chains, `routing`) | coverage gaps listed, `routing_benchmark` | [benchmark folder](../examples/tpch/docs/tuning/benchmark/) |
| `7` Baseline | 11 | `docs/tuning/benchmark_results.md`, `accuracy_history.json` (Chat mode, scored on result rows) | `benchmark_results` | [benchmark results](../examples/tpch/docs/tuning/benchmark_results.md) |
| `8`-`13` Tuning | 12-17 | one iteration per wave until accuracy flattens; MV-first fixes | `asymptote`, `coverage_closed` on `13` | [tuning summary](../examples/tpch/docs/tuning/tuning_summary.md) |
| `14` Report simulation | 18 | `docs/evaluation/**` | report accuracy | [build-2 report simulation](../examples/tpch/docs/evaluation/build2/report_simulation_results.md) |
| `15` Recommendations | 19 | `docs/previews/RECOMMENDATIONS.md`, `docs/previews/README.md` | `preview_report` | [recommendations](../examples/tpch/docs/previews/RECOMMENDATIONS.md) |
| `16` Cross-domain router | 20 | `agents/cross_domain_router_agent.geniespace.json` when `sdk_config.json` lists `cross_domain_agents` | `router_plan`, `subagent_grants` | - |

TPC-H results: build 0 had 7 metric views and 1 Genie Agent with a 93.3% baseline on 15 questions. Build 1 tuned to 94.8% (tuning) and 97.6% (holdout), with report simulation at 83.75%. Build 2 (SDK 0.2.0) added the companion dashboard, relationships and benchmark v2 (251 questions): tuning 93.2%, holdout 91.3%, cross-view 90.5%, chains 3/4, KPI agreement 7/7 tiles and report simulation 40/40 = 100.0%. v2 is not directly comparable with build 1 (251 vs 233 questions) ([build-2 observations](build-2-observations.md)).

## Sub-agent routers

A domain with more metric views than one Genie Agent holds (50 data sources, D14) is split into several agents. A sub-agent router is a Genie Agent that sends each question to the right one (build-2 request [B32](plans/build-2/REQUESTS.md#b32-genie-sub-agent-routers-and-the-50-source-agent-limit), design [L200-M](design/L200-M-genie-subagent-router.md)). The template details are in the [Genie Agents template README](../templates/ontology-genie-agents/README.md#sub-agent-routers-b32).

* **Who writes them.** Run-kit session 08c (wave `4b`) writes `agents/<domain>_router_agent.geniespace.json` when agent curation gives a domain more than one agent. When `sdk_config.json` lists `cross_domain_agents`, session 20 (wave `16`) writes `agents/cross_domain_router_agent.geniespace.json` over other projects' agents. Both sessions write files only. Session 09 deploys the domain router with the other agents; session 20 deploys the cross-domain router after the domain agents exist.
* **Attaching is manual.** Sub-agents are attached by hand in the Genie UI: no API, `serialized_space` field or bundle path attaches them yet (B17 C21). `subagents_mode` `apply` therefore runs as `suggest` (with a warning and an owner request in `docs/previews/subagents.md`), and `regulated_domain: true` turns routers off.
* **One anchor metric view.** A router carries one metric view as its data source, because the API refuses a space with zero data sources (C19).
* **Preflight before attaching.** After the deploy and before attaching, run `previews.preflight_subagents(ws, router_id, {key: agent_id}, principals=[...])` with the ids from `databricks bundle summary`. It checks that the sub-agents preview is on, that the person attaching has `CAN EDIT` on the router and `CAN VIEW` on each sub-agent, and returns `{ok, checks, warnings}`; it never raises.
* **Cross-domain ids.** Session 20 reads each listed project's agent ids from `databricks bundle summary -t <target> -o json`. The `cross_domain_agent_ids` bundle variable (keyed `<domain>.<agent_key>`, default `{}`) overrides them; set it per target in `variable-overrides.json` only, never in a committed file. The resolved ids go to the gitignored `.rendered/cross_domain_agents.<target>.json`.
* **Limits** (`subagents.check_router`): at most 50 sub-agents per parent, at most 5 nesting levels including the parent, no agent twice in a chain, and no agent created from an AI/BI dashboard.

## 6. Promote

Only `catalog`, `warehouse_id` and the deployment target change between environments. Add a target to each bundle, write its overrides file, and deploy with `--target <env>`. Users other than the owner need `USE CATALOG`, `USE SCHEMA` and `SELECT` on the metric views to use an agent.

## Appendix: manual setup

Without the notebooks, the same steps by hand:

1. **SDK bundle overrides**: `<sdk>/.databricks/bundle/<target>/variable-overrides.json` with `sdk_catalog`, `sdk_schema`, `warehouse_id` and, optionally, `sdk_schema_grants` / `sdk_volume_grants`; then the deploy steps in step 0.
2. **Scaffold**: `gos-scaffold` as in step 2 (add `--vendor` for the vendored copy).
3. **Project overrides**: write the two files in step 3 by hand. Keep `catalog` identical and set the agents `schema` to the resolved metric-view schema; after registration, confirm it with `information_schema.tables`.
4. **Vars file**: a JSON file outside the repository with `project_name`, `instance_suffix`, `build_root` (project root), `build_branch`, `manifest_path` (`<build_root>/docs/plans/waves.json`), `skills_catalog`, `skills_schema` ([genie-build-waves README](../../genie-build-waves/README.md)); optionally `monitor_principal`, `monitor_job_level` and `create_skills_schema` (see step 4.1).
5. Validate both bundles, commit on the feature branch, deploy the genie-build-waves instance, run setup and start the build (step 4).
