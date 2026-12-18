# Run Plan Index — {{project_name}} ({{domain_name}})

## Overview

This is a genie-build-waves manifest that runs the Genie Ontology Modeled Knowledge SDK pipeline for one domain. It goes from Unity Catalog source tables plus supplemental business context to parameterized metric views with relationships, then UC Pages, wikis, curated Genie Agents with a companion dashboard and sub-agent routers, exhaustive MV-first tuning until accuracy flattens, an independent report simulation, a preview recommendations report and an optional cross-domain router.

* Manifest: [waves.json](waves.json) (`hybrid` workflow, branch `{{branch}}`, bundle target `{{bundle_target}}`, SDK `{{sdk_version}}`, waves `0`..`4`, `4b`, `5`..`16`). Wave ids are append-only: a new session takes a letter suffix (07b, 08b, 08c, 10a-10c), a new wave between existing ones takes a letter suffix (`4b`), and other new waves take ids after `14` (`15`, `16`). Waves run in manifest order; existing ids never change.
* Plans: [plans/](plans/).
* `build_root` = this project's root (the folder with `sdk_config.json`). The build branch is the manifest's top-level `branch` (also the job parameter).
* Approvals: `authorization_policy.monitor_may_authorize` covers `jobs.run_now`, `bundle.deploy`, `volume.write` and `workspace.write` on each session's `owned_assets`. Every deploying session names its project bundle in an explicit `bundle.deploy` authorization, and every session that runs `register_metric_views` has `jobs.run_now`. Session 05 has a `sql.ddl` authorization for its `scratch_{{project_name}}_*` dry-run views only.
* Deploy guard (B7): every deploying session (06, 09, 11-17, 20) writes the `bundle plan --target {{bundle_target}} -o json` output before each deploy and stops with `status: blocked` when `setup_project.deploy_guard(plan, project_resources)` returns a problem (a delete, recreate or rename of a resource the project did not create).
* Skills: sessions load each SDK skill by its Unity Catalog id from `sdk_config.json` `skills`, falling back to `skills/<folder>/SKILL.md` in the SDK checkout. Sessions never run Git; the wave integrator is the only committer.
* Workspace-specific values (catalog, warehouse, groups, ids) never go in committed files. The bundles read them from gitignored `.databricks/bundle/<target>/variable-overrides.json` files written by the owner.

## Wave Map

