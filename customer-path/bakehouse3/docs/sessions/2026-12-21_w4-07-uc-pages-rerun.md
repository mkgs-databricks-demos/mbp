# Session 07 (wave 4): UC Pages Registration (re-run)

Date: 2026-12-21. Job 570254609566374, run 457528214461507, task w4_session, branch genie-build-bakehouse3 (confirmed via Repos API, head ec0313fad0e7), mode edit (allow_execute). Continuation 0. Status: pass.

## Why a re-run

Session 07 passed in build run 491469137478902. In this build run session 06 re-registered the three metric views in `mv_relationships` apply mode, so the wave 4 gate needs fresh page results for this run. Pages were re-linked and re-upserted idempotently.

## Skill sources

* Runner: the UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` could not be loaded; the workspace fallback `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md` was used.
* SDK wheel 0.2.3 installed from the SDK `sdk_wheels` volume (`releases/0.2.3`).

## Authorization used

"workspace.write on UC Pages for the bakehouse_retail_sales glossary terms in the Discover domain sdk_config.json pages_domain_id (Creating and updating UC Pages through the Pages API is this session's deliverable.)". Used for 3 page body updates in that domain only. No page was created, deleted or certified. No domain was created. No page outside the domain was written.

## What was done

1. Parsed 24 terms from `docs/semantics/`. `docs/context/glossary_candidates/` is absent, so there was no merge.
2. Built the table-to-view map from the 3 manifest views' YAML `source` plus all `joins`, walked recursively, with full names from `docs/registration/resolved_target.json` (`hls_fde_dev.dev_matthew_giglia_bakehouse3_ontology`). `link_metric_views` linked every term to at least 2 views.
3. Dry run with the domain: 0 creates, 3 updates (body), 21 unchanged, 0 errors. Same-title pages in other domains were reported only and never touched. Written to `docs/pages/pages_dry_run.md`.
4. Live upsert (`domain_id` set, `status="DRAFT"`): 3 updated (Approved Supplier, Ingredient, Supplier; these now also link `mv_bakehouse_retail_sales_sales` through its nested supplier join), 21 unchanged, 0 errors. Existing pages kept their PUBLISHED state.
5. Publishing: `config.resolve_modes` gives requested `apply` with probe `unknown` (not probed). The live `previews.probe_manage_pages` returned `enabled` (list pages 200), so `publish_plan('apply')` stayed apply. `apply_publish`: 24 already published, 0 newly published. Warnings: none. Requests: none. `write_publish_preview` rewrote `docs/previews/pages_publish.md`.
6. Updated `docs/pages/pages_results.md` (24 rows with page id, status, subdomain, linked views, error none).

## Checks

| Check | Result | Detail |
| --- | --- | --- |
| branch | pass | genie-build-bakehouse3 |
| dry_run | pass | 24 planned, 0 errors |
| live_upsert | pass | 24 results, 3 updated, 21 unchanged, 0 errors |
| publish | pass | apply after probe enabled; 24 already published; 0 warnings |
| pages_data_usage | pass | GET of all 24 pages: the Data usage `Metric views:` line names every linked view full name |
| page_state | pass | GET of each page: PUBLISHED, domain = pages_domain_id, display_name = term; not certified |
| results_file | pass | pages_results.md has 24 rows, every page id present, no errors |

## Notes

* The plan's D5 note says `apply` is meant for promoted targets. The manifest scope and the owner's `pages_publish: apply` were followed, as in the earlier run. The pages were already published, so nothing new was published.

## Files written

* docs/pages/pages_dry_run.md
* docs/pages/pages_results.md
* docs/previews/pages_publish.md

## Requests

None.
