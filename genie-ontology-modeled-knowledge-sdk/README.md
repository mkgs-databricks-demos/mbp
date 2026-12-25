# genie-ontology-modeled-knowledge-sdk

A developer toolkit that automates the end-to-end standup of modeled knowledge for Genie Ontology — from raw Unity Catalog assets and supplemental business context through to registered metric views, UC Pages, curated Genie Agents, and an initial tuning plan.

Codifies the Rapid Ontology Standup methodology into a repeatable, metadata-driven pipeline orchestrated by [genie-build-waves](../genie-build-waves/README.md) Lakeflow Jobs and deployed as Declarative Automation Bundles.

**Status: build 2 in its last wave** (wave 2-19, documentation; the build verdict is recorded in [docs/sessions/INDEX.md](docs/sessions/INDEX.md)). The SDK is at `0.2.5` ([CHANGELOG.md](CHANGELOG.md); `0.2.0` is the build-2 release, [release record](docs/distribution/release_0.2.0.md)). Build 2 hardened the release and setup path (versioned `releases/<version>/` wheels, wheel and skill checks, deploy guard) and added the modeled knowledge feature set behind `off | suggest | apply` flags: UC metric view relationships, a companion AI/BI dashboard, UC wikis, the Pages publish flag, sub-agent routers, a BI import seed, a registration dry run, multi-turn benchmark chains, cross-view and routing questions, and KPI agreement between dashboard and Genie. TPC-H on benchmark v2 (251 questions): tuning 93.2%, holdout 91.3%, report simulation 40/40 = 100.0%. Two customer-path child builds on `samples.bakehouse` passed on 0.2.x ([run report](docs/customer-path/run_report_0.2.0.md)). Gaps for build 3: [build-2 observations](docs/build-2-observations.md) and the proposed [build-3 requests](docs/plans/build-3/REQUESTS.md). History: [build-0](docs/build-0-observations.md) and [build-1](docs/build-1-observations.md) observations, [build-1](docs/plans/build-1/REQUESTS.md) and [build-2](docs/plans/build-2/REQUESTS.md) requests.

## Quickstart

