# Project Memory — bakehouse2

This is the living memory for the Genie Ontology run of domain `bakehouse_retail_sales`. Every build session reads it (it is listed in `docs/plans/waves.json` `context_files`). Keep it generic: specific IDs (runs, jobs, Genie spaces, page ids) belong in `docs/sessions/` and the `docs/*/..._results.md` files, not here.

## Purpose

This project stands up modeled knowledge for `bakehouse_retail_sales`. It takes Unity Catalog source tables plus supplemental business context and produces parameterized metric views, then UC Pages, curated Genie Agents and an initial tuning pass. The work is driven by the Genie Ontology Modeled Knowledge SDK run kit and executed by genie-build-waves.

## Status

* Phase: **build run 1 in progress (2026-12-19).** Waves 0-3 passed on SDK 0.2.0; wave 4 stopped on an SDK dashboard defect, fixed in SDK 0.2.1; run 1 continues from wave 4 on 0.2.1 (`docs/sessions/2026-12-19_owner-sdk-0.2.1.md`). Waves 4-10 passed; wave 11 stopped on the `mv_first` gate check. SDK 0.2.2 fixes follow-up chain scoring (chains scored 0 through iteration 4), so the project moved to 0.2.2 (`docs/sessions/2026-12-20_owner-sdk-0.2.2.md`). Owner setup: Scaffold committed, genie-build-waves instance deployed, setup passed with 0 manifest errors. Run 1 uses every preview `off`; run 2 repeats with previews on. Details and IDs: `docs/sessions/2026-12-19_owner-setup-run-1.md`.
* Pages go to this project's own Discover domain (`sdk_config.json` `pages_domain_id`), so page titles need no project prefix.
* Bundle target: `dev`. Build branch: `genie-build-bakehouse2`. SDK: `0.2.2` (`sdk_config.json` `sdk_distribution`; scaffolded with 0.2.0, moved to 0.2.1 on 2026-12-19 and to 0.2.2 on 2026-12-20).
* History: see `docs/sessions/INDEX.md`.

## Layout

| Path | Contents |
|---|---|
| `sdk_config.json` | Run inputs (source tables, target catalog/schema, domain context). Owner-edited |
| `ontology-metric-views/` | Bundle 1: metric view YAML + `register_metric_views` forEach job |
| `ontology-genie-agents/` | Bundle 2: `.geniespace.json` agents via the `genie_spaces` resource |
| `docs/plans/` | Run manifest `waves.json`, `INDEX.md`, `plans/` |
| `docs/research/`, `docs/semantics/`, `docs/context/`, `docs/data_profiles/` | Discovery outputs (wave 1) |
| `docs/registration/`, `docs/pages/`, `docs/deployment/`, `docs/tuning/` | Runtime results (waves 3-13); `docs/registration/resolved_target.json` feeds agent rendering |
| `docs/evaluation/` | Independent report simulation (wave 14) |
| `docs/previews/` | Preview capabilities (`capabilities.json`), suggest-mode notes, `wikis/`, `RECOMMENDATIONS.md` and `README.md` (session 19) |
| `docs/recommendations/` | `local_mv_backlog.md`: local metric views to promote into the UC metric view YAML |
| `docs/sessions/` | Session summaries + INDEX |

## Owner prerequisites (before the build)

* `ontology-metric-views/.databricks/bundle/dev/variable-overrides.json` and `ontology-genie-agents/.databricks/bundle/dev/variable-overrides.json` hold the workspace values (see each bundle README). They are gitignored. Sessions never print, edit or commit them.
* Read access to every source table and volume. The `inputs_report` session (wave `0`) checks this.
* Wheel mode: the SDK wheel `0.2.2` in the SDK `sdk_wheels` volume, `sdk_volume_path` in the metric-views overrides, and `READ VOLUME` for the run-as principals (wave `3` `manual_prereqs`).
* `sdk_config.json` `pages_domain_id` (an existing Discover domain), or the Pages session runs the dry run only (wave `4` `manual_prereqs`).
* SDK skills published to Unity Catalog before the build starts, recorded in `sdk_config.json` `skills`; setup's `skill_load` check passes.
* The scaffolded files are committed and pushed on `genie-build-bakehouse2` by the owner before the first build (B40; setup's `scaffold_committed` check).
* Every deploy runs `setup_project.deploy_guard` on `bundle plan -o json` first; a non-empty result stops the deploy.

## Conventions

* Feature branches only; never commit to `main`. Sessions never run Git.
* No workspace-specific identifiers in committed files. Metric view YAML uses `${source_catalog}`, `${source_schema}`, `${target_catalog}`, `${target_schema}`. Agent files are tokenized.
* Tune metric views (comments, synonyms, measures) before adding Genie Agent instructions.
* Notebook paths in bundle YAML must match the extension on disk. Run `bundle validate --strict` after YAML edits.

## Decisions

| # | Topic | Decision |
|---|---|---|
| 1 | Agent split | One agent unless there are more than `max_metric_views_per_agent` views; otherwise split by subdomain |
| 2 | Domains/subdomains | Proposed in `docs/research/05_domain_subdomain_proposal.md`. Creating them is opt-in |
| 3 | Re-runs | Full regeneration (idempotent) |

## Preview features

Written by session 19 (run 557758343291315) on 2026-12-20. Downgrades (none) and owner actions are in `docs/previews/RECOMMENDATIONS.md`.

* `mv_relationships`: requested off, effective off (2026-12-20)
* `query_time_joins`: requested off, effective off (2026-12-20)
* `wikis`: requested off, effective off (2026-12-20)
* `pages_publish`: requested off, effective off (2026-12-20)
* `domain_creation`: requested off, effective off (2026-12-20)
* `subagents_mode`: requested off, effective off (2026-12-20)
* `local_mv_mode`: requested suggest, effective suggest (2026-12-20)

## Findings

(Add findings here as the run progresses.)

## SDK

Scaffolded with Genie Ontology Modeled Knowledge SDK `0.2.0` (`sdk_config.json` `sdk_distribution`: `wheel`). Build sessions install or vendor this version. After an SDK upgrade, re-run the scaffold with `force` (it merges `sdk_config.json`) and update this line.

## SDK skills

Published in Unity Catalog schema `hls_fde_dev.dev_matthew_giglia_ontology_sdk` (recorded by scaffold_project from `sdk_config.json` `skills`). Load each skill by its Unity Catalog id; if it is not in the session's skill list, read `skills/<folder>/SKILL.md` from the SDK checkout instead (workspace-folder fallback).