| Wave | Name | Sessions (parallel) | Mode | Deploys |
|---|---|---|---|---|
| `0` | Inputs check | [01](plans/01_inputs_check.md) | edit + allow_execute | no |
| `1` | Discovery | [02](plans/02_domain_research.md) research, [03](plans/03_supplemental_context.md) context, [04](plans/04_deep_eda.md) EDA | edit + allow_execute | no |
| `2` | Metric view synthesis | [05](plans/05_metric_view_synthesis.md) | edit + allow_execute | no |
| `3` | Registration | [06](plans/06_metric_view_registration.md) | edit + allow_execute + allow_deploy | `ontology-metric-views` |
| `4` | UC Pages + agent curation (concurrency 4) | [07](plans/07_uc_pages.md) pages, [07b](plans/07b_wikis.md) wikis, [08](plans/08_agent_curation.md) curation, [08b](plans/08b_dashboard_curation.md) companion dashboard | edit + allow_execute | no |
| `4b` | Sub-agent router curation | [08c](plans/08c_router_curation.md) (reads session 08's agent plans) | edit + allow_execute | no |
| `5` | Agent + dashboard deployment | [09](plans/09_agent_deployment.md) (agents, router and dashboard in one deploy, D1) | edit + allow_execute + allow_deploy | `ontology-genie-agents` |
| `6` | Benchmark authoring | [10a, 10b, 10c](plans/10_benchmark_authoring.md) view group A, view group B, cross-view + follow-ups + routing | edit + allow_execute | no |
| `7` | Benchmark baseline | [11](plans/11_benchmark_baseline.md) | edit + allow_execute + allow_deploy | `ontology-genie-agents` |
| `8`-`10` | Tuning iterations 1-3 (mandatory) | [12, 13, 14](plans/12_tuning_iteration.md) | edit + allow_execute + allow_deploy | both |
| `11`-`13` | Tuning iterations 4-6 (conditional; converged -> pass without change; asymptote gate on `13`) | [15, 16, 17](plans/12_tuning_iteration.md) | edit + allow_execute + allow_deploy | both |
| `14` | Independent report simulation | [18](plans/13_report_simulation.md) | edit + allow_execute | no |
| `15` | Preview recommendations | [19](plans/19_preview_recommendations.md) | edit + allow_execute | no |
| `16` | Cross-domain router | [20](plans/20_cross_domain_router.md) (after the domain agents deploy, D16) | edit + allow_execute + allow_deploy | `ontology-genie-agents` |

Waves run one after another, and sessions within a wave run in parallel. Each deploying wave has a single session (the single-writer rule).

## Preview Features

Each per-feature session resolves its mode first (from `sdk_config.json` `features` and the preview probes in `docs/previews/capabilities.json`). `off` is a no-op pass with a one-line note; `suggest` writes a `docs/previews/` file and an owner request; `apply` makes the change after an enabled probe. A failed probe drops `apply` to `suggest`, which session 19 lists; a downgrade is never a gate failure.

| Feature | Tier | Session (wave) | Mode setting | Suggest output | Gate check |
|---|---|---|---|---|---|
| UC metric view relationships | Beta | 05 writes, 06 applies (`2`, `3`) | `mv_relationships` | `docs/previews/mv_relationships.md` | `relationships` |
| Registration dry run | GA | 05 (`2`) | `sql.ddl` authorization (skipped without it) | `docs/registration/dry_run.md` | `mv_dry_run` |
| Pages publish | Beta | 07 (`4`) | `pages_publish` | `docs/previews/pages_publish.md` | `pages_data_usage` |
| UC wikis | Beta | 07b (`4`) | `wikis` | `docs/previews/wikis/` | - |
| Companion dashboard | GA | 08b (`4`), 09 (`5`) | `companion_dashboard.enabled`, `local_mv_mode` | `docs/previews/local_metric_views.md` | `dashboard_file`, `dashboard_probe`, `kpi_agreement` |
| Sub-agent routers | Beta | 08c (`4b`), 09 (`5`), 10c (`6`) | `subagents_mode` (off when `regulated_domain`) | `docs/previews/subagents.md` | `router_plan`, `subagent_grants`, `routing_benchmark` |
| Cross-domain router | Beta | 20 (`16`) | `cross_domain_agents`, `subagents_mode` | `docs/previews/subagents.md` | `router_plan`, `subagent_grants` |
| Recommendations | - | 19 (`15`) | always runs | `docs/previews/RECOMMENDATIONS.md` | `preview_report` |

## Ownership

| Session | Owned paths | Skill |
|---|---|---|
| 01 | `docs/inputs_report.md` | — |
| 02 | `docs/research/**`, `docs/semantics/**` | `ontology-domain-research` |
| 03 | `docs/context/**` | `ontology-context-extraction` |
| 04 | `docs/data_profiles/**` | `ontology-deep-eda` |
| 05 | `ontology-metric-views/metric_views/**`, `ontology-metric-views/relationships/**`, `docs/context/bi_import/seed_review.md`, `docs/registration/dry_run.md` | `ontology-mv-synthesis` |
| 06 | `docs/registration/**`, `ontology-metric-views/relationships/rendered/**`, `docs/previews/mv_relationships.md` | — |
| 07 | `docs/pages/**`, `docs/previews/pages_publish.md` | (platform `discover-pages`) |
| 07b | `docs/previews/wikis/**`, `docs/wikis/**` | — |
| 08 | `ontology-genie-agents/agents/**`, `ontology-genie-agents/resources/**`, `docs/domain_manifest.yml` | `ontology-agent-curation` |
| 08b | `ontology-genie-agents/dashboards/**`, `docs/previews/local_metric_views.md`, `docs/recommendations/local_mv_backlog.md` | `ontology-dashboard` |
| 08c | `ontology-genie-agents/agents/*_router_agent.geniespace.json`, `ontology-genie-agents/resources/genie_agents.yml`, `docs/previews/subagents.md` | `ontology-agent-curation` (section 6) |
| 09 | `docs/deployment/**` | — |
| 10a / 10b / 10c | `docs/tuning/benchmark/{group_a,group_b,cross_view}.yml` + `_notes.md`; 10c also `followups.yml`, `routing.yml` + notes | `ontology-tuning` |
| 11 | `docs/tuning/**`, `ontology-genie-agents/agents/**` | `ontology-tuning` |
| 12-17 | `docs/tuning/**`, `docs/semantics/**`, `docs/pages/**`, `ontology-metric-views/metric_views/**`, `ontology-genie-agents/agents/**` | `ontology-tuning` |
| 18 | `docs/evaluation/**` | — |
| 19 | `docs/previews/RECOMMENDATIONS.md`, `docs/previews/README.md`, `docs/recommendations/local_mv_backlog.md`, `PROJECT_MEMORY.md` (Preview features section) | — |
| 20 | `ontology-genie-agents/agents/cross_domain_router_agent.geniespace.json`, `ontology-genie-agents/resources/genie_agents.yml`, `ontology-genie-agents/.rendered/cross_domain_agents.*.json`, `docs/previews/subagents.md` | `ontology-agent-curation` (section 6) |

Owned paths are disjoint within each wave. Tuning sessions take over files from 02, 05, 07 and 08, which ran in earlier waves; 08c runs in wave `4b` because its router files sit under session 08's paths and it reads 08's agent plans.

## Contracts

| Artifact | Producer | Consumers | Shape |
|---|---|---|---|
| `docs/inputs_report.md` | 01 | all | sections Config, Source tables, Supplemental inputs, Access problems, Date |
| `docs/semantics/<term>.md` | 02 | 05, 07, 10 | front matter `term`, `synonyms`, `domain`, `subdomain`, `related_terms`, `sources`; body Definition / Business context / Data usage |
| `docs/context/glossary_candidates/*.md` | 03 | 07 | same as semantics |
| `docs/data_profiles/data_model_summary.md` | 04 | 05, 08 | join table `left`, `right`, `keys`, `verified_cardinality`, `orphan_rate`, `query_used` |
| `ontology-metric-views/metric_views/manifest.json` | 05 (10) | 06, 08 | `[{name, yaml_path, domain, subdomain}]` sorted by `name` |
| `docs/registration/registration_results.md` | 06 | 07, 08 | run id + state, per-view registered, smoke / cardinality results |
| `ontology-genie-agents/agents/*.geniespace.json` | 08 (10) | 09 | tokenized `${target_catalog}.${target_schema}.<view>` |
| `docs/deployment/deployment_results.md` | 09 | 10 | per agent: resource key, space id, probe result |
| `docs/registration/resolved_target.json` | 06 | 09, 11-17 | `{catalog, schema, warehouse_id}` from `bundle summary`; input to `geniespace render --params ... --check` |
| `docs/tuning/benchmark/*.yml` | 10a-10c | 11-17 | `[{id, question, expected_sql, tags}]` |
| `docs/tuning/accuracy_history.json` | 11-17 | 12-17 | baseline + one entry per iteration, tuning and holdout accuracy |
| `docs/tuning/tuning_plan_0N.md` | 11-16 | next iteration | failed tuning-split questions with category and ladder step; suspected defects tagged `benchmark_defect` |
| `ontology-metric-views/relationships/<domain>.yml` | 05 | 06, 08b | relationship file validated by `relationships validate` |
| `docs/registration/dry_run.md` | 05 | wave `2` gate, 06 | per view: scratch name, pass / error; or skipped without `sql.ddl` |
| `ontology-genie-agents/dashboards/<domain>.lvdash.json` | 08b | 09, 10c, 18 | one tokenized dashboard, datasets from every subdomain |
| `docs/previews/subagents.md` | 08c, 20 | 09, 10c, 19 | router plan, subagent guidance, manual attach checklist |
| `docs/previews/*.md` | 06, 07, 07b, 08b, 08c, 20 | 19 | suggest-mode previews and owner requests |
| `docs/previews/RECOMMENDATIONS.md` | 19 | owner | every suggestion as an owner request; downgraded features with probe results |

SDK modules: `config` (01), `mv_yaml` + `manifest` + `relationships` + `dry_run` (05, 06, 12-17), `pages` (07), `wikis` (07b), `geniespace` (08, 09, 11), `dashboard` (08b, 09), `subagents` (08c, 09, 20), `benchmark` (10-18), `setup_project.deploy_guard` (every deploying session). Projects use the installed SDK wheel `{{sdk_version}}` (registration wave `manual_prereqs` `P-wheel`); only a project scaffolded with vendor=True loads the vendored copy through `load_sdk()`.

## Required checks

| Wave | Check | Evidence |
|---|---|---|
| `2` | `mv_dry_run` | every view passes the scratch-schema registration dry run (or it is recorded as skipped); no `scratch_{{project_name}}_*` view remains |
| `3` | `registration_job` | the `register_metric_views` run is SUCCESS, after the build run started |
| `3` | `mv_smoke` | every view registered; smoke and cardinality tasks SUCCESS; installed wheel imported |
| `3` | `resolved_target` | `docs/registration/resolved_target.json` written |
| `3` | `relationships` | apply: constraints in `INFORMATION_SCHEMA.TABLE_CONSTRAINTS`; suggest: rendered SQL exists and validates |
| `4` | `pages_data_usage` | every term over a registered view's tables names that view in Data usage |
| `4` | `dashboard_file` | one dashboard file, datasets from every subdomain, 0 validate errors, every dataset EXPLAINs |
| `4b` | `router_plan` | router file validates with one data source, `check_router` clean, `subagents.md` written; or skip note |
| `5` | `agent_probe` | every agent answered with a SUCCEEDED query attachment |
| `5` | `dashboard_probe`, `subagent_grants` | dashboard deployed with the agents, every dataset SUCCEEDED; CAN VIEW on every subagent for the router's principals |
| `6` | `benchmark_coverage`, `expected_sql_runs` | 100-498 questions, >= 12 per view, every measure/dimension, >= 25% cross-view; every expected_sql SUCCEEDED |
| `6` | `routing_benchmark`, `kpi_agreement` | routing questions pass `routing_coverage` (with a router); one `tile:<widget>` question per KPI tile (with a dashboard) |
| `7` | `baseline_results`, `tuning_plan_01` | baseline entry after the build started; plan cites no holdout question |
| `8`-`12` | `iteration_0N`, `mv_first`, `benchmark_frozen` (+ `next_plan` on `8`-`10`) | plan applied or converged; agent changes have exhaustion records; `frozen_changes` is empty |
| `13` | `iteration_06`, `asymptote`, `tuning_summary`, `mv_first`, `benchmark_frozen` | `benchmark.asymptote` reached with >= 3 fix iterations |
| `14` | `report_simulation`, `ground_truth`, `kpi_agreement` | 4-5 reports graded against pre-registered ground truth; KPI agreement section with a dashboard |
| `15` | `preview_report` | every suggestion maps to an owner request; downgrades listed; every local metric view has a backlog row |
| `16` | `router_plan`, `subagent_grants` | cross-domain router validates and deploys after the domain agents; or skip note |

Accuracy targets (tuning, report simulation 80%) are recorded, not gated. Wave `4` has a `manual_prereqs` entry for `sdk_config.json` `pages_domain_id`; without it session 07 ends `pass` with "publishing deferred". Live page upserts pass `domain_id` and `status=DRAFT`; pages are published only when `pages_publish` resolves to `apply`. Wave `8` has the owner request point `P-benchmark-review` (B39): the owner accepts benchmark corrections into a new `benchmark_version`, or records no change; tuning sessions never edit a frozen question.

Waves `2`-`3` list only `ontology-metric-views` in `validate_bundles` (the agents bundle has no agent files yet); waves `4`, `4b`, `5`, `7`-`13` and `16` list both project bundles, so the integrator runs `bundle validate --strict` on each.

## Dependency Graph

```
0  [01]
    |
1  [02] [03] [04]
      \  |  /
2      [05]
        |
3      [06]  (deploy + run metric views bundle, relationships)
       /  \
4   [07] [07b] [08] [08b]  (pages, wikis, agents, dashboard)
            |
4b         [08c]  (sub-agent router)
            |
5          [09]  (deploy agents + router + dashboard)
            |
6     [10a] [10b] [10c]  (benchmark authoring)
          \   |   /
7          [11]  (baseline, deploy agents)
            |
8-10   [12]->[13]->[14]  (mandatory iterations)
            |
11-13  [15]->[16]->[17]  (conditional iterations, asymptote gate)
            |
14         [18]  (independent report simulation)
            |
15         [19]  (preview recommendations)
            |
16         [20]  (cross-domain router, deploy agents bundle)
```
