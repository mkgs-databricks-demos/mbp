# 2026-12-15: Build-2 Deploy and Devin Hand-off

## Goal
Owner prerequisites P2-1 and P2-2 for build 2 (waves 2-0..2-19, sessions 46-83), then hand the build to Devin as the external monitor at level 4.

## State checked before starting
* The mbp Git folder is on `mg-genie-ontology-build-2-plan` and contains main (`bd12c05`). No run of the build job was active.
* The branch head was `abe7e3b` ("ensure not stray files"), one commit after `20853af`. It commits the SDK `pyproject.toml`, `uv.lock` and the Start Session notebook. **Owner decision: keep it** (session 46 owns `pyproject.toml`).
* mkgs-devin (`72bab3e9-303d-4443-b43e-9eaab474d8bb`) has `CAN_MANAGE_RUN` on the build and setup jobs.

## Decisions (owner)
* `build_root`: **option A**, a dedicated Git folder `/Workspace/Users/matthew.giglia@databricks.com/builds/mbp-genie-ontology-build-2` (repo id `3592947509478795`) on the build branch. The mbp folder stays on the build branch because the jobs run the framework notebooks from it.
* Skills schema: reuse `hls_fde_dev.dev_matthew_giglia_build_waves` (`create_skills_schema` false).
* `max_repairs`: 16.
* Slack: not used. The Devin `slack-remote` MCP is installed but has no OAuth token, so escalations go to the Devin session chat only.

## P2-2: local inputs (gitignored, build folder only)
* `.local/build-2.json`: `pages_domain_id` = `domains/d3e01d7d-3bd8-4049-80f2-a4f9a1ffc8c3` (the build-1 value), `bi_import_sample` = `"skipped"`.
* Copied from the mbp folder, unchanged (identical by `diff`):
  * `examples/tpch/ontology-genie-agents/.databricks/bundle/dev/variable-overrides.json`
  * `examples/tpch/ontology-metric-views/.databricks/bundle/dev/variable-overrides.json`

## P2-1: vars file and deploy
Vars file `~/genie-build-waves-instances/genie-ontology-sdk.vars.json` (outside the repo):

| Key | Old | New |
|---|---|---|
| `build_branch` | `mg-genie-ontology-build-1-plan` | `mg-genie-ontology-build-2-plan` |
| `build_root` | `.../mbp/genie-ontology-modeled-knowledge-sdk` | `.../builds/mbp-genie-ontology-build-2/genie-ontology-modeled-knowledge-sdk` |
| `manifest_path` | `.../mbp/genie-ontology-modeled-knowledge-sdk/docs/plans/waves.json` | `.../builds/mbp-genie-ontology-build-2/genie-ontology-modeled-knowledge-sdk/docs/plans/waves.json` |

The other keys did not change.

The owner deployed from the web terminal with `scripts/deploy_instance.py --target dev --vars <vars file>`:
* `--check-only` and the plain deploy both stopped with `INSTANCE_GUARD_FAILED: 2 problem(s)`: the build job's `manifest_path` default and its latest run `676339419812400` still used the mbp manifest. This is expected, because the manifest path changed on purpose.
* With `--force`: `Resources: 0 created, 3 changed, 0 deleted, 2 unchanged`, `Post-deploy checks passed`. Deployed job ids: build `419885870201924`, setup `408923363752593`, smoke `280812597496325` (no change).

## Setup
Setup run `1106898249268925` (`force=true`, `run_smoke=false`): SUCCESS.
* `SETUP_SYNC_UP_TO_DATE: mg-genie-ontology-build-2-plan at abe7e3b8b79f` (git folder = the new build folder, branch source = manifest).
* Patched: build 181 tasks, smoke 3.
* Build job defaults: `branch` = `mg-genie-ontology-build-2-plan`; `build_root` and `manifest_path` point to the new build folder.
* `monitor_authorization_grants`: kept none, dropped 5. These are the build-0 grants for sessions 12, 15 and 16 ("not a runnable session", because those waves are archived). No warnings in the output.
* The UC skill `/Skills/hls_fde_dev/dev_matthew_giglia_build_waves/genie_build_monitor/SKILL.md` contains `## 0. Start of a session`. mkgs-devin still has `CAN_MANAGE_RUN` on the build job after the deploy.

