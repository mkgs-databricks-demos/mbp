# TPC-H dogfood project

This folder is a Genie Ontology run project for the public `samples.tpch` data set, scaffolded by the SDK itself. Build-0 used it to dogfood the SDK end to end: domain research, deep EDA, metric view synthesis and registration, UC Pages, Genie Agent curation, deployment and tuning. Build 1 refreshed it: registration from the installed SDK wheel, DRAFT UC Pages in a development domain, exhaustive MV-first tuning and an independent report simulation. Build 2 (SDK 0.2.0) added the relationship file and UC metric view relationships, a registration dry run, the companion AI/BI dashboard, preview probes and recommendations, benchmark v2 (251 questions with follow-up chains and cross-view questions), KPI agreement between dashboard and Genie, and a second report simulation (40/40 = 100.0%). It holds no workspace-specific values except the agreed `docs/registration/resolved_target.json`.

## Inputs

`sdk_config.json` (validated by `genie_ontology_modeled_knowledge_sdk.config.validate_config`):

* `domain_name`: `tpch_supply_chain`
* `source_tables`: `samples.tpch.{customer,orders,lineitem,part,partsupp,supplier,nation,region}`
* `target_catalog`: `main`, `target_schema`: `ontology_tpch`. These are documented example values. The real dev catalog and schema come from the gitignored bundle overrides at deploy time
* `max_metric_views_per_agent`: `50`, the Genie Agent data-source limit since SDK 0.2.0 (build-2 request B32, decision D14); the 7 views fit one agent, so the example has no sub-agent router

`samples` is read-only. Metric view `source:` references stay `${source_catalog}.${source_schema}` (bundle variables, `samples` / `tpch` in the `dev` target), and registration writes into the overrides' catalog.

## Layout

| Path | From |
|---|---|
| `sdk_config.json` | the inputs above |
| `PROJECT_MEMORY.md` | `templates/run/PROJECT_MEMORY.md` |
| `ontology-metric-views/` | `templates/ontology-metric-views`, bundle `tpch-ontology-metric-views`; build 1 installs the pinned SDK wheel through the job environment (no vendored folder) |
| `ontology-genie-agents/` | `templates/ontology-genie-agents`, bundle `tpch-ontology-genie-agents`; build 2 added the companion dashboard `dashboards/tpch_supply_chain.lvdash.json` (4 pages, 14 datasets, 7 KPI counters) and its `resources/dashboards.yml` entry, deployed with the agent |
| `ontology-metric-views/relationships/` | the domain relationship file, the single source for UC metric view relationships, dashboard relationships and query-time joins (build 2) |
| `docs/plans/` | run kit: `waves.json`, `INDEX.md`, `README.md`, `plans/` |
| `docs/research/` | domain research and KPI definitions (build-0 session 10a) |
| `docs/semantics/` | glossary term files, 23 terms (session 10a) |
| `docs/context/` | business rules and join criteria from supplemental context; empty here (the example has no supplemental documents) |
| `docs/data_profiles/` | one profile per source table plus `data_model_summary.md` with verified joins (session 10b) |
| `docs/registration/` | metric view registration and smoke / cardinality test results (session 12; build-1 wheel run and DDL identity, session 30), `dry_run.md` (build-2 scratch-schema dry run), `resolved_target.json` |
| `docs/pages/` | `pages_registration.md`: build-0 dry run (session 13), then 23 terms as DRAFT pages in a development domain (build-1 session 31) |
| `docs/deployment/` | Genie Agent deployment and probe results, `agent_validation.md` (session 15); `b13_rebind.md` (build-2 bundle rename bind) |
| `docs/dashboards/` | `dashboard_probe.md`: companion dashboard deploy probe (build 2) |
| `docs/previews/` | build-2 preview probes and suggest-mode outputs: `capabilities.json`, `mv_relationships.md`, `subagents.md`, `pages_publish.md`, `wikis/`, `README.md` and `RECOMMENDATIONS.md` |
| `docs/recommendations/` | `local_mv_backlog.md`: local metric view suggestions from the dashboard (build 2) |
| `docs/tuning/` | build 0: 15-question benchmark, results and tuning plan (session 16). Build 1: `benchmark/` (frozen question set with a holdout split, sessions 32-34), `tuning_plan_*.md`, `iterations/`, `accuracy_history.json` and `tuning_summary.md` (sessions 35-41: tuning split 83.8% -> 94.8%, holdout 83.3% -> 97.6%, converged at iteration 5, no agent instruction changes). Build 2: benchmark v2 versions in `benchmark/` (`sales.yml`, `fulfillment_procurement.yml`, `cross_view.yml`, `followups.yml` chains, `version2_coverage.yml`), `kpi_tile_questions.yml`, `kpi_agreement.md` (7 tiles, 0 mismatches), `query_time_joins.md` and `iterations/07_build2.md` (tuning 93.2%, holdout 91.3%, cross-view 90.5%, chains 3/4; not directly comparable with build 1: 251 vs 233 questions) |
| `docs/evaluation/` | independent report simulation (session 42): `personas.md`, `ground_truth/`, `reports/`, `report_simulation_results.md` (83.75% over 40 turns). Build 2: `build2/report_simulation_results.md` and `build2/reports/` (40/40 = 100.0%; no longer a strict holdout, because build-1 failure themes fed build 2) |
| `docs/sessions/` | the run project's own session summaries; empty here (build-0 wrote its summaries in the SDK's `docs/sessions/`) |

