# L100 — Genie Ontology Modeled Knowledge SDK

Matthew Giglia | Databricks Field Engineering
Version: 0.2 | Date: 2026-12-24 | Status: Describes SDK 0.2.x as shipped by build 2 (v0.1-draft 2026-11-24 covered builds 0-1)

## Executive Summary

The **Genie Ontology Modeled Knowledge SDK** is a developer toolkit that automates the end-to-end standup of modeled knowledge for Genie Ontology — from raw Unity Catalog assets and supplemental business context through to registered metric views, UC Pages, curated Genie Agents, and an initial tuning plan. It codifies the **Rapid Ontology Standup** methodology into a repeatable, metadata-driven pipeline orchestrated by **Genie Build Waves** workflows deployed as **Declarative Automation Bundles (DABs)**.

**Core value proposition:** What currently takes an experienced FDE 2–5 days of interactive Genie Code sessions becomes a parameterized, CI/CD-ready pipeline that any SA, FDE, or customer data engineer can execute against their own Unity Catalog assets.

## Inputs & Interface Contract

### Required Inputs

| Input | Type | Description |
|---|---|---|
| `source_catalogs` | `ARRAY<STRING>` | UC catalogs to evaluate |
| `source_schemas` | `ARRAY<STRING>` | UC schemas to evaluate (optional if catalogs provided) |
| `source_tables` | `ARRAY<STRING>` | Specific UC tables, 3-part names (optional if catalogs/schemas provided) |
| `repo_path` | `STRING` | Workspace repo path the developer has access to |
| `target_catalog` | `STRING` | Target catalog for metric view registration |
| `target_schema` | `STRING` | Target schema for metric view registration |
| `domain_context` | `STRING` | Free-text description of the domain/use case being modeled |

### Optional Inputs

