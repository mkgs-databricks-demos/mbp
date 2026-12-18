# Session 79 (wave 2-16): TPC-H Preview Recommendations (B27 dogfood)

Run `178094543742064`, branch `mg-genie-ontology-build-2-plan` (checked read-only through the Repos API: Git folder `mbp-genie-ontology-build-2` is on the branch), mode `edit` (no execute, no deploy). Plan: `docs/plans/build-2/79_tpch_preview_recommendations.md`, following run kit plan `templates/run/plans/19_preview_recommendations.md`. Status: **pass**. No Git commands, no deploy, no preview writes, no local metric view created.

## Inputs read (read-only)

* `examples/tpch/sdk_config.json` (`features.previews`: every feature `suggest`).
* `examples/tpch/docs/previews/capabilities.json` (stored `resolve_modes` result from session 73's `check_previews`; not re-probed).
* `docs/previews/`: `mv_relationships.md` (73), `subagents.md` (74), `pages_publish.md` (75), `wikis/README.md` and 7 drafts (76).
* `examples/tpch/docs/tuning/query_time_joins.md` (77), `examples/tpch/docs/dashboards/dashboard_probe.md` (74).
* Session summaries 73, 74, 75, 76 and status file `.build-status/178094543742064/77.json`.
* Not present (so no action): `docs/inputs_report.md`, `docs/pages/domain_proposal.md`, `docs/previews/bi_import.md`, `docs/previews/local_metric_views.md`, `docs/dashboards/*_semantic_model.md`, `docs/deployment/deployment_results.md`.

## Changes

1. `examples/tpch/docs/previews/RECOMMENDATIONS.md` (new): feature modes (7 rows: requested, effective, probe, detail, preview file), downgraded features (`none`: nothing was requested as `apply`), what each feature needs for `apply`, 7 owner actions, local metric view counts, and a link to every file in `docs/previews/`.
2. `examples/tpch/docs/previews/README.md` (new): one line per file in the folder (14 files, writer session and content) plus related outputs outside the folder.
3. `examples/tpch/docs/recommendations/local_mv_backlog.md` (new, from the run kit template): both tables empty with headers. `local_mv_mode` = suggest; the dashboard file has 7 `ds_tpch_supply_chain_*` datasets only; no `local_metric_views.md`.

## Feature modes (from capabilities.json)

| Feature | Requested | Effective | Probe |
|---|---|---|---|
| mv_relationships | suggest | suggest | unknown (DDL probe not run) |
| query_time_joins | suggest | suggest | enabled |
| wikis | suggest | suggest | enabled |
| pages_publish | suggest | suggest | unknown (session 75 MANAGE PAGES probe: enabled) |
| domain_creation | suggest | suggest | unknown |
| subagents_mode | suggest | suggest | disabled |
| local_mv_mode | suggest | suggest | not_required |

## Decisions

* **Manifest over plan 19 (conflict noted):** plan 19 task 6 edits `PROJECT_MEMORY.md` `## Preview features`, but session 79's `owned_paths` do not include `examples/tpch/PROJECT_MEMORY.md` and the runner keeps `PROJECT_MEMORY.md` read-only. Not edited; raised as owner request R79-7 with the suggested body below.
* `pages_publish` probe: `capabilities.json` says `unknown` (no domain id at session 73), session 75's live `probe_manage_pages` said `enabled`. Both are recorded; the effective mode is `suggest` either way.
* `query_time_joins` has no file in `docs/previews/` (session 77 did not own it); the table points to `docs/tuning/query_time_joins.md`.
* Local metric views: checked the deployed dashboard (read-only Lakeview GET) for `local_` / `dash_` strings: none. Combined with `dashboard_probe.md` (7 SDK datasets), the backlog has 0 rows.

## Suggested `## Preview features` body for `examples/tpch/PROJECT_MEMORY.md` (R79-7)

```
* mv_relationships: requested suggest, effective suggest (2026-12-18)
* query_time_joins: requested suggest, effective suggest (2026-12-18)
* wikis: requested suggest, effective suggest (2026-12-18)
* pages_publish: requested suggest, effective suggest (2026-12-18)
* domain_creation: requested suggest, effective suggest (2026-12-18)
* subagents_mode: requested suggest, effective suggest (2026-12-18)
* local_mv_mode: requested suggest, effective suggest (2026-12-18)
* Details and owner actions: docs/previews/RECOMMENDATIONS.md
```

## Checks

| Check | Result |
|---|---|
| `preview_report`: every file in `docs/previews/` referenced from RECOMMENDATIONS.md | pass: re-listed the folder after writing (14 files, recursive); each of the 14 relative paths is linked in the `## Files in docs/previews/` list |
| `local_mv_backlog.md` exists | pass |
| Every local metric view in the dashboard has a backlog row | pass: 0 local metric views (deployed dashboard has no `local_`/`dash_`) |
| Downgraded features listed | pass: `none` (no `apply` request) |
| No preview resource changed / no local MV created | pass: only workspace file writes inside owned paths |

No pytest or bundle validate: no code or YAML changed.

## Owner requests

* R79-1: publish the 23 DRAFT TPC-H pages (`pages_publish.md`).
* R79-2: approve the `check_previews(allow_ddl=True)` probe and pin a wheel with `relationships.py` before `mv_relationships: apply`.
* R79-3: approve scratch DDL for `gos-mv-dry-run` (from session 73).
* R79-4: decide `wikis: apply` (probe enabled, 0 lint findings).
* R79-5: decide `query_time_joins: apply` in a build-3 tuning session.
* R79-6: SDK change to narrow `link_metric_views` (from session 75).
* R79-7: replace the `## Preview features` body of `examples/tpch/PROJECT_MEMORY.md` with the text above.

## Files modified

* `examples/tpch/docs/previews/RECOMMENDATIONS.md` (new)
* `examples/tpch/docs/previews/README.md` (new)
* `examples/tpch/docs/recommendations/local_mv_backlog.md` (new)
