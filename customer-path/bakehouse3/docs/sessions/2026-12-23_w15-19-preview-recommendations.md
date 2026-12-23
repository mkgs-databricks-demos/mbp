# Session 19 — wave 15: Preview Recommendations (2026-12-23)

* **Session:** 19, wave 15, build run 780404945425020 (job 570254609566374, task `w15_session`), continuation 0
* **Plan:** `docs/plans/plans/19_preview_recommendations.md` (mode: edit, allow_execute: true)
* **Branch:** `genie-build-bakehouse3` (wave 15 sync: head f99218ba8732, up to date)
* **Status:** pass

## Summary

Consolidated the preview feature outputs into `docs/previews/RECOMMENDATIONS.md` and `docs/previews/README.md`, created `docs/recommendations/local_mv_backlog.md` from the run kit template, and replaced the body of `## Preview features` in `PROJECT_MEMORY.md`. Read-only on the workspace: no local metric view, no UC object, no deploy, no preview resource changed.

The UC runner skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` did not load (not found); the workspace fallback `/Workspace/Users/matthew.giglia@databricks.com/mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md` was followed.

## What was done

1. **Modes:** `config.resolve_modes(sdk_config.json, capabilities.json["probes"])` with SDK 0.2.3 (wheel from `/Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/releases/0.2.3/`). No re-probe. Result matches `capabilities.json` `modes`. One downgrade: `domain_creation` (apply → suggest, probe unknown). Passing the whole capabilities object instead of `probes` reports every probe `unknown`; noted in RECOMMENDATIONS.md.
2. **Local metric views:** the dashboard file has 6 datasets, none `local_*` (string `local_` absent). `docs/previews/local_metric_views.md` does not exist. Backlog has 0 rows and 0 suggest candidates.
3. **Read-only state checks:** both metric view relationships are present in `information_schema.table_constraints`. `GET /api/2.0/knowledge/tables/<view>/page` returns 404 for all 3 metric views: the wikis created in run 457528214461507 were dropped by the tuning re-registrations (`CREATE OR REPLACE VIEW`). Raised as owner action 2.
4. **Owner actions (5) and requests (6):** R1 domain_creation downgrade; R2 domain/subdomain decision; R3 re-apply metric view wikis; R4 publish approval for wikis; R5 source-table wiki MANAGE or accept skip; R6 curator certification of the 24 published pages.

## Decisions

* Session 17's tuning owner requests (owner_acceptance.md, Customer Gender coverage) are referenced in RECOMMENDATIONS.md but not re-raised.
* No `docs/tuning/**` file was read or written.

## Files changed

| File | Change |
| --- | --- |
| `docs/previews/RECOMMENDATIONS.md` | created |
| `docs/previews/README.md` | created |
| `docs/recommendations/local_mv_backlog.md` | created |
| `PROJECT_MEMORY.md` | `## Preview features` body only |
| `docs/sessions/2026-12-23_w15-19-preview-recommendations.md` | this summary |

## Checks

| Check | Result | Detail |
| --- | --- | --- |
| preview_report | pass | README and RECOMMENDATIONS name all 7 entries of docs/previews; 4 required sections present; downgrade listed with requested/effective/probe; every owner action maps to R1-R6; 0 local MVs = 0 backlog rows; PROJECT_MEMORY has Preview features lines |