## Devin hand-off
* Session `devin-c516777200654da3a3aa898fbae3b204` (https://databricks-fde.devinenterprise.com/sessions/c516777200654da3a3aa898fbae3b204). The brief had level 4, `max_repairs` 16 and the planned stops P2-3, P2-4 and P2-5.
* First message: **"Level 4 requested, level 4 in effect (pending skill load)."** Identity was confirmed as mkgs-devin. The push dry-run went through `GH_TOKEN_MKGS` (`Everything up-to-date`); the Devin git proxy returned 403, as in builds 0 and 1.
* The UC skill read failed: `databricks fs cat` returned `Error: file does not exist`. Devin says it got the same error with the profile scopes `jobs,workspace` and with `jobs,workspace,files`. As the brief says, Devin stopped. **Cause not confirmed.** The likely cause is that the OAuth secret was not issued with `files`, so adding the scope in the profile does not help. The alternative is that mkgs-devin is missing its UC read grants on the skill. Check both before build 3.
* **Owner decision: option 1.** Devin loads the skill from its repo checkout instead. I verified that the UC copy and `origin/mg-genie-ontology-build-2-plan:genie-build-waves/src/skills/genie-build-monitor/SKILL.md` are the same: sha256 `ccf84fc9...fedc1`, 27011 bytes, git blob `907969aa`. Devin confirmed the blob. **To do:** find the cause (secret scopes, or the grants USE CATALOG / USE SCHEMA / READ VOLUME on the skill for mkgs-devin), then fix it at the next secret rotation and start a new session.
* Build run **`173649657388773`** was started by Devin with the job defaults (I checked that its `job_parameters` match the defaults).

## P2-3 cleared early (owner decision)
* The owner deferred the sub-agent dogfood to a later build. During run `173649657388773` (in wave 2-0), `.local/build-2.json` was given `"subagent_probe": "unavailable"`, which meets wave 2-3's `done_when`, so the build does not stop for P2-3.
* Expected effects: session 55 records the sub-agent questions as "not checked"; B32 `apply` stays blocked; the plan-57 probe returns `unknown` and the router mode stays `suggest`. Wave 2-8's `router_plan` gate uses mocked tests and is unaffected. Devin was told.
* Later: attach `scratch_b17_child` to `scratch_b17_parent`, set `attached`, and rerun the B17 sub-agent checks before routers move to `apply`.
* P2-4 and P2-5 are unchanged. Devin reports when wave 2-2 passes, so the owner can run the P2-4 binds while wave 2-3 runs.

## Wave 2-0 failure and owner fixes
Run `173649657388773` failed in wave 2-0 at 08:12 UTC (waves 2-1..2-19 excluded). Session 47 passed (commit `9c655dd`). Session 46 was `blocked`, and its 25 changed files stay uncommitted in the build folder. Devin escalated with 0 of 16 repairs used.
* **Missing root overrides (Genie Code's miss in P2-2).** Only the two TPC-H override files had been copied. The SDK root `.databricks/bundle/dev/variable-overrides.json` was missing from the build folder, so `validate_bundles: . --target dev` failed (`warehouse_id` unset). `templates/ontology-genie-agents/.databricks/bundle/dev/variable-overrides.json` was also missing. Both were copied unchanged from the mbp folder (identical by `cmp`, gitignored).
* **Lint on 3 unowned test files.** Session 46 extends lint to the whole repo. `tests/test_run_kit.py` (B007), `tests/test_skills_publish.py` (E501 x2, format) and `tests/test_setup_project.py` (format) failed, and no wave 2-0 session owns them. This is the accepted unowned-test warning for session 46. Fixed as session 46's requests asked: rename `w` to `_w` and apply `ruff format` (ruff 0.17.7, session 46's `pyproject.toml`). Checked on a copy of the build folder with session 46's changes: `ruff check .` all passed, `ruff format --check .` 89 files formatted, the 3 test files 69 passed / 2 skipped.
* **Monitor read access.** mkgs-devin now has `CAN_READ` on the build Git folder (repo `3592947509478795`), so it can read `.build-status`.
* **Next run.** Fresh run from `w2-0_sync` (Devin's option 1): session 46 runs again on top of its uncommitted changes.
* **Lesson.** For a dedicated build folder, copy every gitignored input (`git ls-files --others --ignored` filtered to `variable-overrides.json` and `.local/`), not only the files the plans name.

## Run 1052560486948722 and P2-4
* Fresh run `1052560486948722` (11:27 UTC, repair 1 of 16): waves 2-0 (`6a5c1f3`), 2-1 (`904506b`), 2-2 (`e18450f`) and 2-3 (`85992c0`) PASS. Wave 2-4 FAIL at 12:47 UTC: session 56 `blocked` on P2-4 (`tpch_rebind` missing; `bundle plan` showed creates for the job and schema, so nothing was deployed). Devin escalated at 12:52 UTC.
* **P2-4 (owner, web terminal, build folder), runbook `docs/runbooks/b13_tpch_bundle_rename.md`.** Ids were read from the old bundles' remote state instead of a pre-rename checkout (runbook step 1):
  * `register_metric_views` job `1000154254892119`, schema `hls_fde_dev.dev_matthew_giglia_ontology`, Genie space `01f1e8a428241105b01bbc2f4e355e30`, old `genie_parent_path` `/Workspace/Users/matthew.giglia@databricks.com/.bundle/ontology-genie-agents/dev/genie` (now set in the gitignored agents overrides).
  * Step 2 moved the metric-views `sync-snapshots` cache to `/tmp/tpch-state-backup`. All three binds succeeded; the agents bundle rendered and validated.
  * Plans: agents `0 to add, 0 to change, 0 to delete`. Metric views `1 to add, 1 to change`: `update jobs.register_metric_views` and `create schemas.ontology_schema.grants`.
* **Owner decision: deploy the metric-views bundle once before session 56.** The grants create only added a state entry: the dev `schema_grants` (`${workspace.current_user.userName}`: `USE_SCHEMA`, `SELECT`) equal the old state and the live grant, and there is nothing to revoke. Plan 56 stops on any create, so without this deploy the session would block again. Deploy: `1 created, 1 changed, 0 deleted`. Plan after: `0 to add, 0 to change, 0 to delete, 3 unchanged`. Checked after the deploy: job id, schema name and Genie space id unchanged in the new state; the live grant unchanged.
* `.local/build-2.json` now has `"tpch_rebind": "done"`. Devin starts a fresh run from `w2-4_sync` (repair 2 of 16).
* Cleanup after session 56 passes (runbook): delete `/tmp/tpch-state-backup`; delete `~/.bundle/ontology-metric-views/dev` and `~/.bundle/ontology-genie-agents/dev` by hand. Never run `bundle destroy` on the old bundles.

## D5 revised: dashboards publish with viewer credentials
* **Problem.** D5 (2026-12-14) chose draft-only dev dashboards with `dashboard_publish` defaulting to `false`. B17 check C16 (session 48) showed that `bundle deploy -t dev` publishes the dashboard at deploy, with `embed_credentials: false` and only the deployer and `admins` holding `CAN_MANAGE`. The Databricks docs agree (bundle dashboards publish on deploy), so the B21 criterion "deploys as a draft" cannot be met.
* **Decision (owner, 2026-12-15): option A.** Accept publish on deploy. Access is governed by `dashboard_data_access` (default `viewer`, i.e. `embed_credentials: false`; `owner` embeds credentials) and `dashboard_permissions` (default: no grants beyond the deployer and `admins`). `dashboard_run_as` stays. `dashboard_publish` is dropped. Rejected: B (create dev dashboards as drafts through the API, outside DAB 2; against D1 and B21) and C (unpublish after each deploy; published for a moment on every deploy).
* **Edits:** REQUESTS D5 row, B21 acceptance criterion and the names list; plans 68 (scope, context, tests) and 74 (scope, context); "draft dashboard" wording in plans 70 and 77. Plan 62 already says the file carries no publish, data access or run-as setting, so it is unchanged. `waves.json` said "draft dashboard" in session 74's scope and deploy reason; fixed 2026-12-18 between runs (see the wave 2-7 repair section). The reason text in the deployed job's task inputs changes only at the next setup run; the action and target are unchanged.
* **Timing (owner exception).** Committed during run `605072441871957`, in the gap after a wave's integrate step pushed and before the next wave's sync, so the next sync pulls it before session 62 (wave 2-7). The integrator never pulls, so a push while a wave's sessions run would reject its push. No session owns these files.

## Wave 2-7 repair (run 605072441871957)
* **Run.** Waves 2-4 (56), 2-5 (57-59) and 2-6 (60, 61) passed. Wave 2-7 failed at 14:49 UTC: sessions 63, 65 and 66 passed and are committed (`a5e512a`). Session 62 (companion dashboard) and session 64 (UC wikis) finished their code but were `blocked`, with the code left uncommitted in the build folder. Required checks: `pytest` (852 passed, 1 skipped, 6 failed) and `dashboard_file`. Devin escalated at 14:51 UTC (2 of 16 repairs used).
* **Causes.**
  1. The TPC-H `.lvdash.json` was `{}`. In a Git folder a `.lvdash.json` is a dashboard object: `dashboards_write` rejects the token SQL (`${target_catalog}`), `createAsset` made an empty object, file tools cannot edit it, and a Lakeview `PATCH` does not change the file. This is a runner tool limit, not an SDK bug.
  2. `tests/test_skills_publish.py` (no session owns it) asserted 6 skills in three places (lines 120, 121, 155); session 62 added a seventh, `ontology-dashboard`.
  3. `test_run_kit.py::test_every_plan_is_referenced` failed on the new run-kit plans `07b_wikis.md` and `08b_dashboard_curation.md`. `templates/run/waves.json` and `tests/test_run_kit.py` belong to session 71 (wave 2-11), so every pytest check until then would fail.
* **Owner fixes (this commit).**
  1. The TPC-H dashboard was rendered with session 62's own CLI (`gos-render-dashboards build`, HEAD metric views and `relationships/tpch_supply_chain.yml`; 29,890 bytes, 7 datasets, 3 pages, `validate` 0 errors, tokenized). It was imported with the workspace import API (format `AUTO`); the export round-trips byte for byte.
  2. The three assertions now expect 7 skills.
  3. `templates/run/waves.json` run-kit wave 4 now has session `07b` (UC wikis: owned `docs/previews/wikis/**`, `docs/wikis/**`, depends on 02, 04, 06, wiki write authorization for `apply`) and session `08b` (companion dashboard: owned `ontology-genie-agents/dashboards/**`, `docs/previews/local_metric_views.md`, `docs/recommendations/local_mv_backlog.md`, depends on 03, 05, 06), from the requests of sessions 62 and 64. This is a minimal wiring; session 71 owns the file and refines it (gates, concurrency).
* **Checked before commit:** a temporary copy of the build folder (with sessions 62 and 64's uncommitted code) plus these fixes: pytest 856 passed, 3 skipped, 0 failed; `ruff check`, `ruff format --check`, `mypy src` pass; the committed files are identical to the tested copy.
* **Repair (Devin option 1, owner choice).** The `{}` dashboard object in the build folder (session 62's empty object, Lakeview id `01f1f894a5e610be88203acb38a3a749`) was deleted so that the wave sync can pull this commit. `62.json` and `64.json` were set to `pass` by the owner. Devin repairs from `w2-7_sync` (3 of 16): the sync pulls this commit, the integrate step commits sessions 62 and 64, and the gate re-runs `pytest` and `dashboard_file`.
* **Repair 205776974226963 (3 of 16, 2026-12-18 05:04 UTC).** `w2-7_sync` pulled `a5e512a -> a876aaf`; integrate committed sessions 62 and 64 (`3b63868`); pytest passed. The gate still failed on `dashboard_file`: `EXPLAIN` 6/7, because `ds_tpch_supply_chain_fulfillment` uses `Order Year`, which session 66 added to the committed YAML, while the registered view still had only `Receipt Year` (TPC-H re-registration is session 73, wave 2-12).
* **Owner fix (2026-12-18).** I ran the TPC-H `register_metric_views` job from the build folder (run `754848853072488`, all 4 tasks SUCCESS; it is still the session 56 deploy, without session 63's relationships task). The fulfillment view now has `Order Year`, and all 7 dashboard datasets `EXPLAIN` on the warehouse. The wave 2-7 gate text is unchanged (it is checked only in this wave). `docs/plans/waves.json`: session 74's scope and deploy reason no longer say "draft" (validator: 0 errors, 0 warnings). Observation rows 2 (gate ordering) and 3 (`.lvdash.json` write limit) were added. Devin repairs from `w2-7_sync` (4 of 16).

## Owner cleanup after sessions 55 and 56 (2026-12-18)
* **P2-4 cleanup.** Deleted `~/.bundle/ontology-metric-views`, and `files/`, `artifacts/` and `state/` under `~/.bundle/ontology-genie-agents/dev`. Kept `genie/`, the parent folder of the bound TPC-H Genie space. Before deleting, I checked that nothing else referenced the old folders: the registration job's deployment metadata, notebooks and wheel all point elsewhere. The space still resolves at its parent path. `/tmp/tpch-state-backup` was already gone (web terminal restart).
* **Runbook fix.** `docs/runbooks/b13_tpch_bundle_rename.md` (session 54's file; no later session owns it) said to delete both old folders whole. That would trash the bound Genie space, because step 4 keeps `genie_parent_path` at the old folder. The cleanup section now says to keep `genie/`.
* **B17 spike cleanup (owner, web terminal).** `bundle destroy -t dev` in `spikes/b17` reported 4 deleted (the dashboard and the 3 scratch Genie spaces, now in the trash; `~/.bundle/gos-b17-spike/dev` is gone). `scratch_b17_lineitem` and `scratch_b17_orders` were dropped; the `scratch_b17_limit_*` views were already gone. No session after wave 2-7 refers to the spike. Genie Code tools cannot run `bundle destroy` (safety guardrail).

## Wave 2-8 repair (run 605072441871957)
* **Result.** Repair 4 passed wave 2-7 at 05:38 UTC. Wave 2-8 failed at 06:07 UTC: session 68 passed and is committed (`ca6fa58`). Session 67 (routers) finished every task but was `blocked`: `tests/test_run_kit.py::test_every_plan_is_referenced` failed (896 passed, 1 failed), because its new run-kit plans `08c_router_curation.md` and `20_cross_domain_router.md` are not yet in `templates/run/waves.json`. That file and the test belong to session 71 (wave 2-11).
* **Why not wire them now.** Both plans own `ontology-genie-agents/resources/genie_agents.yml` (entries) and `docs/previews/subagents.md`, which overlap session 08's `resources/**`, and 08c depends on 08. So they need new run-kit waves, which is session 71's design work.
* **Owner fix (option B).** `test_every_plan_is_referenced` has a `PENDING_PLANS` set with only these two plans. A plan is exempt only while it is unreferenced, so the test is strict again once session 71 wires them; session 71 removes the set. Checked on a temporary copy of the build folder with session 67's uncommitted code: pytest 897 passed, 3 skipped, 0 failed; ruff and mypy pass. Negative check: an extra unwired plan still fails the test. `67.json` was set to `pass`; Devin repairs from `w2-8_sync` (5 of 16).
* **Not done here.** Session 67's owner requests (a `cross_domain_agent_ids` variable in the agents template, and a `previews.preflight_subagents` call in `setup_project.py`) do not block a gate and are left open.
* **Later: session 67's owner requests (owner approved 2026-12-18; committed in a wave gap).**
  * `templates/ontology-genie-agents/databricks.yml`: new `cross_domain_agent_ids` complex variable, default `{}`. Only `variable-overrides.json` sets it; resources do not reference it, so a deploy changes nothing. `bundle validate --strict` passes.
  * `templates/ontology-genie-agents/README.md`: a `cross_domain_agent_ids` variables row and a "Sub-agent routers (B32)" section. Also corrected the stale "at most 30 data sources" to 50 (session 55).
  * `preflight_subagents` is **not** called from `setup_project.py`, because it checks a deployed router and its deployed sub-agents and setup runs before any agent exists. Instead it is a step in run-kit plan 09 (after the deploy, before attaching by hand): an owner edit in a later gap, because session 72 owned `templates/run/plans/**` in wave 2-11 and had already started when the owner approved. The router docs for `docs/usage.md` are task 1 of plan 83.
  * Checked on a temporary copy of the mbp folder at `d02c2d4` plus these edits: pytest 937 passed, 3 skipped; ruff passes.

## Waves 2-12 to 2-15: Devin's new run and the KPI tile fix
* **Wave 2-12 (Devin, level 4).** Session 73 was blocked on `tests/test_config.py::test_tpch_example_config_validates_unchanged`. Devin committed `39ed7bf` itself: the test now rejects only `mv_relationships: apply`. It then started a new run, `766096338990328`, which passed waves 2-12, 2-13 (session 74; revised D5: published, credentials not embedded) and 2-14.
* **Wave 2-15 failed (12:02 UTC).** Session 77 was blocked for two reasons. The Genie eval (251 questions, about 1 per minute) outlived the session at 185/251; it finished later, `DONE` 251/251. And `kpi_agreement` found 0 tiles (see observation row 4).
* **Owner decision: counter tiles (option B: skip repeated measures).**
  * `dashboard.py`: `kpi_tiles=True` (default) adds an Overview page (`kpi_overview`) with one counter `kpi_<view>` per metric view, in name order. Each counter uses the view's first measure not already shown, on an ungrouped `ds_<view>_kpi` dataset, so a ratio measure is the view's own total.
  * `benchmark.kpi_agreement_rate`: returns `None` (not tested) with no tiles. The `ontology-tuning` skill is updated to match.
  * Tests: 4 new, plus the updated expected fixture and the seed-layout test. pytest 947 passed, 3 skipped, 0 failed; ruff and mypy pass.
  * TPC-H dashboard re-rendered and imported (workspace import API, byte-identical read-back): 14 datasets, all 14 `EXPLAIN` on the warehouse. A build with `kpi_tiles=False` reproduces the previous file exactly. 7 tiles (Line Item Count, Market Volume, Order Count, Revenue, Returned Revenue, Gross Sales, Offer Count), all tile queries return values.
  * Plan 77, task 3: tagged tile questions go in `examples/tpch/docs/tuning/kpi_tile_questions.yml` (passed only to `kpi_agreement`; benchmark v2 is unchanged), plus one more agents-bundle deploy so the published dashboard has the Overview page.
* **Repair.** `77.json` stays `blocked`, so the repair re-runs session 77 from its progress: collect the finished eval, score, chains, KPI agreement, docs. Devin repairs `766096338990328` from `w2-15_sync`.

## Files
* This summary, `docs/sessions/INDEX.md`, `tests/test_run_kit.py`, `tests/test_skills_publish.py`, `tests/test_setup_project.py`. Committed while no build run was active, after a pull.
* Outside the repo: the vars file. In the build folder (gitignored): `.local/build-2.json` and four `variable-overrides.json` copies (SDK root, `templates/ontology-genie-agents`, two TPC-H bundles).
