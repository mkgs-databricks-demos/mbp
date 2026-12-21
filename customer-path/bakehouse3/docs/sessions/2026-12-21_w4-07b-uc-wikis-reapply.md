# Session 07b (wave 4): UC Wikis (re-apply)

Date: 2026-12-21. Job 570254609566374, run 457528214461507, task w4_session, continuation 0. Branch genie-build-bakehouse3 (confirmed with the Repos API, head ec0313fad0e7). Mode edit (allow_execute). Status: pass.

## Skill sources

* Runner: the UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` did not load, so this session used the workspace fallback `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md`.
* SDK wheel 0.2.3 came from `sdk_wheels/releases/0.2.3`. pip cannot read the FUSE volume path directly (`Errno 126 Required key not available`), so the wheel was copied to `/tmp` first and installed from there.

## Why this run

Session 06 re-registered all 3 metric views in this build run (`CREATE OR REPLACE VIEW`). That drops a metric view's wiki, so the wikis had to be applied again. The dry run confirmed it: 3 `would_create`.

## Authorizations used

* `workspace.write` on UC wikis of the bakehouse_retail_sales metric views (apply mode only). Used for one dry run, one live upsert and one idempotency rerun. Nothing was published (`publish=False`).

## What was done

1. Mode: requested `apply`, probe `enabled`, so the effective mode is `apply`. `wikis_mode(cfg, capabilities)` again returns `suggest` when given the whole file and `apply` when given `capabilities["probes"]`. The probes value was used because it matches `capabilities.json` `modes.wikis` = `apply`.
2. Loaded 4 profiles, 3 metric views and 24 glossary terms. `draft_wikis` produced 7 drafts, byte-identical to the committed `docs/previews/wikis/*.md`, so `write_drafts` was not needed and no draft file changed.
3. `lint_drafts`: 0 findings.
4. `upsert_wikis` (catalog/schema from `docs/registration/resolved_target.json`): dry run 3 would_create and 0 changes. Live run 3 created DRAFT. The 4 `samples.bakehouse.*` tables were skipped (no MANAGE).
5. Second live run: 0 changes (3 unchanged).
6. Independent check: `GET /api/2.0/knowledge/tables/<full_name>/page` returns state DRAFT for all 3 views.
7. Updated `docs/wikis/wikis_results.md` for this run.

## Checks

| Check | Result | Detail |
| --- | --- | --- |
| drafts_complete | pass | 7 drafts = 4 source tables + 3 registered metric views |
| lint | pass | 0 findings |
| upsert_live | pass | 3 created DRAFT, 4 skipped (no MANAGE on samples) |
| upsert_idempotent | pass | second run 0 changes |
| no_publish | pass | publish=False; REST GET shows DRAFT |

## Files modified

* docs/wikis/wikis_results.md

## Assets changed

* UC wikis (DRAFT) on hls_fde_dev.dev_matthew_giglia_bakehouse3_ontology.mv_bakehouse_retail_sales_{customer_activity,sales,supplier_coverage}

## Requests

* Owner (normal): grant MANAGE on the samples.bakehouse source tables if source table wikis are wanted. This is usually not possible on the shared samples catalog, so accepting the skip is expected.
* Owner (normal): approve publishing if the 3 DRAFT wikis should be published.
* Later tuning sessions: any re-registration drops the metric view wikis again. Re-apply them from `docs/previews/wikis/`.
