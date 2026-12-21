# 2026-12-20: P2-5 Bakehouse3 Owner Setup (Previews On)

## Goal
Owner steps for the second build-2 P2-5 customer-path child, `bakehouse3`: the same `samples.bakehouse` project as `bakehouse2` (kept as the previews-off baseline), with every preview on, SDK `0.2.3`, and the frozen benchmark version 6. Owner decisions (2026-12-20): branch from `main`, `enable_previews=apply` with `subagents_mode=suggest`, frozen v6 benchmark, Devin monitor at level 4 with an escalation-only level-5 shadow.

## Steps and evidence

| # | Step | Result |
|---|---|---|
| 1 | SDK | `0.2.3` released earlier the same day (see [SDK 0.2.3 Benchmark Run-Mode Patch](2026-12-20_sdk-0.2.3-run-mode.md)) |
| 2 | Discover domain | Reused `mkgs_bakehouse` (`domains/03bc5dd2-aefe-4081-acc3-570eb6e6c78b`) |
| 3 | Git folder | `/Workspace/Users/matthew.giglia@databricks.com/mbp-bakehouse3` (repo `159535215548363`), branch `genie-build-bakehouse3` from `main` `bd12c05` |
| 4-7 | Guided notebook | One-time job run `412137422888569` (task `537097069995507`), 0.7 min, widgets as `bakehouse2` except project `bakehouse3`, schema `bakehouse3_ontology`, suffix `-bakehouse3`, SDK `0.2.3`, previews `apply`. 51 files written, `validate_config` 0 errors, `check_access` 0 problems. Prerequisites: `mv_relationships` and `domain_creation` resolve to `suggest` until a probe enables them; `query_time_joins`, `wikis`, `pages_publish` pass `apply` |
| 8 | Benchmark | Frozen v6 copied from `bakehouse2` commit `c22a47b`: `group_a.yml`, `group_b.yml`, `cross_view.yml`, `followups.yml`, `v6_source_sql.json`, `splits.json` (one-time owner-approved `executeCode` copy). sha256 equal to source, source clean in Git; SDK loader: 147 items, version 6, `frozen_changes` `[]`, tuning 114 / holdout 33. Notes files (`*_notes.md`, `routing_notes.md`) not copied |
| 9 | Commit | `60378bd` (59 files: 53 scaffold + 6 benchmark), pushed; `ls-remote` matches |
| 10 | Instance deploy | Owner ran `scripts/deploy_instance.py --target dev --vars .../genie-build-waves-instances/bakehouse3.vars.json` (check-only, then deploy) from the mbp checkout on `mg-genie-ontology-build-2-plan`: first deploy, 5 resources created, pre- and post-deploy checks passed |
| 11 | Setup | Setup run `267290757975626` SUCCESS: setup sync up to date at `60378bd`, 3 framework skills published, 226 build and 3 smoke tasks patched, `monitor_grants` null (existing grants). Checked separately: build job 226 tasks, mkgs-devin `CAN_MANAGE_RUN`, `validate_manifest` 0 errors 0 warnings (18 waves, 25 sessions), UC monitor `SKILL.md` equal to the repo copy (31,069 bytes, sha256 `bfbe951c`, read with the Files API) |
| 12 | Grants audit | Job and UC grants equal `bakehouse2`. Gap fixed: mkgs-devin had no `CAN_READ` on the `mbp-bakehouse3` Git folder (`bakehouse2` had it); added |
| 13 | Devin | Session `devin-e8c9b954a2da4a4fba1a261236e1f0a1`: `bakehouse2` brief adapted (level 4, `max_repairs` 16, `files` scope, chat-only escalation, previews and v6 benchmark fixed, main and `bakehouse2` hands-off, level-5 shadow section unchanged). Start checks passed (push via `GH_TOKEN_MKGS`); build run `491469137478902` started 23:43 UTC |
| 14 | Gitignore | `customer-path/bakehouse3/.gitignore` (`.build-status/`, same bytes as `bakehouse2`) committed `e366738` in the wave 0 gap, pushed |
| 15 | Run 1 failed (wave 4) | Run `491469137478902`: waves 0-3 passed, wave 4 gate failed `pages_data_usage` 52/54 (pages 'Approved Supplier' and 'Ingredient' lacked `mv_bakehouse_retail_sales_sales`, reached only through the nested join `franchise.supplier`). Session 06 had registered 0 relationships: `mv_relationships` stayed `suggest` because no plan runs the DDL probe. Devin escalated; owner chose option 2 (fix, fresh run from `w3_sync`) |
| 16 | DDL probe by hand | `previews.check_previews(..., allow_ddl=True)` (SDK 0.2.3) on a temp copy, 2026-12-21 05:34:39 UTC: warehouse DBSQL 2026.49, `mv_relationships` `enabled` -> `apply`; scratch metric views dropped, none left. Final modes: `mv_relationships`, `query_time_joins`, `wikis`, `pages_publish` `apply`; `domain_creation`, `subagents_mode`, `local_mv_mode` `suggest` |
| 17 | Owner fix 1 | `ae81ddc` (4 files): plan 07 task 2 walks `joins` recursively; `waves.json` session 08 owns `docs/previews/query_time_joins.md` (`validate_manifest` `([], [])`); `capabilities.json` and the `inputs_report.md` previews block equal the probe output. Pushed, `ls-remote` matches |
| 18 | Run 2 | Fresh run `457528214461507` from `w3_sync` (started by Devin 06:04:46 UTC, repairs 2/16). Wave 3 passed: `register_relationships` SUCCESS (job run `850403490198303`), 2 RELATIONSHIP constraints (`sales_to_supplier_coverage_on_franchise`, `customer_activity_to_supplier_coverage_on_franchise`, many-to-one on `Franchise ID`), checked by me in `information_schema.table_constraints`. Session 06 deployed `ontology-metric-views` with `--var enable_mv_relationships=true` (job default `true`; bundle variable default stays `false`). Waves 4 and 4b passed (`pages_data_usage` fixed) |
| 19 | Relationships mitigation | Plan 12 (sessions 12-17) deploys `ontology-metric-views` without the flag, which would reset the job default and drop the relationships during tuning. Owner-approved, no commit during the run: `"enable_mv_relationships": "true"` added to `ontology-metric-views/.databricks/bundle/dev/variable-overrides.json` (gitignored; `git status` clean; `bundle validate` resolves `true`, job parameter default `true`). Devin told at 06:57 UTC and asked to check both constraints at tuning gates |
| 20 | Run 2 failed (wave 5) | Wave 5 gate failed 06:51 UTC: session 09 deployed the Genie Agent (space `01f1fd09fe151831b3c5692dc3371949`, probe 3 rows) but failed `dashboard_probe`: `resources/dashboards.yml` `dashboards: {}`, `**/*.lvdash.json` sync exclude commented out (observation 15 recurrence). Waves 6-16 skipped. Devin escalated (06:55 UTC; `databricks.yml` is owner-only) |
| 21 | Owner fix 2 | `92de975` (3 files, explicit paths; no run active): `dashboards.yml` entry `bakehouse_retail_sales` from `dashboard.bundle_resource` (0.2.3, same as `bakehouse2` `0826642`); `databricks.yml` sync exclude on; plan 12 task 2 passes `--var enable_mv_relationships` like plan 06 and checks the constraints. `bundle validate --strict` OK; `bundle plan` 1 to add (dashboard), 0 to change, 0 to delete. Edited and validated in the child folder (no run active), not a temp copy. Pushed, `ls-remote` matches. `docs/deployment/deployment_results.md` left untracked for session 09 |
| 22 | Run 3 | Fresh run `303143592144033` from `w5_sync` started by Devin 07:09:11 UTC; `w5_sync` `SYNC_UP_TO_DATE` at `92de975` (the Git folder already had the commit) |
| 23 | Run 3 failed (wave 5) | Session 09 passed and the integrator (commit `52e4881`) reported every substantive check pass: `dashboard_probe` (dashboard `01f1fd0deb251ffa99619cd986bcca00` published 07:12:44 UTC in the same deploy as the agent, 6/6 datasets SUCCEEDED), `agent_probe` (3 rows), `deploy_guard` `[]`, both bundles strict-valid. Gate failed 07:19 UTC: required check `subagent_grants` result `skipped` (no router), and `gate_helpers.required_check_problems` accepts only `pass` (code unchanged since October). `bakehouse2` run `557758343291315` had the same manifest but its integrator wrote `pass` with a not-triggered note. Waves 6-16 skipped |
| 24 | Owner fix 3 | Option 2 (owner edits the gate lines). Devin asked to hold at 07:28 UTC. `deca687` (`docs/plans/waves.json` only, 7 lines): not-triggered required checks report `pass` with `not triggered: <reason>`, never `skipped`, for wave 5 `dashboard_probe`, `subagent_grants`; wave 6 `routing_benchmark` (would have failed next: no router), `kpi_agreement`; wave 14 `kpi_agreement`; wave 16 `router_plan`, `subagent_grants`. Waves 0-4b unchanged (not re-run). JSON parses, `validate_manifest` `([], [])`, no skip-worded required check left in waves 5-16. One stale-file retry (content unchanged, only mtime). Pushed, `ls-remote` matches; Devin told 07:34 UTC to start a fresh run from `w5_sync` |
| 25 | Run 4 failed (wave 5) | Fresh run `840835739704265` from `w5_sync` (07:34:27 UTC, at `deca687`). `subagent_grants` now `pass` ("not triggered: no router"). The bundle deploy was a no-op (2 unchanged, run 3 had deployed both), so space (06:45:02Z) and dashboard (07:12:44.983Z) times were before the run start; session 09 failed `deployed_after_run_start`, blocked with an owner request, and `dashboard_probe` failed although the agent probe and 6/6 dataset queries passed. Gate failed 07:45 UTC. Integrator commit `16d0f09` was left local (push blocked, cause not found); `deployment_results.md` left modified |
| 26 | Owner fix 4 | Option 2. Devin asked to hold at 12:46 UTC. `f37b4c4` (2 files, 2 lines each): wave 5 agent and `dashboard_probe` gate lines and plan 09 acceptance criteria count a no-op deploy as fresh when this run's `bundle plan` (accepted by `deploy_guard`) lists the resource as unchanged, with the earlier time recorded; probes and dataset queries still run in the run. JSON parses, `validate_manifest` `([], [])`. Two stale-file rejections with no content change (mtime only). Push also published `16d0f09`; `ls-remote` matches `f37b4c4`. Devin started run 5 `392865100863850` from `w5_sync` at 12:51 UTC |

