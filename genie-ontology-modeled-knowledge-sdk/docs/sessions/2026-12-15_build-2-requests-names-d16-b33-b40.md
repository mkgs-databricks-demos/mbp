# 2026-12-15: Build-2 requests: confirmed names, D16, B33-B40

Owner session (Genie Code), no build run. Branch `mg-genie-ontology-build-2-plan` (fast-forwarded to `main` at `bd12c05`, after PRs #24 and #25).

## Problems

* Five build-2 names were still proposed (open item 2): `regulated_domain`, `bi_import_dirs`, `dashboard_publish` / `dashboard_run_as` / `dashboard_data_access`, `<domain>_router_agent`, `subagents.cross_domain_agents`.
* `subagents.cross_domain_agents` would add a second new config block, splitting sub-agent settings between `features.previews.subagents_mode` and `subagents.*`, while `sdk_config.json` keeps inputs flat at the top level (`pages_domain_id` input, `pages_publish` mode).
* Genie Agents differ per bundle target (space id, `[dev <user>]` title, folder, possibly workspace), and bundle resource references do not work across bundles, so the cross-domain router had no rule for finding its subagents per target.
* Open rows of the build-0 and build-1 observations had no build-2 request.

## Changes

* Names confirmed; `cross_domain_agents` is a top-level `sdk_config.json` array (`29d4b35`).
* Decision D16: logical agent references resolved per target (`958f8ae`, `0ce61ed`). See REQUESTS.md D16 and L200-M.
* Requests B33-B40 added with sequencing (steps 1, 2c, 3, 5):
  * B33 repo hygiene (build-1 obs 1, 24; plan index signature)
  * B34 a fresh scaffold validates before curation (obs 8, 21; build-0 obs 27)
  * B35 registration dry run in a scratch schema (obs 16; build-0 obs 20; `scratch_*` cleanup)
  * B36 score evaluation runs on result rows, eval timeout from question count (obs 28, 29; build-0 obs 31)
  * B37 report-driven dimension coverage and measure naming (obs 30-32, 34, 35)
  * B38 multi-turn benchmark questions (obs 33)
  * B39 benchmark defect review and re-baseline (owner items; a consumer project build)
  * B40 scaffold and Pages gaps from a consumer project build (forced re-scaffold drops `sdk_config.json` keys; untracked scaffold fails wave 0; Pages "Data usage" does not name metric views)

## Decisions

* All five names as proposed, except the cross-domain list: top-level `cross_domain_agents` (owner).
* D16 as recommended, including: a domain not deployed in the target is skipped with a warning and an owner request (owner).
* Build-0 observations 1-31 and the earlier notes were planned into build-1 sessions 19-25 and 30; only obs 4, 20, 27 and 31 still appear open (through build-1 rows 15, 16, 8/21 and 28). Build-1 row 15 (`values_from_eda`) stays an owner choice, not a request.
* Not requests: build-1 rows 10, 11, 14, 22, 23, 26 (workarounds documented and holding); `run_plan.md` redaction and the dev `sdk_consumer_group` grant stay owner items.

## Root cause of a commit mistake

`958f8ae` was committed without a file list and swept in workspace side effects of running the guided notebook in the SDK folder (`pyproject.toml` `[tool.databricks.environment]`, `uv.lock`, the start-session notebook; the same side effect as B4 item 4). `0ce61ed` removes them from Git; they stay uncommitted in the working tree. Commits in this folder name their files.

## Files modified

* `docs/plans/build-2/REQUESTS.md`
* `docs/design/L200-M-genie-subagent-router.md`
* `docs/research/aibi-dashboards.md`
* `docs/sessions/INDEX.md`, this file