| Input | Type | Description |
|---|---|---|
| `supplemental_volume_dirs` | `ARRAY<STRING>` | UC Volume directories with supplemental context |
| `dashboard_inputs` | `ARRAY<STRING>` | Volume paths to PowerBI/Tableau/dashboard exports |
| `source_catalog_for_reads` | `STRING` | Source catalog override for MV YAML `source:` references |
| `source_schema_for_reads` | `STRING` | Source schema override |
| `warehouse_id` | `STRING` | SQL warehouse for registration and deployment |
| `max_metric_views_per_agent` | `INT` | Threshold for agent splitting (default: 50); the split runs at `min(max_metric_views_per_agent, 50)` |
| `features` | `OBJECT` | Feature tiers and modes (see [Feature tiers](#feature-tiers-ga-standard-vs-preview)): `companion_dashboard` (`enabled`, `relationships`, `publish`) and `previews` (`default_mode`, `mv_relationships`, `query_time_joins`, `wikis`, `pages_publish`, `local_mv_mode`, `domain_creation`, `subagents_mode`) |
| `regulated_domain` | `BOOLEAN` | Marks a regulated domain: `subagents_mode` is forced to `off` and `local_mv_mode` defaults to `off` |
| `bi_import_dirs` | `ARRAY<STRING>` | Output folders of the native Power BI / Tableau import, ingested as a Wave 4 seed ([L200-C](L200-C-supplemental-context.md)) |
| `cross_domain_agents` | `ARRAY<OBJECT>` | Logical references (domain, agents bundle, agent key) for the project-level cross-domain router ([L200-M](L200-M-genie-subagent-router.md)) |
| `pages_domain_id` | `STRING` | Discover domain that UC Pages are written to; without it Pages publishing is deferred |

### Zero Hardcoding Rule

Nothing is hardcoded. Metric view YAMLs use parameterized `source:` references so the same YAML deploys to dev, tst, uat, and prd by changing only `target_catalog` and `source_catalog_for_reads`. The catalog is the environment discriminator.

## Feature Tiers: GA Standard vs Preview

Build 2 added the modeled knowledge feature set in two tiers ([REQUESTS B17-B29](../plans/build-2/REQUESTS.md#modeled-knowledge-feature-set-b17-b29)). Gating and recommendations are in [L200-L](L200-L-preview-gating-and-recommendations.md).

> See [Diagram 06 — Feature Tiers and Flags](../diagrams/mermaid/06_feature_tiers_and_flags.md)

| Tier | Features | Setting | Default |
|---|---|---|---|
| GA standard | Companion AI/BI dashboard per domain with dashboard relationships ([L200-I](L200-I-companion-dashboard.md)); local metric views that extend an SDK view (`local_mv_mode`, GA but opt-in) | `features.companion_dashboard.enabled`, `.relationships` | on |
| Preview (Beta / Public Preview) | UC metric view relationships and query-time joins ([L200-J](L200-J-relationships-and-query-time-joins.md)), UC wikis ([L200-K](L200-K-uc-wikis.md)), Pages publishing, domain creation, Genie sub-agent routers ([L200-M](L200-M-genie-subagent-router.md)) | `features.previews.<feature>`: `off \| suggest \| apply` | `suggest` |

* `suggest` writes the exact objects the run would create (SQL, payloads, wiki and Page bodies, router definitions) to `docs/previews/` on the project build branch and records an owner request; nothing is created.
* `apply` creates them only after a per-workspace capability probe (`previews.check_previews`) reports `enabled`. A probe result of `disabled` or `unknown` drops the feature to `suggest` with a warning and an owner request; the build does not fail (decision #10).
* Shipped exceptions: `subagents_mode: apply` always falls back to `suggest`, because no API or bundle path to attach sub-agents was verified (`subagents.ATTACH_PATH_VERIFIED = False`, [B17 C21](../research/platform-pattern-checks.md)); the relationship probe needs scratch DDL (`allow_ddl=True`), so without that approval `mv_relationships` stays `unknown` and resolves to `suggest`.

## Architecture: Two DABs

### DAB 1: Metric View Registration Bundle

Owns the metric view YAML definitions and the forEach workflow that registers them. Build 2 adds the domain relationship file `relationships/<domain>.yml` (with rendered SQL in `relationships/rendered/`) and a `check_mv_relationships` condition task on the job parameter `enable_mv_relationships` (default `false`) that runs `register_relationships` after `register_each_mv` ([L200-J](L200-J-relationships-and-query-time-joins.md)).

> See [Diagram 03 — Two-DAB Deployment Model](../diagrams/mermaid/03_two_dab_deployment.md)
> See [Example DAB 1](../../examples/dab1_metric_views/)

### DAB 2: Genie Agent Bundle

Owns the Genie Agent definitions (`.geniespace.json` files) and deployment. Uses the native DAB `genie_spaces` resource type with `file_path`. Requires `engine: direct`.

Build 2 (decision #8): the same bundle also owns the companion AI/BI dashboard, `resources.dashboards.<domain>` with `file_path` to the rendered `.rendered/<domain>.lvdash.json`, `warehouse_id`, `dataset_catalog` / `dataset_schema`, `embed_credentials` from the per-target `dashboard_data_access` variable and grants from `dashboard_permissions`. Agents, routers and the dashboard deploy together in one wave. A bundle deploy always publishes the dashboard ([B17 C16](../research/platform-pattern-checks.md)).

> See [Example DAB 2](../../examples/dab2_genie_agents/)

## Genie Build Waves

> See [Diagram 01 — SDK Architecture Overview](../diagrams/mermaid/01_sdk_architecture_overview.md)
> See [Diagram 02 — Genie Build Waves Sequence](../diagrams/mermaid/02_genie_build_waves_sequence.md)

### Wave 0: Initialization
- Creates feature branch `ontology-sdk/<domain>-<timestamp>`
- Scaffolds folder structure
- Validates all inputs

### Wave 1: Domain Research
- Web search for semantic definitions, KPIs, industry trends, regulatory context
- Identifies candidate domains, sub-domains, UC Pages
- Output: `docs/research/*.md`

### Wave 2: Supplemental Context Extraction
- Reads supplemental volume directories
- Parses markdown, PDF, DOCX, CSV
- Build 2: Power BI / Tableau files are no longer parsed by the SDK. The native BI import output in `bi_import_dirs` is ingested as a seed (`bi_seed.ingest`, `docs/context/bi_import/seed.yml`); without it the stage writes import instructions to `docs/previews/bi_import.md` (decision #13)
- Output: `docs/context/*.md` + `docs/semantics/*.md`

### Wave 3: Deep Exploratory Data Analysis
- Profiles each source table: structure, integrity, quality, lineage, usage, update cadence, grain, primary/foreign keys, cardinality, volume
- Build 2: relationship candidates (verified keys, cardinality, orphan rate), including BI-seed candidates checked against the data
- Output: `docs/data_profiles/*.md`

### Wave 4: Synthesis & Metric View Candidate Generation
- Synthesizes all context into parameterized metric view YAMLs
- Auto-generates `materialization:` blocks for MVs meeting cost/complexity thresholds
- Build 2: reviews the BI import seed (accept / modify / reject), single-grain rule, `rely` only for EDA-proven unique keys, `one_to_many` views flagged as not eligible for query-time joins, writes `relationships/<domain>.yml`, and runs a scratch-schema registration dry run (`gos-mv-dry-run`, gate check `mv_dry_run`)
- Output: `metric_views/<domain>/*.yml` + `manifest.json` + `relationships/<domain>.yml`

### Wave 5: Metric View Registration
- Executes DAB 1 forEach workflow
- `CREATE OR REPLACE VIEW ... WITH METRICS LANGUAGE YAML`
- Smoke tests + join cardinality tests
- Output: Registered metric views

> See [Diagram 04 — forEach Registration Flow](../diagrams/mermaid/04_foreach_registration_flow.md)

### Wave 5.2: Metric View Relationships (new, Beta)
- Renders `relationships/rendered/<domain>.sql` (`ALTER VIEW ... ADD CONSTRAINT ... RELATIONSHIP`) on every run
- `apply`: the registration job's `register_relationships` task re-applies every relationship of the domain (`DROP CONSTRAINT IF EXISTS` then `ADD`) after each registration, because `CREATE OR REPLACE VIEW` drops or hides them ([B17 C11](../research/platform-pattern-checks.md))
- Gate check `relationships`. See [L200-J](L200-J-relationships-and-query-time-joins.md)

### Wave 5.5: UC Pages Registration
- Formats glossary candidates as UC Pages
- Deploys via Genie Code workflow task (Pages API)
- Build 2: pages stay DRAFT; publishing only through `pages_publish` (decision #12), with title-collision preflight and `values_from_eda` on terms
- Output: Registered UC Pages

### Wave 5.6: UC Wikis (new, Beta)
- Draft wiki bodies for source tables and metric views (`docs/previews/wikis/`), sensitive-data lint, `apply` upserts through the wikis API after every registration ([B17 C14](../research/platform-pattern-checks.md))
- See [L200-K](L200-K-uc-wikis.md)

### Wave 6: Genie Agent Curation
- Determines agent organization: split at `min(max_metric_views_per_agent, 50)` (`geniespace.MAX_DATA_SOURCES = 50`, decision D14, [B17 C18](../research/platform-pattern-checks.md))
- Generates `.geniespace.json` for each agent; `related_agents` pointer instructions stay as the fallback
- Build 2, domain router step: when a domain splits, `<domain>_router_agent` over the subdomain agents (one anchor metric view, since an agent needs a data source, [B17 C19](../research/platform-pattern-checks.md)); `suggest` writes `docs/previews/subagents.md` with a manual attach checklist. Gate check `router_plan`. See [L200-M](L200-M-genie-subagent-router.md)
- Output: `agents/*.geniespace.json`

### Wave 7: Genie Agent Deployment
- Deploys DAB 2 with generated `.geniespace.json` files and the companion dashboard
- Validates agents are accessible; every dashboard dataset executes; CAN VIEW on every subagent for the parent's principals
- Gate checks `agent_probe`, `dashboard_probe`, `subagent_grants`
- Output: Deployed Genie Agents and the published companion dashboard

### Wave 7.5: Companion Dashboard (new, GA)
- Builds `ontology-genie-agents/dashboards/<domain>.lvdash.json` from the registered metric view YAMLs: SQL datasets with `MEASURE()`, KPI counter tiles, bar charts, and dashboard relationships rendered from `relationships/<domain>.yml`
- Curated before Wave 7 and deployed in it. Gate check `dashboard_file`. See [L200-I](L200-I-companion-dashboard.md)

### Wave 8: Tuning Plan & Execution
- Tune metric views first (synonyms, comments, measures)
- Agent instructions only for genuinely ambiguous terms
- Generate and run 10–20 benchmark questions per agent (build 1: the exhaustive MV-first protocol, [tuning-protocol.md](tuning-protocol.md))
- Build 2: cross-view benchmark category, multi-turn chains, query-time-join example SQL, dashboard/Genie KPI agreement (`kpi_agreement`), routing benchmarks on routers (`routing_benchmark`)
- Output: `docs/tuning/tuning_plan.md` + updated YAMLs

### Wave 8.5: Recommendations (new)
- Consolidates `docs/previews/` into `docs/previews/RECOMMENDATIONS.md` and owner requests, plus the local metric view promotion backlog. Gate check `preview_report`. See [L200-L](L200-L-preview-gating-and-recommendations.md)

### Project-level: Cross-domain Router (new, Beta)
- After the per-domain waves: one parent over the domain-level agents named in `cross_domain_agents`, resolved per bundle target (D16). Gate checks `router_plan`, `subagent_grants`. See [L200-M](L200-M-genie-subagent-router.md)

### Run kit wave mapping (build 2)

Design waves map onto the run kit (`templates/run/waves.json`) as follows; run kit ids are append-only.

| Design wave | Run kit wave / session |
|---|---|
| 5.2 MV relationships | 3 / 06 |
| 5.6 Wikis | 4 / 07b |
| 7.5 Companion dashboard | 4 / 08b (deployed in 5 / 09) |
| 6 Domain router | 4b / 08c |
| 8 Cross-view benchmarks | 6 / 10c |
| 8.5 Recommendations | 15 / 19 |
| Cross-domain router | 16 / 20 |

## Resolved Design Decisions

| # | Question | Decision | Rationale |
|---|---|---|---|
| 1 | Pages deployment | Include — full automation | Pages are core to Genie Ontology. Wave 5.5 added. |
| 2 | Domain/Subdomain | Hybrid — generate proposal, opt-in creation | Domain taxonomy is an enterprise governance decision. |
| 3 | Materialization | Include — auto-generate blocks | Wave 3 EDA feeds Wave 4 synthesis. Field deployments have shown material annual compute savings from materializing heavy metric views. |
| 4 | SGT App integration | Defer — separate products | No coupling between codebases. |
| 5 | Observability | Defer — separate concern | Wait for native Genie Agent tracing. |
| 6 | Incremental re-runs | Full regeneration | Idempotent via `CREATE OR REPLACE VIEW`. |
| 7 | Multi-workspace | Single workspace v1 | Parameterized DABs are already portable. |
| 8 | Dashboard bundle and grain (D1, D2) | Companion dashboard in DAB 2, one per domain | Agents and dashboard deploy together; one semantic model per dashboard holds the cross-subdomain relationships. |
| 9 | Relationship source of truth (D3) | One `relationships/<domain>.yml` per domain | Renders to dashboard relationships (GA) and UC `ALTER VIEW` relationships (Beta), so they cannot drift. Never edit rendered output. |
| 10 | Preview default and probe failure (D4) | Default `suggest`; `apply` with a failed probe drops to `suggest` with a warning and owner request | The build never fails on a missing preview. |
| 11 | Dashboard publish and access (D5, D6) | A bundle deploy always publishes; per-target `dashboard_data_access` (`viewer` default) and `dashboard_permissions`; `dashboard_run_as` for promoted targets. The auto-created companion Genie is ignored | B17 C16 showed draft-only is not available through a bundle (D5 revised 2026-12-15). |
| 12 | Local metric views and Pages status (D7, D8) | `local_mv_mode: off \| suggest \| apply_extend` (default `suggest`); Pages stay DRAFT, publish only through `pages_publish` | Genie Agents cannot use local metric views; publishing happens at promotion. |
| 13 | BI inputs (D9) | Native Power BI / Tableau import output as a Wave 4 seed, reviewed under the SDK's rules | Replaces the SDK's own BI extraction; nothing from the import is trusted blindly. |

## CI/CD: Target Portability

> See [Diagram 05 — CI/CD Promotion Path](../diagrams/mermaid/05_cicd_promotion_path.md)

```
dev (personalized schemas) → tst → uat → prd
```

Only `target_catalog`, `source_catalog`, `warehouse_id`, and `workspace.host` change between environments.

## Key Design Decisions

| Decision | Rationale |
|---|---|
| Two DABs, not one | Different deployment lifecycles |
| forEach for MV registration | Adding a MV = adding a YAML file |
| Parameterized YAML | Same YAML deploys to any catalog/schema |
| Tune MVs before agents | Agent instructions are overfitting |
| Genie Build Waves via DABs | `genie_task` works inside `for_each` |
| `CREATE OR REPLACE VIEW` | Idempotent, no outage window |
| Native DAB `genie_spaces` | `file_path` to `.geniespace.json`, `engine: direct` |
| 50 MV threshold, capped at 50 | `max_metric_views_per_agent` (default 50) is capped by the Genie Agent limit of 50 data sources (verified for bundle-created agents, B17 C18); build 2 splits at `min(max_metric_views_per_agent, 50)` (build 1 capped at 30) |
| Relationships first, sub-agents for routing (D13) | A parent agent cannot join across subagents, so cross-subdomain questions rely on relationships; routers only route |
| Web search for research | Ground ontology in real-world business language |

## L200 Decomposition

| L200 | Scope |
|---|---|
| [L200-A](L200-A-input-validation.md) | Wave 0 — Input validation & repo scaffolding |
| [L200-B](L200-B-domain-research.md) | Wave 1 — Domain research engine |
| [L200-C](L200-C-supplemental-context.md) | Wave 2 — Supplemental context parser |
| [L200-D](L200-D-deep-eda.md) | Wave 3 — Deep exploratory data analyzer |
| [L200-E](L200-E-metric-view-synthesizer.md) | Wave 4 — Metric view synthesizer |
| [L200-F](L200-F-registration-pipeline.md) | Waves 5 + 5.5 — Registration pipeline |
| [L200-G](L200-G-genie-agent-curator.md) | Waves 6–7 — Genie Agent curator |
| [L200-H](L200-H-tuning-engine.md) | Wave 8 — Tuning engine |
| [L200-I](L200-I-companion-dashboard.md) | Wave 7.5 — Companion AI/BI dashboard |
| [L200-J](L200-J-relationships-and-query-time-joins.md) | Wave 5.2 — Metric view relationships and query-time joins |
| [L200-K](L200-K-uc-wikis.md) | Wave 5.6 — UC wikis |
| [L200-L](L200-L-preview-gating-and-recommendations.md) | Cross-cutting + Wave 8.5 — Preview gating and recommendations |
| [L200-M](L200-M-genie-subagent-router.md) | Waves 6-8 + project level — Genie sub-agent routers |

## Cross-References

| Asset | Relationship |
|---|---|
| [genie-build-waves](../../../genie-build-waves) | Orchestration engine (in this repo) |
| [developer-user-isolation-in-uc](../../../developer-user-isolation-in-uc) | UC naming convention and zero-hardcoding rule (in this repo) |
| [sdlc-best-practices](../../../sdlc-best-practices) | Bundle deployment patterns and CI/CD (in this repo) |
| Rapid Ontology Standup (external methodology) | The SDK automates its metric view standup and agent standup phases |
| Genie production readiness (external guidance) | Deployed agents should meet its requirements |

Build status: **build-0 complete.** Waves 0-0 to 0-10 of the [build-0 plans](../plans/INDEX.md) passed their gates; wave 0-10 wrote the docs. The SDK library, six skills, both bundle templates, the run kit and the init tool exist, and a dogfood run on `samples.tpch` registered 7 metric views, deployed 1 Genie Agent (3/3 probes) and scored 93.3% on a 15-question baseline benchmark. UC Pages (Wave 5.5) ran as a dry run only, because no Discover domain exists for the example. How to run it: [usage guide](../usage.md). Build-1 input: [build-0 observations](../build-0-observations.md) and the owner-accepted [build-1 requests](../plans/build-1/REQUESTS.md). The original L300 pipeline-run plans stay as reference in [l300-pipeline/](l300-pipeline/README.md).

Build 1 (waves 1-0 to 1-17, [build-1 plans](../plans/build-1/INDEX.md)): CI, a versioned wheel (`0.1.1`, [CHANGELOG](../../CHANGELOG.md)), skills published to Unity Catalog, a guided setup notebook and a fixed run kit. Wave 5.5 now writes DRAFT UC Pages in a development domain (23 TPC-H terms). Wave 8 became the exhaustive MV-first tuning protocol: on TPC-H the tuning split went from 83.8% to 94.8% and the holdout from 83.3% to 97.6% with no agent instruction changes ([tuning summary](../../examples/tpch/docs/tuning/tuning_summary.md)), and an independent report simulation scored 83.75% ([results](../../examples/tpch/docs/evaluation/report_simulation_results.md)). A customer-path child build on `samples.bakehouse` reached a passing verdict ([run report](../customer-path/run_report.md)). Build-2 input: [build-1 observations](../build-1-observations.md) and the proposed [build-2 requests](../plans/build-2/REQUESTS.md).

Build 2 (waves 2-0 to 2-19, [build-2 plans](../plans/build-2/INDEX.md)): release and setup hardening, the [B17 platform checks](../research/platform-pattern-checks.md), and the modeled knowledge feature set above (relationships, companion dashboard, wikis, Pages publishing, sub-agent routers, preview gating), versioned as SDK 0.2.0 in wave 2-17 ([CHANGELOG](../../CHANGELOG.md), [release record](../distribution/release_0.2.0.md); patches 0.2.1-0.2.5 came from the customer path). TPC-H dogfood on benchmark v2 (251 questions): tuning split 93.2% (191/205), holdout 91.3% (42/46), cross-view 90.5% (95/105), 7 of 7 KPI tiles agree with Genie, multi-turn chains 3 of 4 ([session 77](../sessions/2026-12-18_w2-15-77-tpch-evaluation-v2-run2.md)). Every preview feature resolved to `suggest` on TPC-H ([session 73](../sessions/2026-12-18_w2-12-73-tpch-mv-registration-relationships.md)); the companion dashboard was deployed with the agent bundle and published (sessions [74](../sessions/2026-12-18_w2-13-74-tpch-agents-dashboard-deploy.md) and 77).