1. Read the [usage guide](docs/usage.md) (prerequisites, overrides files, running a build).
2. Install the SDK wheel (see [Getting the SDK](#getting-the-sdk)) and run the guided `notebooks/init_ontology_project` notebook on serverless: fill the widgets, fix any `check_prereqs` / `validate_config` / `check_access` problem, then set `target_dir` and scaffold your project. Run it from a copy, not inside the SDK Git folder ([usage guide](docs/usage.md)).
3. Write the two gitignored `variable-overrides.json` files, render the agent files and run `databricks bundle validate --strict` on both bundles.
4. Deploy a genie-build-waves instance for the project with the [run kit](templates/run/README.md) manifest and start the build.
5. Compare your outputs with the [TPC-H example](examples/tpch/README.md).

Local checks from the SDK root:

```bash
pip install pyyaml jsonschema pytest
python -m pytest -q
PYTHONPATH=src python -m genie_ontology_modeled_knowledge_sdk.mv_yaml validate <project>/ontology-metric-views/metric_views
```

## Getting the SDK

The SDK is a pure-Python wheel, `genie_ontology_modeled_knowledge_sdk-<version>-py3-none-any.whl` (version in `pyproject.toml`, history in [CHANGELOG.md](CHANGELOG.md)). Three ways to use it:

| Way | When | How |
|---|---|---|
| **Wheel (default)** | Every project | The SDK bundle at this folder's root builds the wheel on `bundle deploy` and uploads it to its `sdk_wheels` volume; the `sdk_release` job keeps each version under `releases/<version>/` ([docs/distribution/README.md](docs/distribution/README.md), [release checklist](docs/distribution/wheel_publish.md#release-checklist)). Project bundles install it through a job environment (`sdk_volume_path`, `sdk_wheel_subpath`, `sdk_version`, `sdk_wheel` in `templates/ontology-metric-views`). Notebooks: `%pip install --upgrade databricks-sdk <wheel path>` then `dbutils.library.restartPython()` |
| **Vendored (opt-in)** | Workspaces without package egress or that cannot read the volume | `scaffold_project(..., vendor=True)` / `gos-scaffold --vendor` copies the import closure of the SDK modules the project notebooks use into `ontology-metric-views/src/genie_ontology_modeled_knowledge_sdk_vendored/` with a `VENDORED_VERSION` file |
| **Editable (SDK development)** | Working on the SDK itself | `pip install -e ".[dev]"` from this folder |

Console scripts installed with the wheel: `gos-check-config`, `gos-validate-mv`, `gos-mv-dry-run`, `gos-build-manifest`, `gos-render-agents`, `gos-render-dashboards`, `gos-scaffold`, `gos-resolve-target`, `gos-benchmark`. `python -m genie_ontology_modeled_knowledge_sdk.<module>` keeps working.

## Layout

| Path | Contents |
|---|---|
| `src/genie_ontology_modeled_knowledge_sdk/` | Python library (see Library) and `schemas/sdk_config.schema.json` |
| `tests/` | pytest suite with fixtures for every module, the templates and the run kit |
| `skills/` | seven Genie Code skills, one per pipeline stage plus the companion dashboard |
| `templates/` | `ontology-metric-views` (DAB 1), `ontology-genie-agents` (DAB 2), `run` (run kit) |
| `notebooks/` | `setup_sdk`, `init_ontology_project` (init and scaffold) and `publish_skills` notebooks |
| `examples/tpch/` | dogfood project on `samples.tpch` (builds 0-2) |
| `docs/` | design, research, plans, sessions, reviews, diagrams, pitch |
| `Genie Code Start Session - DO NOT EDIT.ipynb` | Genie Code start-session notebook for this project (do not edit) |

Package layout and module contracts: [docs/design/sdk-layout.md](docs/design/sdk-layout.md). Packaging: [pyproject.toml](pyproject.toml).

## Library

| Module | Purpose |
|---|---|
| [config.py](src/genie_ontology_modeled_knowledge_sdk/config.py) | `sdk_config.json` input contract: load, `validate_config`, `check_access` |
| [mv_yaml.py](src/genie_ontology_modeled_knowledge_sdk/mv_yaml.py) | metric view YAML: load, token substitution, rules MV001-MV007, `render_ddl`, `validate` CLI |
| [manifest.py](src/genie_ontology_modeled_knowledge_sdk/manifest.py) | `manifest.json` for the forEach registration job |
| [geniespace.py](src/genie_ontology_modeled_knowledge_sdk/geniespace.py) | Genie Agent planning (split at `min(max_metric_views_per_agent, 50)`, the agent data-source limit), `build_space`, `validate_space`, domain manifest, `render` CLI |
| [pages.py](src/genie_ontology_modeled_knowledge_sdk/pages.py) | glossary parsing, `write_terms`, domain-scoped UC Pages upsert (draft by default, dry run first) |
| [benchmark.py](src/genie_ontology_modeled_knowledge_sdk/benchmark.py) | benchmark folders, coverage, holdout split, Genie evaluation runs, scoring, accuracy history and asymptote stop rule |
| [targets.py](src/genie_ontology_modeled_knowledge_sdk/targets.py) | resolved deploy target (`catalog`, `schema`, `warehouse_id`) from `bundle summary` |
| [setup_project.py](src/genie_ontology_modeled_knowledge_sdk/setup_project.py) | guided setup: prerequisite checks, overrides and vars files |
| [skills_publish.py](src/genie_ontology_modeled_knowledge_sdk/skills_publish.py) | publish `skills/` to Unity Catalog |
| [scaffold.py](src/genie_ontology_modeled_knowledge_sdk/scaffold.py) | `scaffold_project` and CLI: copies templates and the run kit into a project (vendored modules only with `vendor=True`) |
| [release.py](src/genie_ontology_modeled_knowledge_sdk/release.py) | release checks: wheel content against `src/`, published skill hashes, version-bump and verdict rules (B1, B2, B14, B16) |
| [previews.py](src/genie_ontology_modeled_knowledge_sdk/previews.py) | preview probes (`check_previews`, `capabilities.json`) and `preflight_subagents` (B17, B18, B32) |
| [relationships.py](src/genie_ontology_modeled_knowledge_sdk/relationships.py) | relationship model from EDA, UC metric view relationships (Beta), dashboard relationships, query-time joins (B19, B23, B24) |
| [dashboard.py](src/genie_ontology_modeled_knowledge_sdk/dashboard.py) | companion AI/BI dashboard build, validate, render and bundle resource (`gos-render-dashboards`, B20-B22) |
| [wikis.py](src/genie_ontology_modeled_knowledge_sdk/wikis.py) | UC wikis (Beta) for metric views (B25) |
| [subagents.py](src/genie_ontology_modeled_knowledge_sdk/subagents.py) | sub-agent router planning, platform limits and cross-domain id resolution (B32) |
| [bi_seed.py](src/genie_ontology_modeled_knowledge_sdk/bi_seed.py) | native BI import as a synthesis seed (B31) |
| [dry_run.py](src/genie_ontology_modeled_knowledge_sdk/dry_run.py) | registration dry run in a scratch schema (`gos-mv-dry-run`, B35) |

## Skills

| Skill | Stage |
|---|---|
| [ontology-domain-research](skills/ontology-domain-research/SKILL.md) | web research, KPI definitions, glossary, domain/subdomain proposal |
| [ontology-context-extraction](skills/ontology-context-extraction/SKILL.md) | supplemental files and dashboard exports |
| [ontology-deep-eda](skills/ontology-deep-eda/SKILL.md) | table profiles, grains, verified join cardinalities |
| [ontology-mv-synthesis](skills/ontology-mv-synthesis/SKILL.md) | parameterized metric view YAML and materialization blocks |
| [ontology-agent-curation](skills/ontology-agent-curation/SKILL.md) | `.geniespace.json` agents, sample questions, example SQL |
| [ontology-tuning](skills/ontology-tuning/SKILL.md) | benchmark (chains, cross-view, routing), metric-view-first tuning plan |
| [ontology-dashboard](skills/ontology-dashboard/SKILL.md) | companion AI/BI dashboard over the metric views (run kit session 08b) |

`notebooks/publish_skills` publishes the skills to Unity Catalog with a `VERSION` file; sessions load them by Unity Catalog id (B11) or fall back to the workspace folder ([docs/skills/README.md](docs/skills/README.md)). A skill published while a job task runs is not visible to that task ([build-1 observations](docs/build-1-observations.md) row 22). Overlap with platform skills and precedence: [skills/README.md](skills/README.md).

## Templates

| Template | Contents |
|---|---|
| [ontology-metric-views](templates/ontology-metric-views/README.md) | DAB 1: schema resource, `register_metric_views` job (manifest, forEach registration, smoke and cardinality tests) |
| [ontology-genie-agents](templates/ontology-genie-agents/README.md) | DAB 2: `genie_spaces` resources (`engine: direct`), tokenized agent files rendered into gitignored `.rendered/`, companion dashboard and sub-agent routers |

## Run kit

[templates/run](templates/run/README.md) is a genie-build-waves manifest ([waves.json](templates/run/waves.json)) with waves `0`..`4`, `4b`, `5`..`16`: inputs check, discovery, synthesis (with dry run and relationships), registration, Pages, wikis, agent and dashboard curation, router curation, deployment, benchmark authoring, baseline, up to six tuning iterations, report simulation, preview recommendations and an optional cross-domain router. The scaffold copies it into `docs/plans/` of each project. Sub-agent routers: [usage guide](docs/usage.md#sub-agent-routers). Wave map and contracts: [run kit INDEX](templates/run/INDEX.md).

## TPC-H example

[examples/tpch](examples/tpch/README.md) was scaffolded by the SDK, filled by build-0 waves 0-4 to 0-9 and refreshed by build 1 (wheel-installed registration, draft UC Pages, exhaustive tuning, report simulation) and build 2 (relationships, companion dashboard, benchmark v2, report simulation):

| Output | Result |
|---|---|
| [Domain/subdomain proposal](examples/tpch/docs/research/05_domain_subdomain_proposal.md) | `tpch_supply_chain`: sales, fulfillment, procurement; 23 glossary terms |
| [Data model summary](examples/tpch/docs/data_profiles/data_model_summary.md) | 8 table profiles, 10 verified many-to-one joins |
| [Registration results](examples/tpch/docs/registration/registration_results.md) | 7 metric views registered, smoke and cardinality pass |
| [Pages registration](examples/tpch/docs/pages/pages_registration.md) | 23 glossary terms as DRAFT pages in a development domain (build 1) |
| [Agent validation](examples/tpch/docs/deployment/agent_validation.md) | 1 Genie Agent, 3/3 probes succeeded |
| [Benchmark results](examples/tpch/docs/tuning/benchmark_results.md) | build 0: 15 questions, 93.3% baseline accuracy |
| [Tuning summary](examples/tpch/docs/tuning/tuning_summary.md) | build 1: tuning split 83.8% -> 94.8%, holdout 83.3% -> 97.6%, converged after 5 iterations, MV-first |
| [Report simulation](examples/tpch/docs/evaluation/report_simulation_results.md) | build 1: 4 personas, 40 turns, 83.75% |
| [Dashboard probe](examples/tpch/docs/dashboards/dashboard_probe.md) | build 2: companion dashboard, 4 pages, 7 KPI tiles; [KPI agreement](examples/tpch/docs/tuning/kpi_agreement.md) 0 mismatches |
| [Build-2 tuning iteration](examples/tpch/docs/tuning/iterations/07_build2.md) | benchmark v2, 251 questions: tuning 93.2%, holdout 91.3%, cross-view 90.5%, chains 3/4 |
| [Build-2 report simulation](examples/tpch/docs/evaluation/build2/report_simulation_results.md) | 4 personas, 40 turns, 100.0% |
| [Preview recommendations](examples/tpch/docs/previews/RECOMMENDATIONS.md) | preview probes and the suggest-mode outputs of build 2 |

The older hand-written examples (`examples/dab1_metric_views/`, `examples/dab2_genie_agents/`, `examples/metric_views/`, `examples/agents/`) are kept as history; the templates replace them.

## Documents

| Document | Description |
|---|---|
| [L100 — System Architecture](docs/design/L100-genie-ontology-modeled-knowledge-sdk.md) | System-level overview, input contract, two-DAB architecture, 10 Genie Build Waves, resolved design decisions |
| [L200-A — Input Validation & Repo Scaffolding](docs/design/L200-A-input-validation.md) | Wave 0: input contract, branch creation, folder structure |
| [L200-B — Domain Research Engine](docs/design/L200-B-domain-research.md) | Wave 1: web search orchestration, research document generation |
| [L200-C — Supplemental Context Parser](docs/design/L200-C-supplemental-context.md) | Wave 2: file parsing, dashboard extraction, semantic capture |
| [L200-D — Deep Exploratory Data Analyzer](docs/design/L200-D-deep-eda.md) | Wave 3: table profiling, relationship detection, quality assessment |
| [L200-E — Metric View Synthesizer](docs/design/L200-E-metric-view-synthesizer.md) | Wave 4: context synthesis, YAML generation, materialization auto-detect |
| [L200-F — Metric View & Pages Registration](docs/design/L200-F-registration-pipeline.md) | Waves 5 + 5.5: forEach MV workflow, Genie Code Pages task, DAB 1 |
| [L200-G — Genie Agent Curator](docs/design/L200-G-genie-agent-curator.md) | Waves 6–7: agent organization, `.geniespace.json` generation, DAB 2 |
| [L200-H — Tuning Engine](docs/design/L200-H-tuning-engine.md) | Wave 8: benchmark generation, tuning plan, iterative improvement |
| [L200-I — Companion Dashboard](docs/design/L200-I-companion-dashboard.md) | One AI/BI dashboard per domain over the metric views (B20-B22) |
| [L200-J — Relationships & Query-Time Joins](docs/design/L200-J-relationships-and-query-time-joins.md) | Relationship file as the single source of truth (B19, B23, B24) |
| [L200-K — UC Wikis](docs/design/L200-K-uc-wikis.md) | Metric view wikis (Beta, B25) |
| [L200-L — Preview Gating & Recommendations](docs/design/L200-L-preview-gating-and-recommendations.md) | `off` / `suggest` / `apply` flags, preview probes, recommendations wave (B17, B18, B27) |
| [L200-M — Genie Sub-Agent Router](docs/design/L200-M-genie-subagent-router.md) | Domain and cross-domain routers, 50-source agent limit (B32) |

Feature tiers (diagram [06](docs/diagrams/mermaid/06_feature_tiers_and_flags.md)): the core pipeline (metric views, Pages, agents, tuning), the companion dashboard and the registration dry run are GA paths. UC metric view relationships, wikis, the Pages publish flag and sub-agent routers are Beta and run behind a mode from `sdk_config.json` `features`: `off` does nothing, `suggest` writes a `docs/previews/` file and an owner request, and `apply` changes the workspace only after an enabled preview probe. A failed probe drops `apply` to `suggest`; `regulated_domain: true` turns routers off.

## Research

| Document | Description |
|---|---|
| [Metric View CI/CD Best Practices](docs/research/metric-view-cicd-best-practices.md) | YAML-as-contract, `CREATE OR REPLACE VIEW`, parameterization, testing levels |
| [Genie Agent API & DAB Deployment](docs/research/genie-agent-api-deployment.md) | Management API, `serialized_space`, native DAB `genie_spaces` resource |
| [Semantic Metadata Strategy](docs/research/semantic-metadata-strategy.md) | When and how to add comments, synonyms, display_names, formats |

## Semantics

| Document | Description |
|---|---|
| [SDK Glossary](docs/semantics/sdk-glossary.md) | Terms and definitions used throughout the SDK design |

## Pitch

| Document | Description |
|---|---|
| [SDK Overview (HTML)](docs/pitch/genie-ontology-modeled-knowledge-sdk-overview.html) | Customer-facing standalone HTML presentation — Databricks branded, 4 sections (Overview, How It Works, What You Get, Why It Matters) |

## Diagrams

| Diagram | Description |
|---|---|
| [01 — SDK Architecture Overview](docs/diagrams/mermaid/01_sdk_architecture_overview.md) | High-level system architecture |
| [02 — Genie Build Waves Sequence](docs/diagrams/mermaid/02_genie_build_waves_sequence.md) | Wave execution flow |
| [03 — Two-DAB Deployment Model](docs/diagrams/mermaid/03_two_dab_deployment.md) | DAB 1 + DAB 2 deployment architecture |
| [04 — forEach Registration Flow](docs/diagrams/mermaid/04_foreach_registration_flow.md) | Metric view forEach task detail |
| [05 — CI/CD Promotion Path](docs/diagrams/mermaid/05_cicd_promotion_path.md) | Dev → Tst → UAT → Prd promotion |
| [06 — Feature Tiers and Flags](docs/diagrams/mermaid/06_feature_tiers_and_flags.md) | GA and Beta features, `off` / `suggest` / `apply` resolution |
| [07 — Relationship Source of Truth](docs/diagrams/mermaid/07_relationship_source_of_truth.md) | One relationship file feeding UC relationships, dashboard and query-time joins |

## Plans

Build-0 built the SDK, then dogfooded it on `samples.tpch` (`examples/tpch/`). See the [build-0 plan index](docs/plans/INDEX.md) for the wave map, contracts and dependency graph. Waves 0-0 to 0-10 passed their gates; wave 0-10 is this documentation pass. Wave 0-7 failed its gate at first, because the UC Pages session (13) was blocked on the missing Discover domain, and passed after the owner deferred publishing to build 1 (see [build-1 request R3 item 3](docs/plans/build-1/REQUESTS.md#r3-fix-the-run-kit)).

| Wave | Sessions | Delivers |
|---|---|---|
| 0-0 | [01](docs/plans/build-0/01_sdk_foundation.md) | Package skeleton, input contract (`config.py`), pytest scaffold |
| 0-1 | [02](docs/plans/build-0/02_mv_yaml_library.md), [03](docs/plans/build-0/03_geniespace_builder.md), [04](docs/plans/build-0/04_pages_and_benchmark.md), [05a](docs/plans/build-0/05a_discovery_skills.md), [05b](docs/plans/build-0/05b_synthesis_skills.md) | MV YAML library, Genie Agent builder, Pages + benchmark helpers, six pipeline skills |
| 0-2 | [06](docs/plans/build-0/06_mv_bundle_template.md), [07](docs/plans/build-0/07_agent_bundle_template.md), [08](docs/plans/build-0/08_run_kit.md) | Two bundle templates, pipeline-run kit |
| 0-3 | [09](docs/plans/build-0/09_init_and_tpch_scaffold.md) | Init notebook + scaffold, TPC-H project |
| 0-4 | [10a](docs/plans/build-0/10a_tpch_domain_research.md), [10b](docs/plans/build-0/10b_tpch_deep_eda.md) | TPC-H research, glossary, data profiles |
| 0-5 | [11](docs/plans/build-0/11_tpch_mv_synthesis.md) | TPC-H metric view YAMLs |
| 0-6 | [12](docs/plans/build-0/12_tpch_mv_registration.md) | Registered TPC-H metric views (dev) |
| 0-7 | [13](docs/plans/build-0/13_tpch_uc_pages.md), [14](docs/plans/build-0/14_tpch_agent_curation.md) | UC Pages, Genie Agent config |
| 0-8 | [15](docs/plans/build-0/15_tpch_agent_deployment.md) | Deployed TPC-H Genie Agent (dev) |
| 0-9 | [16](docs/plans/build-0/16_tpch_tuning.md) | Benchmark + MV-first tuning |
| 0-10 | [17](docs/plans/build-0/17_build0_docs.md) | Docs and build-0 observations |

Builds 1 and 2 appended their waves to the same manifest: build 1 waves 1-0 to 1-17 ([build-1 plan index](docs/plans/build-1/INDEX.md)) and build 2 waves 2-0 to 2-19, sessions 46-83 ([build-2 plan index](docs/plans/build-2/INDEX.md)).

Manifest: [docs/plans/waves.json](docs/plans/waves.json). The original pipeline-run plans (Waves 0-8 of the L100 design) are kept as reference in [docs/design/l300-pipeline/](docs/design/l300-pipeline/README.md); the run kit was built from them.

| Next | Document |
|---|---|
| Build-0 wrap-up (verdict, owner decisions, open items) | [docs/sessions/2026-11-25_build-0-wrap-up.md](docs/sessions/2026-11-25_build-0-wrap-up.md) |
| Build-0 code review | [docs/reviews/2026-11-25_build-0-sdk-review.md](docs/reviews/2026-11-25_build-0-sdk-review.md) |
| Build-1 requests (R1-R9, owner-accepted) | [docs/plans/build-1/REQUESTS.md](docs/plans/build-1/REQUESTS.md) |
| Build-0 observations (skill gaps, template fixes) | [docs/build-0-observations.md](docs/build-0-observations.md) |
| Build-1 plan index (waves 1-0 to 1-17) | [docs/plans/build-1/INDEX.md](docs/plans/build-1/INDEX.md) |
| Build-1 observations (skill gaps, template fixes, platform limits) | [docs/build-1-observations.md](docs/build-1-observations.md) |
| Customer-path run report | [docs/customer-path/run_report.md](docs/customer-path/run_report.md) |
| Build-2 requests (B1-B41, decisions D1-D16) | [docs/plans/build-2/REQUESTS.md](docs/plans/build-2/REQUESTS.md) |
| Build-2 plan index (waves 2-0 to 2-19) | [docs/plans/build-2/INDEX.md](docs/plans/build-2/INDEX.md) |
| Build-2 observations (skill gaps, template fixes, platform limits) | [docs/build-2-observations.md](docs/build-2-observations.md) |
| Customer-path run report on 0.2.x | [docs/customer-path/run_report_0.2.0.md](docs/customer-path/run_report_0.2.0.md) |
| Build-3 requests (C1-C18, proposed) | [docs/plans/build-3/REQUESTS.md](docs/plans/build-3/REQUESTS.md) |

## Project Memory

[PROJECT_MEMORY.md](PROJECT_MEMORY.md): status, decisions, conventions and open items. Read it before any session.

## Sessions

Session summaries (one per build session, with run and resource ids) are indexed in [docs/sessions/INDEX.md](docs/sessions/INDEX.md), newest first.

## Cross-References

* **[genie-build-waves](../genie-build-waves/README.md)**: the orchestration engine this SDK uses
* **developer-user-isolation-in-uc** (sibling folder in this repository): UC naming convention and zero-hardcoding rule
* **[sdlc-best-practices](../sdlc-best-practices/README.md)**: bundle deployment patterns and CI/CD