## Instance (genie-build-waves, `-bakehouse3`)

| Item | Value |
|---|---|
| Instance root | `/Workspace/Users/matthew.giglia@databricks.com/.bundle/genie-build-waves-bakehouse3/dev` (source-linked to the mbp checkout) |
| Build job | `570254609566374` |
| Smoke job | `289004565204154` |
| Setup job | `1070797414136978` |
| Vars file | `/Workspace/Users/matthew.giglia@databricks.com/genie-build-waves-instances/bakehouse3.vars.json` (outside the repo) |
| Target | `hls_fde_dev`, config schema `bakehouse3_ontology` (created by the metric views bundle in wave 3) |

## Problems and root causes
1. **Wave 0 gate failed on my stray file.** I created the `.gitignore` as an untracked file during wave 0 to shorten the gap work; the gate flags untracked files that no session claims, so wave 0 failed and later waves were excluded. Devin repaired from `w0_sync` (repair `811644010111887`, 1 of 16); wave 0 passed at 23:59 UTC. Lesson: never create files in a build Git folder while a run is active; create, commit and push all inside the gap.
2. **CLI inside executeCode.** The Databricks CLI refuses to run in `executeCode` (web terminal only) and prints the refusal on stdout, which first looked like a skill hash mismatch. Read UC skill files with the Files API instead.
3. **DDL probe never runs in a build.** `check_previews` probes `mv_relationships` only with `allow_ddl=True`; the scaffold calls it without, and no run-kit plan owns the probe or `capabilities.json`. Apply silently fell back to suggest (observation 26).
4. **Plan 07 ignores nested joins.** Task 2 read "`source` and `joins`" as top-level only; same wording in the template (observation 27). Plan and manifest owned paths also disagree in the template (observation 28).
5. **Deploy flag only in plan 06.** Plan 12 redeploys the metric views bundle without `enable_mv_relationships`; the flag belongs in the shared deploy step or the bundle variable (observation 29).
6. **Companion dashboard gap recurred.** Observation 15 is still open in the 0.2.3 run kit; the second child failed at wave 5 the same way (observation 30).
7. **Devin MCP calls "failed".** My calls used actions that do not exist (`send_message`, events `get`); the tool returns only a generic error. Correct: `devin_session_interact` action `message` (resumes a sleeping session), events action `details`. The connector is not a UC connection and has no gateway traces. Owner pasted one decision in the Devin UI before this was found.
8. **Skipped required check fails the gate.** Gate lines in the run kit say "skip" for not-triggered required checks; the gate accepts only `pass`, so the integrator's wording decides the build (observation 31; 8 such clauses in `templates/run/waves.json`).
9. **Fresh run after a deploy fails freshness.** "Deployed after this build run started" cannot hold when a fresh run restarts a wave whose deploy already succeeded: the redeploy is a no-op (observation 32; same wording in the template wave 5 gate and plan 09, and 10 more run-start lines in the template).

