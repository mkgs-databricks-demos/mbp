# Session 19: Preview Recommendations

## Scope
Consolidate every preview output of `bakehouse_retail_sales` (`docs/previews/`) into `docs/previews/RECOMMENDATIONS.md` and `docs/previews/README.md`, raise one owner request per item a human must act on, complete `docs/recommendations/local_mv_backlog.md`, and write the `## Preview features` section of `PROJECT_MEMORY.md` (B27). Files only: no deploys, no preview writes (no relationship DDL, page publish, wiki upsert, domain creation or sub-agent attach), and this session creates no local metric view.

## Context
* Skill: none required (uses the SDK library and the files below).
* No deploy (B7): this session never runs `bundle deploy`, so `setup_project.deploy_guard` does not apply.
* Modes (D4): preview features are `mv_relationships`, `query_time_joins`, `wikis`, `pages_publish`, `domain_creation` and `subagents_mode`, each `off | suggest | apply` (default `suggest`); `local_mv_mode` is `off | suggest | apply_extend` and is not probe-gated (D7). `regulated_domain: true` forces `subagents_mode` off, and `local_mv_mode` off unless it is set explicitly. In `apply`, a failed probe drops the feature to `suggest` with a warning and a normal-priority owner request; a downgrade is never a session or gate failure.
* Requested vs effective mode: `genie_ontology_modeled_knowledge_sdk.config.resolve_modes(cfg, capabilities)` over `sdk_config.json` and the probes in `docs/previews/capabilities.json` (written by `previews.check_previews` before the build): `features.<name>` has `mode` (effective), `requested`, `source`, `probe`, `detail`, `warning`. Use this result; do not re-probe.
* Inputs (read-only): `sdk_config.json`, `docs/previews/capabilities.json`, `docs/inputs_report.md`, every other file under `docs/previews/` (for example `bi_import.md`, `pages_publish.md`, `wikis/`, `query_time_joins.md`, `subagents.md`, `local_metric_views.md`), `docs/dashboards/*_semantic_model.md`, `docs/pages/domain_proposal.md`, the deployed dashboard file `ontology-genie-agents/dashboards/bakehouse_retail_sales.lvdash.json`, `docs/deployment/deployment_results.md`, and the `requests` of earlier status files when the prompt gives their folder (otherwise the session summaries in `docs/sessions/`).
* Local metric views (D7): in `apply_extend`, session 08b's `dashboard.write_local_mv_notes` wrote one backlog row per local metric view in the dashboard file (datasets named `local_<name>`, display name `<name> (local, extends <base>)`, measures prefixed `dash_`). In `suggest`, the candidates are only in `docs/previews/local_metric_views.md`. The backlog columns are those of the run kit template `recommendations/local_mv_backlog.md`: local metric view, base UC metric view, local fields, local measures, why dashboard-only, promotion target in the UC metric view YAML, owner request.
* Owner requests use `{from: "19", to: "owner", path, change, why, priority: "normal"}`; normal-priority owner requests never block.

## Tasks
1. Resolve the modes with `resolve_modes`. For every preview feature and `local_mv_mode`, record the requested mode, the effective mode, the probe status and detail, and the preview file that holds its output (or "none").
2. Local metric view backlog: list every local metric view in the dashboard file. Create `docs/recommendations/local_mv_backlog.md` from the run kit template when it does not exist. Keep one row per local metric view (keep the rows 08b wrote; add missing ones) and fill "Why dashboard-only" (for example a ratio of two existing measures used by one tile) and "Promotion target" (`ontology-metric-views/metric_views/<domain>/<file>.yml`, the measure or dimension to add). Then add a `## Suggest candidates` row for each candidate in `docs/previews/local_metric_views.md`. Each row (both tables) gets one owner request to promote it into the UC metric view YAML, or to keep it dashboard-only.
3. Write `docs/previews/RECOMMENDATIONS.md`:
   * `## Feature modes`: one row per feature (requested, effective, probe status, detail, preview file).
   * `## Downgraded features`: every feature whose requested mode was `apply` and whose effective mode is `suggest`, with the probe result and what to enable (the preview, the grant, DBR 19+ or a SQL warehouse, then re-run with `mode: apply`). Write `none` when there is none.
   * `## Owner actions`: one numbered item per human action from the preview files and earlier requests (publish DRAFT pages, attach sub-agents by hand, grant CAN VIEW on cross-domain agents, create a proposed domain, import a BI file, fix a wiki lint finding, promote a local metric view). Each item names its source file and its owner request.
   * `## Local metric views`: count of backlog rows and suggest candidates, with a link to the backlog.
4. Write `docs/previews/README.md`: one line per file in `docs/previews/` (what wrote it, what it holds), plus a link to `RECOMMENDATIONS.md`.
5. Raise the owner requests in your status file `requests`: one per owner action, one per downgraded feature (with the probe result and what to enable), one per backlog row and suggest candidate.
6. In `PROJECT_MEMORY.md`, replace only the body of the `## Preview features` section: one line per feature with its requested and effective mode and the date, and a pointer to `docs/previews/RECOMMENDATIONS.md`. Edit nothing else in the file.

## Acceptance Criteria
- [ ] `preview_report` check: `docs/previews/RECOMMENDATIONS.md` and `docs/previews/README.md` exist; RECOMMENDATIONS.md lists every downgraded feature with its requested mode, effective mode and probe result. A downgrade is never a failure.
- [ ] Every local metric view in the deployed dashboard file has a row in `docs/recommendations/local_mv_backlog.md` (the check fails on a local metric view with no row); every row has a promotion target and an owner request.
- [ ] Every owner action and every downgraded feature has one owner request in the status file.
- [ ] This session created no local metric view and changed no preview resource.
- [ ] `PROJECT_MEMORY.md` has a `## Preview features` section with every feature's effective mode; no other section changed.

## Owned Paths
- `docs/previews/RECOMMENDATIONS.md`
- `docs/previews/README.md`
- `docs/recommendations/local_mv_backlog.md`
- `PROJECT_MEMORY.md` (the `## Preview features` section only)

## Dependencies
- Every earlier session that writes under `docs/previews/` (for example 03 `bi_import.md`, 07 `pages_publish.md`, 07b `wikis/`, 08b `local_metric_views.md` and the backlog, 08c and 20 `subagents.md`), session 09 (the deployed dashboard) and the tuning sessions (`query_time_joins.md`). Runs after the last tuning session.