The scaffold creates these folders empty (`.gitkeep`); in this example the build-0, build-1 and build-2 sessions above filled them. Session 14 also wrote `docs/domain_manifest.yml`.

## Reproduce

From the SDK root, either run the `notebooks/init_ontology_project` notebook with the TPC-H defaults and `target_dir` set to this folder, or:

```bash
PYTHONPATH=src python -m genie_ontology_modeled_knowledge_sdk.scaffold --config examples/tpch/sdk_config.json --target examples/tpch --project-name tpch
```

The scaffold never overwrites existing files (unless `--force`) and never touches `.databricks/`, so re-running it writes 0 files.

## Bundle names

The bundles are named `tpch-ontology-metric-views` and `tpch-ontology-genie-agents` (build-2 request [B13](../../docs/plans/build-2/REQUESTS.md#b13-project-specific-bundle-names-for-the-tpc-h-example)). Until build 2 they used the generic template names `ontology-metric-views` / `ontology-genie-agents`, so a project scaffolded from an older template shared TPC-H's deployment state. The bundle name sets `workspace.root_path` and the state, so the renamed bundles start with empty state: before their first deploy, bind the existing registration job, schema and Genie space with the [B13 bind runbook](../../docs/runbooks/b13_tpch_bundle_rename.md), and check that `bundle plan -t dev` shows 0 creates and 0 deletes. `tests/test_examples.py` fails on any example bundle whose name does not start with its example folder name.

## Overrides files (owner, gitignored)

Both bundles read workspace-specific values from gitignored files. Never commit them:

* `ontology-metric-views/.databricks/bundle/dev/variable-overrides.json`: `catalog`, `warehouse_id`
* `ontology-genie-agents/.databricks/bundle/dev/variable-overrides.json`: `catalog`, `schema` (the dev-prefixed metric view schema), `warehouse_id`; optional `agent_permissions` and the dashboard keys (`dashboard_data_access`, `dashboard_permissions`, `dashboard_run_as`)

## Validate

```bash
cd examples/tpch/ontology-metric-views && databricks bundle validate --strict --target dev
cd ../ontology-genie-agents
PYTHONPATH=../../../src python -m genie_ontology_modeled_knowledge_sdk.geniespace render agents .rendered --params ../docs/registration/resolved_target.json
PYTHONPATH=../../../src python -m genie_ontology_modeled_knowledge_sdk.dashboard render dashboards --params ../docs/registration/resolved_target.json
databricks bundle validate --strict --target dev
```

The agents bundle needs the render steps first (see its README): the CLI does not interpolate `${...}` inside `genie_spaces` space files or the dashboard file.