## Findings (for the P2-5 report)
1. The SDK scaffold writes no `customer-path/<child>/.gitignore` for `.build-status/`; `bakehouse2` only got one during its build (commit `0826642`).
2. The instance setup does not grant the monitor `CAN_READ` on the child Git folder; every new child needs it by hand.
3. Sessions cannot load the API-published UC skills (disabled per user) and use workspace fallbacks, as in `bakehouse2`; session 03 also missed its SDK fallback (looked under the build root). Owner: no action this run; the next genie-build-waves release uses the Skills API.
4. Wave 0 previews (Devin report, `capabilities.json`): `query_time_joins`, `wikis`, `pages_publish` `apply`; `mv_relationships` `suggest` (DDL probe not run); `domain_creation` `suggest` (no probe); `subagents_mode` `suggest`. After the hand-run probe (step 16) `mv_relationships` is `apply` and wave 3 created both relationships.
5. Build 2 observations 26-32 record the template and SDK fixes (DDL probe, nested joins, owned paths, deploy flag, dashboard wiring, skipped required checks, no-op deploy freshness).
6. Open, no action this run: source table wikis skipped (no MANAGE on `samples.bakehouse`), 3 DRAFT metric view wikis not published (no approval), `domain_creation` stays `suggest`.

## Decisions
* `bakehouse2` stays the previews-off baseline; main waves 2-18/2-19 wait for `bakehouse3`.
* Level-5 shadow = framework backlog item 32 block at each escalation, never acted on.
* Skill loading left as is for this run.
* Wave 4 escalation: option 2 (owner fix, fresh run from `w3_sync`). Wave 5 escalation: owner fix, fresh run from `w5_sync` (Devin's choice). Run 3 wave 5 skipped-check failure: option 2 (owner gate-line edit, also covering waves 6, 14, 16), fresh run from `w5_sync`. Run 4 freshness failure: option 2 (owner gate-line and plan 09 edit for no-op deploys), fresh run from `w5_sync`.
* Relationships kept during tuning by the gitignored variable override plus the plan 12 change; the SDK fix (shared deploy step or bundle variable) is observation 29.

## Next
* Run 5: check the wave 5 gate (all required checks `pass`, freshness recorded as unchanged in this run's bundle plan, `subagent_grants` not triggered), wave 6 `routing_benchmark`, then the tuning gates for both RELATIONSHIP constraints.
* At the end: preview verdict per feature, shadow table, then message main Devin with both roots (`bakehouse2` baseline, `bakehouse3` previews on).

## Files modified
* `mbp-bakehouse3`: `customer-path/bakehouse3/**` (scaffold, benchmark v6, `.gitignore`); owner fixes `ae81ddc` (`docs/plans/plans/07_uc_pages.md`, `docs/plans/waves.json`, `docs/previews/capabilities.json`, `docs/inputs_report.md`) and `92de975` (`ontology-genie-agents/resources/dashboards.yml`, `ontology-genie-agents/databricks.yml`, `docs/plans/plans/12_tuning_iteration.md`) and `deca687` (`docs/plans/waves.json` gate lines) and `f37b4c4` (`docs/plans/waves.json` wave 5 freshness, `docs/plans/plans/09_agent_deployment.md`)
* `mbp-bakehouse3` (not in Git): `ontology-metric-views/.databricks/bundle/dev/variable-overrides.json` (`enable_mv_relationships`)
* SDK repo: `docs/build-2-observations.md` (rows 26-32), this summary and `INDEX.md`
