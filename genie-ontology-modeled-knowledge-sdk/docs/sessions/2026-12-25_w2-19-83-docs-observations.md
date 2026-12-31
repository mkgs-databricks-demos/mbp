# Session 83 (wave 2-19): Build-2 documentation and observations

Run 858914245062436, branch `mg-genie-ontology-build-2-plan`, mode `edit`, continuation 0. Status: **pass** (both required checks pass). The wave gate's leak condition fails on files outside this session's owned paths; see Requests.

## Changes

* `README.md`: status for build 2 / SDK 0.2.5; wheel under `releases/<version>/`; console scripts `gos-mv-dry-run` and `gos-render-dashboards`; seven skills (adds `ontology-dashboard`); agent data-source limit 50; library rows for release, previews, relationships, dashboard, wikis, subagents, bi_seed, dry_run; run kit waves 0..4, 4b, 5..16; TPC-H build-2 results; L200-I..M design docs and a feature tiers paragraph; diagrams 06 and 07; build-3 links (REQUESTS, run report 0.2.0, build-2 observations). Table cells no longer contain `off | suggest | apply` (that pipe split the GFM rows).
* `docs/usage.md`: builds 0-2 and SDK 0.2.x; seven skills; `releases/<version>/` wheel path and release checklist link; limit 50 (`config.AGENT_DATA_SOURCE_LIMIT`); wave table rewritten for waves 4, 4b, 5..16; new section **Sub-agent routers** (when a router is built, suggest vs apply, `ATTACH_PATH_VERIFIED = False`, `subagents.check_router` limits: 50 sub-agents per parent, 5 nesting levels, no agent twice in a chain, no agent from an AI/BI dashboard).
* `skills/README.md`: seven skills with an `ontology-dashboard` row (UC id `ontology_dashboard`, run kit session 08b); tuning row names chains, cross-view and routing; UC id note (published with a `VERSION` file, B14; loaded by id, B11); run order adds wikis, dashboard, routers.
* `examples/tpch/README.md`: build-2 intro and results; `max_metric_views_per_agent` 50 with no warning (B32, D14); layout rows for the relationship file, companion dashboard, `docs/dashboards/`, `docs/previews/`, `docs/recommendations/`, `docs/registration/dry_run.md`, `docs/deployment/b13_rebind.md`, build-2 tuning files and `docs/evaluation/build2/`; dashboard override keys; render steps use `resolved_target.json` and include the dashboard render.
* `docs/build-2-observations.md`: rows 43-103 (61 rows) mined from the session 46-82 summaries; duplicates of rows 1-42 were skipped (session 76 wiki loss, 77 chain tokens, 80 release side effects, 82 BI import and sync.exclude) and cross-referenced where related.
* `docs/build-1-observations.md`: status column only; 25 rows marked `fixed in build 2 (B<n>)` (B1-B7, B11, B32-B38, B41) per the REQUESTS.md Closes column and CHANGELOG 0.2.0; rows 43-44 (B9, B10, genie-build-waves) stay `documented`.
* `docs/build-0-observations.md`: added a `Build-2 status` column; rows 4 (B41), 20 (B35), 27 (B34), 31 (B36) closed per the REQUESTS.md Closes column; the rest `-`.

## Checks

* `link_check`: pass. Every relative link in README.md (137), docs/usage.md (55), skills/README.md (9) and docs/plans/build-2/INDEX.md (3) resolves (workspace `get_status`); `../genie-build-waves` and `../sdlc-best-practices` resolve to sibling folders in the same Git folder. Anchors `#sub-agent-routers`, `#sub-agent-routers-b32` and `#release-checklist` exist. The other edited docs also have no broken links.
* `observations`: pass. 103 unique numbered rows; every skill gap, template fix and platform limit found in the session 46-82 summaries has a row (new, or an existing row it duplicates).
* Leak scan (wave gate condition, informational): the owned files contain no host, home path, dev schema name, domain id or space id. Outside the owned paths, matches were found (see Requests).

## Requests

* Leaks outside owned paths: the dev schema name in `examples/tpch/docs/tuning/benchmark/version2_notes.md`, `followups_notes.md` and `examples/tpch/ontology-metric-views/relationships/rendered/tpch_supply_chain.sql`; a user home path in `docs/customer-path/run_report_0.2.0.md` and `docs/plans/build-3/REQUESTS.md`; a Genie space id in `examples/tpch/docs/evaluation/build2/report_simulation_results.md` and `build2/reports/*.md`. Build-1 tuning and evaluation files also hold 32-hex ids (eval or statement ids, maybe space ids).
* Regenerate the design diagram SVG/HTML renders (observation 103).
* Plan 20 text vs `waves.json` deploy (observation 84).
* Add this summary to `docs/sessions/INDEX.md` (owner or integrator).

## Assumptions

* Rows that CHANGELOG 0.2.0 lists by B-number count as closed by build 2; rows not named in a request's Closes column are left unchanged.
* The serverless `databricks-sdk` floor item (row 43) is new, not row 1 (row 1 is the editor `uv sync` limit).
