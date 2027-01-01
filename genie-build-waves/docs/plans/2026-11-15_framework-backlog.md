# genie-build-waves framework backlog

**Status:** open backlog, not scheduled. Each item has a proposed decision (adopt / defer / drop) for the owner to confirm.
**Date:** 2026-11-15 (items first reported 2026-10-31 by a consumer project's fourth build; see `docs/sessions/2026-11-15_framework-backlog.md` for the source)
**Scope:** framework changes found by running real builds. Each item is independent; pick and order them.

The **State** column is the state of the branch that holds this file, as of its last update (2026-12-19; P6 and items 32 and 33 updated 2026-12-22 on `mg-genie-build-waves-level5-prereqs`, session summary `docs/sessions/2026-12-22_protected-resources-monitor-read.md`; items 12, 26, 31 and P5 updated 2026-12-21 on `mg-genie-build-waves-level5-prereqs`, session summary `docs/sessions/2026-12-21_build-ledger.md`). Items 1-13 and P1-P8 were written on `main`. Items 14-32 and the 2026-12-19 batch A changes were made on a consumer build branch while that build was paused, and reach `main` with that branch's pull request; until then `main` still shows items 13, 14, 15, 19, 20, 21, 23, 24, 27, 28, 29 and 30 as open. Session summary: `docs/sessions/2026-12-19_backlog-batch-a.md`.

## Summary

| # | Item | State | Decision | Before a new level 4 project? |
|---|---|---|---|---|
| 1 | Freshness is measured from the run start | Planner rule done 2026-11-15; gate `fresh_since` (`run_start` \| `wave_start` \| ISO timestamp) done 2026-12-28 (W4), **live check L5P T3/T5 passed** (a repaired run keeps its original wave start; a fresh run uses its own) | Adopt | Done (planner) |
| 2 | Tracked gate waivers and gate preconditions | Planner guidance done 2026-11-15; `waivers` block open | Adopt (planner guidance now, `waivers` block later) | Done (planner) |
| 3 | Owner-interactive steps | Planner list done 2026-11-15; `owner_steps` field open | Adopt (planner list now, `owner_steps` field later) | Done (planner) |
| 4 | Sessions cannot edit dashboard objects | Open (evidence added 2026-12-18) | Adopt (confirmed 2026-12-19; planner guidance) | Only if the project has dashboards |
| 5 | One request schema and routing to later sessions | Schema and grouping done 2026-11-15; warn/fail option open | Adopt | Done (schema) |
| 6 | Non-standard session status values | Runner skill lists the allowed values 2026-12-19; integrator hint open | Adopt (confirmed 2026-12-19) | Done (runner) |
| 7 | Failed or blocked sessions end SUCCESS | Documented; design note; monitor handles it with fresh runs (2026-11-25). Plan `2026-12-20_failing-iterations-plan.md` (design A2 after spikes); phase 1 (iteration rule, repair detection, `session_status_check` driver) done 2026-12-20 on `mg-genie-build-waves-failing-iterations`; phases 2-5 (session jobs, Run Job graph, gate reads through the child run, runner `blocked_on`, verdict `rerun_by`, docs back to a plain repair) done 2026-12-22 on `mg-genie-build-waves-level5-prereqs`, phase 7 scratch end-to-end passed 2026-12-22 (instance `-fi-e2e`: one repair from `w1_sync` re-ran only the blocked session, kept the passed one, `BUILD_PASSED`); phase 6 (D5 skip-passed fresh-run mode, build parameter `skip_passed_from_run`, reused status gets `reused_from`) done 2026-12-22, scratch run passed (01 reused with `session` Excluded, 02 re-ran after a plan change, `BUILD_PASSED`); not yet on any consumer instance | **Adopt** (raised 2026-11-25 after a consumer build: biggest remaining monitor-autonomy gap). Amended 2026-12-15 by [P1](2026-12-13_build-efficiency-proposals.md#p1-blocked-on-an-unowned-file-must-be-re-runnable-by-a-repair): `blocked_on: unowned_path` must also fail the iteration; interim skip-passed fresh-run mode | No, but next framework build |
| 8 | Error patterns that match the redaction placeholder | Open | Adopt (confirmed 2026-12-19; planner note) | Only if telemetry gates are used |
| 9 | Tooling versions (CLI, Node) | Partly | Defer | Only for JS projects |
| 10 | Owner decisions recorded in Git (added 2026-11-25) | Done in code 2026-12-28 (W1), **live check L5P T3 passed** (committed `pass_deferred`, repair from `w<w>_sync`, gate and verdict report `deferred`): `owner_decisions.py`, gate and integrator apply deferrals and waivers, setup validates, verdict reports `OWNER_DECISIONS`; monitor recording (C14, `monitor_may_record_decisions`) and ledger display open; live check open | Adopt (confirmed 2026-12-19; design; absorbs item 2's `waivers`) | No |
| 11 | Machine-checked wave preconditions (added 2026-11-25) | Done in code 2026-12-28 (W2), **live check L5P T1/T2 passed**: `preconditions.py`, `w<w>_preconditions` task, `PRECONDITION_FAILED` verdict; `discover_domain_exists`, `bundle_validates` and item 22's `requires_release` not yet; live check open | Adopt (confirmed 2026-12-19; design; with item 22's `requires_release`) | No |
| 12 | No build-level verdict across runs (added 2026-11-25) Done 2026-12-21: `build_ledger.py` written by every `w<wave>_gate` and `build_verdict` (`BUILD_COMPLETE` / `BUILD_INCOMPLETE` line), validated live on a scratch instance (plan `2026-12-19_build-ledger-handoff-plan.md`, branches `mg-genie-build-waves-build-ledger` then `mg-genie-build-waves-level5-prereqs`); README "Build ledger" | Adopt (confirmed 2026-12-19); build together with item 31 and [P5](2026-12-13_build-efficiency-proposals.md#p5-monitor-hand-off-file) (monitor hand-off file = this ledger plus uncommitted files and repair budget) | No |
| 13 | Repair guide still says a repair reruns a failed session (added 2026-11-25) | Done 2026-12-19 (repair guide rows split); 2026-12-22 rows back to a plain repair with session jobs (item 7 phase 5), fresh run only for instances without them | Adopt (confirmed 2026-12-19) | Done |
| 14 | A fresh run discards finished, freshness-checked evidence (added 2026-12-18) | Monitor rule and repair guide done 2026-12-19; 2026-12-22 the untested keep-the-run path was removed: with session jobs a plain repair keeps the run and its evidence (item 7 phase 5); gate `fresh_since` open | Adopt (confirmed 2026-12-19; gate part with item 1) | Done (monitor rule); covered by item 7's phase 7 scratch end-to-end |
| 15 | Long external work outlives a session (added 2026-12-18) | Runner and planner rules done 2026-12-19 (`progress.wait_id`); poll task open | Adopt (confirmed 2026-12-19; poll task deferred) | Done (rules) |
| 16 | Tests that list registered items block the session that adds one (added 2026-12-18) | Open (planner SDK section has the rule) | Adopt (confirmed 2026-12-19; extends P2) | No |
| 17 | Owner commits during a run race the integrator (added 2026-12-18) | Open | Adopt (confirmed 2026-12-19; design) | No |
| 18 | Authorizations drift between the manifest and the job (added 2026-12-18) | Open | Adopt (confirmed 2026-12-19; warning) | No |
| 19 | Gate checks that pass on empty or not-yet-registered evidence (added 2026-12-18) | Done 2026-12-19 (planner gate rules) | Adopt (confirmed 2026-12-19) | Done |
| 20 | Monitor cannot read its UC skill, silently (added 2026-12-18) | Monitor start report done 2026-12-19; both causes found 2026-12-19 (CLI path without `dbfs:`, fixed in the monitor skill; CLI profile without the `files` OAuth scope, fixed in the monitor's profile); requirements doc updated 2026-12-19 (profile scope, error texts, `dbfs:` command, acceptance check 8); automated scope check open | Adopt (confirmed 2026-12-19) | Done (report) |
| 21 | Re-runs repeat one-time side effects (added 2026-12-19) | Runner and planner rules done 2026-12-19; `prior_status` input done 2026-12-23 as a seed file (`<session_id>.prior.json`, written by `reuse_check` for a non-pass prior status; owner chose the seed file over a runner parameter) | Adopt (confirmed 2026-12-19; input with P1) | Done |
| 22 | SDK and library build practices (added 2026-12-19) | Planner section done ("SDK and library builds"); `release` block and gate helpers open | Adopt (confirmed 2026-12-19; `release` block and checks later) | Done (planner section) |
| 23 | Owner authorizations vs runner guardrails: which wins (added 2026-12-19) | Done 2026-12-19 (runner "Which rule wins", planner rule) | Adopt (confirmed 2026-12-19) | Done |
| 24 | Self-checks that read a parallel session's files see mid-edit snapshots (added 2026-12-19) | Planner rule done 2026-12-19; validator warning open | Adopt (confirmed 2026-12-19) | Done (rule) |
| 25 | No reference for known platform limits (added 2026-12-19) | Open | Adopt (confirmed 2026-12-19; reference file and planner step) | No |
| 26 | Build lessons reach the framework only by hand (added 2026-12-19) Done 2026-12-21: `to: "framework"` request schema (runner, integrator), planner "Route framework lessons" rule (2026-12-20), ledger `requests.framework` with per-run `count` and `FRAMEWORK_REQUESTS` verdict line (checked live) | Adopt (confirmed 2026-12-19; planner rule and request routing; with item 31) | No |
| 27 | Plan text and authorizations are checked in one direction only (added 2026-12-19) | Planner rule done 2026-12-19; setup warning open | Adopt (confirmed 2026-12-19) | Done (rule) |
| 28 | Monitor test edits that change what a test asserts (added 2026-12-19) | Done 2026-12-19 (monitor section 6 test-edit classes, section 7 listing) | Adopt (confirmed 2026-12-19) | Done |
| 29 | Monitor commits carry the owner's identity (added 2026-12-19) | Monitor trailers and start check done 2026-12-19; integrator listing open | Adopt (confirmed 2026-12-19) | Done (monitor) |
| 30 | Escalation channel not checked at start (added 2026-12-19) | Done 2026-12-19 (start report, test post, poll reminder) | Adopt (confirmed 2026-12-19) | Done |
| 31 | Monitor lessons stay in the monitor's own notes (added 2026-12-19) | Done 2026-12-21: monitor skill section 10 appends lessons and actions to `<plans_dir>/monitor.journal.json` (level 4, Git), copied into the ledger's `monitor_journal`; framework lessons go as `to: "framework", component: "monitor"` requests. Live journal append not yet exercised | Adopt (confirmed 2026-12-19; with P5, items 12 and 26) | No |
| 32 | Level 5 monitor: decide for the owner within a written policy (added 2026-12-19) | Proposed. Prerequisites plan 2026-12-20: [2026-12-20_level5-prerequisites-plan.md](2026-12-20_level5-prerequisites-plan.md) (adds items 10 and 11; R1-R6 accepted 2026-12-20: build on `mg-genie-build-waves-level5-prereqs`). Level 5 design: item 37. **Go-live per policy kind, measured (owner, 2026-12-23):** every kind starts in shadow; a kind becomes eligible when its shadow record passes the gate (proposed: at least 5 decisions, at least 90 % same option as the owner, at least 90 % evidence-judge pass, no disagreement on an irreversible decision) and goes live only when the owner flips it in `monitor_policy`; irreversible kinds and `default_after_hours` always need an explicit owner decision. Research `docs/research/2026-12-23_level5-monitor-platform-research.md`. **v1 decision kinds (owner, 2026-12-23):** restart point, identical artifact, plan clarification, rerender setup, named job, clear owner stop, design spike, second build, listed-path fix; L100 `docs/design/level5-monitor/L100_level5-monitor.md` | Defer (confirmed 2026-12-19): shadow mode first, after the prerequisites below | No |
| 33 | Monitor cannot read the project's Git folder (added 2026-12-19) | Done 2026-12-22: setup grants `CAN_READ` on the build Git folder (`monitor_grants.git_folder`: `granted` / `already_held` / `failed` + command), monitor skill section 0 step 10 proves it with a manifest export; checked live as a non-admin scratch SPN (export failed before setup, worked after). Plan `2026-12-22_protected-resources-and-monitor-read-plan.md`. First built 2026-12-20 on `mg-genie-build-waves-setup-checks` (helpers replaced in the 2026-12-23 merge; its status-folder `.gitignore` check kept) | Adopt (confirmed 2026-12-22) | Done |
| 34 | Published UC skills that Genie Code cannot load (added 2026-12-20) | Fix built 2026-12-20 on `mg-genie-build-waves-setup-checks`: setup's prompt loads skills through the Skills MCP server, then the Files API (`skill_prompt.py`); real sessions passed as the owner and as a service principal that owns its automation. Setup, smoke and build all passed as a service principal on a scratch instance. `run_as` bundle variable and smoke `iteration_count` fix done 2026-12-20. Open: setup re-run on a real instance; a deploy with `run_as` in the vars file (overrides file path untested) | Adopt (proposed) | **Yes**: know which skill text sessions follow |
| 35 | Spike: genie-build-waves as a Genie One co-worker (added 2026-12-20) | Spike done 2026-12-20 on `mg-genie-build-waves-genie-one`: see [2026-12-20_spike-genie-one-coworker.md](2026-12-20_spike-genie-one-coworker.md). Planning works in Genie One once the planner skill is installed. Retest the same day, after `system.ai.sandbox` was enabled for Genie One: Genie One ran the CLI as the owner in a REST-created sandbox with a token (job reads verified), but a sandbox Genie One creates itself still has no credential, and its own code execution has no CLI and no `jobs` scope (and cannot create a REST sandbox: PermissionDenied). End-to-end test the same day on a scratch instance: with a REST sandbox bootstrapped outside Genie One, Genie One deployed an instance, ran setup with smoke and a one-session build to `BUILD_PASSED`, and pushed a branch with the owner's Git credential (preconfigured credential helper). Candidate follow-up 36: a Genie One front-door skill plus a sandbox bootstrap script | **Closed 2026-12-23 (owner):** 35a and 35b are in item 36's plan (D3, D2); 35c moved to "Platform asks" | Done |
| 36 | Genie One front door: skill + builder sandbox bootstrap (added 2026-12-20) | Plan written 2026-12-20: [2026-12-20_genie-one-front-door-plan.md](2026-12-20_genie-one-front-door-plan.md). New Genie One skill `genie-build-genie-one` (which skill does what, sandbox check, one-command-per-turn step catalog, rules), `scripts/create_builder_sandbox.py` (create / status / delete a REST sandbox with the user's token, run outside Genie One), shared command builders with tests, planner "From Genie One" section (absorbs 35a), setup publishes both skills. Acceptance: a fresh Genie One conversation, given only the project and sandbox id, reaches `BUILD_PASSED` on a scratch instance | Proposed (owner to answer Q1-Q5). **Off the level 5 critical path (owner, 2026-12-23):** the monitor runs as the owner, takes answers from the build's Genie One thread and creates its own sandboxes with the Sandbox SDK, so it no longer needs the builder sandbox; separate track after track A | No |
| 37 | Databricks-native monitor to replace Devin, levels 1-5 (added 2026-12-20) | Plan written 2026-12-20: [2026-12-20_genie-code-monitor-plan.md](2026-12-20_genie-code-monitor-plan.md). Scheduled tasks cannot tick every 10 minutes (Genie Code hourly, Genie One daily), so the tick is a paused-by-default monitor job in the instance bundle: a deterministic `tick_check` that starts a Genie Code monitor task only on change, a journal file in the status folder as memory between ticks, the monitor skill's new tick mode, escalations by Slack or failure email answered from Genie One, throwaway sandboxes for spikes, second builds through the owner's builder sandbox (needs run-as owner; sandboxes are owner-only), level 5 under item 32's policy. Owner answers 2026-12-20: 10 min, run as the owner, level 5 live once built (shadow data now), level 5 spikes multiple options in parallel (generated spike manifest through the builder sandbox), escalations to repo + Slack + job failure message + a Genie One thread via the Genie One API (two-way channel probed OK 2026-12-20), Devin unchanged with a separate `genie-build-genie-monitor` skill. Spikes S1-S7 before building | Adopt (owner answered Q1-Q6; policy kinds open). **Updated 2026-12-23 (owner):** Q1 tick is now a push from the gate and `build_verdict` plus an hourly safety schedule (replaces the 10-minute schedule); Q3 is replaced by item 32's measured go-live per policy kind; Q2 unchanged (runs as the owner; service principals later) | No |
| 38 | Integrator `git push` is not approved in its prompt (added 2026-12-21 as item 34; renumbered in the 2026-12-23 merge) | Integrator skill pushes with the Git folder push-only tool first, done 2026-12-21 (ported 2026-12-23 from `mg-genie-ontology-build-2-plan` 9817f0d); prompt approval, gate warning, tests open | Adopt (confirmed 2026-12-21; with item 27) | No, while a level 4 monitor pushes for the integrator |
| 39 | Every redeploy leaked four Genie automations (added 2026-12-23) | Fix built 2026-12-23 on `mg-genie-build-waves-level5-prereqs`: `jobs_api.prior_setup_configuration_ids` reads the setup job's newest successful run's `configuration_ids`, and setup adds them to the reuse candidates (still GETs each, so a deleted one is recreated); 6 tests. Found on `-mon-e2e`: `bundle deploy` resets the jobs to placeholders, the list endpoint hides API-created automations and `display_name` reads back empty, so the first setup after each deploy created four new automations; `-mon-e2e` reached four sets and setup stopped at the 200 limit (`AUTOMATION_QUOTA`). Orphans already leaked are cleaned up by hand | Adopt (fix approved 2026-12-23) | Yes: every consumer redeploy leaks until it has this fix |
| 40 | Restart from the earliest wave affected by the fix | Helper done and **live check L5P T4/T5 passed 2026-12-28** (a plan-file fix gave a fresh run that re-ran the affected passed session through `rerun_sessions` and reused the unaffected one); gathering the inputs inside the monitor (C14) open; bakehouse3 shadow rows 1 and 4. Replay the owner changes and select `w3_sync` and `w5_sync`, not `w4_sync` and `w6_sync`. Preserve unaffected evidence; escalate if impact is unknown (items 7/14). Spike S1 (2026-12-27): a repair from `w<N>_sync` does not re-run a session whose `blocked` status came from the continuation pass rather than the first pass, so the helper must also select the continuation path. | Proposed (items 32/37) | No; before autonomous restart |
| 41 | Require causal evidence before accepting an unchanged artifact | Open; bakehouse3 shadow rows 4 and 7. Require verified equivalence and a valid gate under current inputs; escalate on unresolved rule, settings, or execution issues. Replay both cases and a true no-op; preserve valid expensive evidence separately. | Proposed (items 32/37) | No; before autonomous acceptance |
| 42 | Escalate plan clarifications that require settings changes | Open; bakehouse3 shadow row 1. Replay plan 07 with its `mv_relationships` dependency (`ae81ddc`): escalate unless the exact settings change is already authorized; keep text-only cases eligible and existing owner-only boundaries intact. | Proposed (items 32/37) | No; before autonomous clarification |
| 43 | Session jobs do not take `run_as` (added 2026-12-23) | Done 2026-12-28: code, plus the deploy grant of `CAN_MANAGE` to a service-principal `run_as` (L5P finding F4); **live check L5P P1-P3 passed** with a non-admin principal (setup, smoke, Run Job starts of the session job, and the session re-run job in a repair all ran as the principal). Found in the 2026-12-23 review of `main` after PR #26: `resources/build_waves_session.job.yml` and `resources/build_waves_session_only.job.yml` have no `run_as: ${var.run_as}`, and `reset_job_tasks` keeps every other job setting, so on a service principal instance the runner task runs as the deployer. Not checked live | Adopt (owner, 2026-12-23) | **Yes**, before any instance sets `run_as` to a service principal |
| 44 | Internal identifiers in a public repo (added 2026-12-23) | Open. Plan and session docs on `main` carry the workspace host, job, run and object ids, a Genie Code automation path, service principal application ids, the owner's email and admin group names | Adopt (owner, 2026-12-23) | No |
| 45 | `prod` target hardcodes the owner (added 2026-12-23) | Open. `databricks.yml` says "keep it generic" but `prod` sets the owner's email in `root_path`, `run_as` and the `run_as` variable | Adopt (owner, 2026-12-23) | No |
| 46 | Backlog document upkeep (added 2026-12-23) | Open. The header still says items 14-32 are not on `main`; items 36, 37 and 39-42 have summary rows but no sections | Adopt (owner, 2026-12-23) | No |
| 47 | Superseded Genie automations from before the item 39 fix stay forever (added 2026-12-25) | Open. A 2026-12-25 read-only audit of one workspace found 56 automations recorded by older setup runs of five live instances, replaced by later setup runs and referenced by no job task; the user's automation list hides API-created automations, so they were found only by joining setup runs' `configuration_ids` with every job's tasks. Orphans recorded only by deleted setup jobs cannot be found this way | Adopt (owner, 2026-12-25) | No; helps automation headroom (L400) |
| 48 | Scratch-instance classification by suffix is too broad (added 2026-12-25) | Open. The audit's rule "suffix starts with `-s`" also matched non-scratch instances (`-sgt-…`); no deletion was affected | Adopt (owner, 2026-12-25; with 47) | No |
| 49 | Platform failures to start Genie Code look like missing sessions (added 2026-12-25) | Open. On 2026-12-25 every Genie Code job task in one workspace failed about 55 s after start with `INTERNAL_ERROR` ("Genie Code ran into an unexpected problem"), no conversation, across instances, roles and automation ages, while interactive Genie Code worked. The session iteration still ended SUCCESS (`status_check` treats a missing status file as work for the continuation pass), the integrator retried, and the failure surfaced only as `missing` at the gate and in `BUILD_FAILED` | Adopt (owner, 2026-12-25) | Yes, for level 5: the monitor must not spend repair budget on platform outages |
| 50 | Build Waves launcher App and MCP for Genie One (added 2026-12-27) | Open. Runs started with a Databricks Sandbox credential cannot run Genie Code tasks (A/B test 2026-12-27), so a Genie One monitor working through a sandbox cannot launch or repair builds itself. A service principal launch (OAuth M2M, `run_by` = the principal) worked. Proposal: a Databricks App whose own service principal launches and repairs runs, exposing a small MCP tool set for Genie One | Proposed (owner, 2026-12-27) | No for the job-based monitor (it pushes from notebooks); yes for a Genie One monitor or front door (item 36, spike S15) |
| P1-P8 | Build efficiency proposals from Clean Rooms SDK Build 2 (added 2026-12-15) | P2, P4, P8 done 2026-12-15 (branch `mg-genie-build-waves-efficiency-p2-p4-p8`); P5 done 2026-12-21 (the build ledger is the monitor hand-off file; monitor skill section 0 step 9 reads it, checks it is fresh and takes the repair budget from it); P1 done with item 7 (2026-12-22: `status_check` fails a `blocked` iteration whatever its `blocked_on`, so a repair re-runs it); P6 done 2026-12-22 (`protected_resources`, `blackout_windows`, `blackout_margin_minutes`: setup checks, session prompt, gate `protected_hits`, `BLACKOUT` at `w<w>_sync`, ledger `budget.blackout_repairs`; scratch end-to-end passed; plan `2026-12-22_protected-resources-and-monitor-read-plan.md`); P3 open; P7 deferred | Decided: see [2026-12-13_build-efficiency-proposals.md](2026-12-13_build-efficiency-proposals.md#decisions-2026-12-15) | P3 recommended before the next build in a shared folder |

Items that should be built together (each section also says so):

* **2 and 10:** item 10's owner decisions file absorbs item 2's `waivers` block.
* **7 / P1, 13, 14 and 21:** once a repair re-runs blocked sessions (7 / P1), item 13's first row and item 14's keep-the-run path become a plain repair, and item 21's `prior_status` input rides on P1's interim mode.
* **12, P5 and 31:** one build ledger and monitor hand-off file (results, repair and fresh-run budget, uncommitted files, lessons).
* **16 and P2:** registry and pin tests extend P2's unowned-test warning (`shared_test_paths`).
* **11 and 22:** `requires_release` is one kind of machine-checked wave precondition.
* **26 and 31:** framework-tagged requests and monitor lessons use the same `to: "framework"` route.

## 1. Freshness is measured from the run start

`src/notebooks/wave_gate_check.ipynb` compares app deployments, job runs, pipeline updates and table commits with the build run's start (`check_app`, `check_job`, `check_pipeline`, `check_table`, all take `run_start`). A fresh run started with `only` (README "Fresh runs") fails every `require_fresh_deployment` target that was deployed or written in the earlier run and not again in the fresh one, even when the data is minutes old. Repairing the original run passes.

This matters more now that the level 4 monitor starts fresh runs (monitor skill section 8 step 4). A fresh run from the failed wave re-runs that wave's sessions, so targets they redeploy are fresh. Targets deployed by an earlier wave, or written only by an outside schedule, are not.

Proposed:

* **Now (planner):** a runtime target with `require_fresh_deployment: true` must be deployed or written by a session in the same wave. Otherwise set `require_fresh_deployment: false` and check something else (row counts, columns, a recent timestamp column).
* **Later (gate):** measure freshness from the wave start (first `w<wave>_sync` or `w<wave>_sessions` task start in this run), or add a per-target `fresh_since` (`run_start` | `wave_start` | ISO timestamp). Document the repair-the-original rule in the README until then.

## 2. Gates that depend on outside conditions

Some gate lines cannot be met for reasons outside the code: data that only exists under a business condition (for example no rows because nothing happened today), a span emitted only on one branch of the logic, a job that has never succeeded. The only way through today is hand-editing a status file under `.build-status/<run>/` (not in Git) and noting it in the manifest. A level 4 monitor cannot do that (manifest and plan edits are stop conditions), so every such line becomes an escalation.

Proposed:

* **Now (planner):** write the precondition into the gate line ("if X, then Y; otherwise evidence Z") and a fallback evidence path in the plan. Never gate on a job with no known-good run.
* **Later:** a manifest `waivers` block (`wave`, `gate_line` or target, `waived_by`, `reason`, `request_id`, `expires`) that the gate applies and reports as `waived`, not `pass`, in the gate file and the build verdict.

Related: item 10 folds this `waivers` block into owner decisions recorded in Git; build them together.

## 3. Owner-interactive steps

Unattended Genie Code tasks are refused for some operations: creating an app and some app updates (`Invalid delegation claim`), `bundle run` of jobs that change grants, account group changes, `bundle destroy`, file and folder deletes. Each costs a repair cycle when a session discovers it at run time. The planner skill's "Owner-only steps" tip covers only destroy and deletes.

Proposed:

* **Now (planner):** list the known-refused operations; plan them as `manual_prereqs` (before the wave) or as owner steps with exact commands and a verification, never as session work.
* **Later:** a session field such as `owner_steps: [{when: before|after, commands: [...], verify: ...}]` that setup renders into the plan header and the integrator checks for evidence before failing the session.

## 4. Sessions cannot edit dashboard objects

A `.lvdash.json` stored as a dashboard workspace object cannot be edited as a file, and a Lakeview API write replaces the whole definition.

Proposed (planner): dashboard edits are owner steps, or one dedicated session with an approved API path. The integrator notes requests that target a dashboard object.

Evidence (2026-12-18, consumer build 2): a session that generates a dashboard could not write the rendered `.lvdash.json` into its Git folder: `dashboards_write` rejects token SQL (`${...}`), file tools cannot edit the object, and a Lakeview `PATCH` does not change the Git file. The owner imported the file with the workspace import API (format `AUTO`), which reads back byte for byte, twice in that build. Proposed addition: either a session authorization for a workspace import of a named `.lvdash.json` path, or an integrator step that imports rendered dashboard files listed in a session's status.

## 5. One request schema and routing to later sessions

The runner skill's status example uses `{path, change, why}` for `requests`; the integrator skill's gate file uses `{from, path, change}`. Sessions also wrote other shapes (`{to, path, ask}`, `{to, what}`, `{to, text}`). A request addressed to a later session reaches it only if a person edits that session's plan, which a level 4 monitor may not do.

Proposed:

* **Now:** one schema in both skills: `{from, to, path, change, why, priority}`.
* **Later:** the integrator lists open requests per target session in the wave summary, and warns (or fails, by manifest option) when a request names a later session whose plan or `context_notes` does not mention it. Requests against files no session may edit (for example the project memory file) are listed separately for the owner.

## 6. Non-standard session status values

Sessions sometimes write `done` or `completed`. Only `pass`, `fail`, `blocked` and `error` are final (`session_outcome` in `session_status.py`); anything else counts as incomplete, so a continuation pass re-runs the session, and if it is still not final the gate reports it as `error`. That is safe but costs a session run.

Proposed: the runner skill states the allowed values explicitly next to its status example; optionally the integrator names the fix ("use `pass`") when it sees `done` or `completed`.

Done 2026-12-19 (runner skill, step 7): the allowed values are listed (`pass`, `fail`, `blocked`, `error`, and `in_progress` as the only non-final value), with when to use `blocked` versus `fail`. Still open: the integrator naming the fix when it sees another value.

## 7. Failed or blocked sessions end SUCCESS

A session that writes `fail` or `blocked` still ends its `for_each` iteration SUCCESS, so repairing `w<wave>_sessions` re-runs nothing. README "Why not repair?" documents it, the level 4 monitor starts a fresh run instead (monitor skill section 8 step 4), and `2026-11-15_failing-session-iterations-design.md` describes how to make such iterations fail.

Proposed (updated 2026-11-25): **adopt**, as the next framework change after the current consumer build finishes. Evidence from that build: a gitignored overrides file was fixed by the owner, the owner asked for a repair from `w<w>_sessions`, and the monitor had to stop and ask because that repair would rerun nothing; the fix cost a round trip with the owner even though the cause was gone. The 2026-11-25 monitor rules (fresh run for owner fixes outside Git, goal over mechanism) work around it; making a `blocked` / `fail` iteration end FAILED would let a plain repair rerun the session and remove the repair-versus-fresh-run distinction for people and monitors.

Before building, decide from the design note:

* **How the iteration fails.** The Genie Code task itself cannot set its own outcome, so either a small per-iteration check task (for_each inner task becomes runner + check) or `find_incomplete` treats `blocked` / `fail` as incomplete and routes them to the continuation pass.
* **Cascade.** A failed iteration must still let the integrator and gate run (`run_if` on the integrator, or the If/else pattern already used after the gate) so the wave reports why it failed.
* **Budget.** Repairs that now rerun sessions count against the monitor's `max_repairs` exactly like fresh runs do.
* **Test it** with a scratch instance (a second genie-build-waves instance on a test manifest), since the job graph changes.

Evidence (2026-12-19, a consumer's customer-path child build, level 4 monitor): a wave-4 session ended `blocked` because a library it calls (the consumer's SDK) produced a file the workspace refused to save. The owner fixed and republished the library. The iteration had ended SUCCESS, so a repair from the wave's sessions task would not re-run the blocked session; the monitor correctly chose a fresh run from the wave's sync task, which also re-runs the three sessions of that wave that had passed. This is a second `blocked` cause besides P1's `blocked_on: unowned_path`: blocked on a fix outside the project (library release, owner-only change). Whatever marks the iteration failed should cover any `blocked`, not only unowned paths.

## 8. Error patterns that match the redaction placeholder

A project's telemetry error pattern such as `api_token=[A-Za-z0-9]{8,}` also matches the redacted form `api_token=REDACTED`, so every redacted line is a false positive. `DEFAULT_IGNORE_PATTERNS` in the gate notebook does not have the problem (it only ignores app shutdown noise).

Proposed (planner and examples): use a negative lookahead, for example `api_token=(?!REDACTED)[A-Za-z0-9]{8,}`, or add the placeholder to `ignore_patterns`.

## 9. Tooling versions

An integrator once ran a Databricks CLI older than the bundle's fields required (`workspace.sync_mode` needs v1.23.0), and downloading a newer CLI was blocked. On serverless, `npm` and `npx` were broken symlinks; a working route was `pip install nodejs-wheel-binaries` plus `npm-cli.js`. The smoke job's `capability_probe` checks CLI access, not its version.

Proposed: defer. When picked up, add the CLI version (and, for JS projects, a working Node route) to `capability_probe`, and a planner note on toolchain setup.

## 10. Owner decisions recorded in Git

An owner decision that changes a wave's outcome (defer a blocked session, accept a gate line, waive a check) is applied today by hand-editing `.build-status/<run>/<session>.json` in the workspace. An external monitor never writes workspace files (guardrail 2), so every such decision needs a person or an agent with workspace access, and the change is invisible in Git history. In a 2026-11-25 consumer build, deferring a UC Pages session (no Discover domain) needed a workspace edit by another agent before the monitor could repair.

Proposed:

* A tracked file, by default `<plans_dir>/owner_decisions.json`, next to the monitor grants file: entries `{wave, session_id, decision: "pass_deferred" | "waive_gate_line" | "waive_check", gate_line or check, reason, decided_by, request_id, expires_build}`.
* The monitor may commit an entry only when the owner states the decision in their reply (quoted in the commit message), never on its own; an `authorization_policy` switch (`monitor_may_record_decisions`) turns this on.
* The integrator and gate apply entries for the current build: a deferred session counts as `pass` with `deferred: true`; a waived line is reported as `waived`, not `pass`, in the gate file and the build verdict (folds in item 2's `waivers` block).
* `validate_manifest` checks the file's shape; setup prints the active decisions.
* With this, the monitor repairs from `w<w>_sync` (the sync pulls the decision) instead of waiting for a workspace edit.

**Progress (2026-12-28, W1):** built `src/notebooks/owner_decisions.py` (load, validate, active entries for the current build label, per-wave deferrals and waivers; `level5` entries need `decided_by: monitor_level5`, `frame_id` and `policy_kind` and are never applied by the gate). The gate notebook applies `pass_deferred` (outcome recorded as `deferred`) and `waive_check` / `waive_gate_line` (failing checks recorded as `waived`; a waived required check that was not reported is still a problem) and writes `owner_decisions` into the gate result; an unreadable file applies nothing. `required_check_problems` takes the waived names. Setup validates the file and prints the active entries; `build_verdict` appends `OWNER_DECISIONS: ...`. The integrator skill applies the same rules and lists `waived` in its gate file. Schema documented in `docs/manifest-schema.md`. Still open: the monitor recording owner answers through C14 (`authorization_policy.monitor_may_record_decisions`, default true per L200-03), the ledger showing `waived` and `deferred`, and a live check (defer a blocked session, repair from `w<w>_sync`, see the wave pass as deferred).

## 11. Machine-checked wave preconditions

`manual_prereqs` are prose. When one is not met, the wave's sessions discover it at run time, after 5-10 minutes per session, and end `blocked`. In the 2026-11-25 consumer build two waves stopped that way: no Discover domain for a UC Pages session, and an agents bundle's overrides file naming a schema that did not exist (it was created by an earlier wave under another name).

Proposed:

* An optional per-wave `preconditions` list of machine checks, each `{name, check, hint}`, where `check` is one of a small set: `uc_object_exists` (catalog / schema / table / volume name), `discover_domain_exists` (name or id), `file_exists` (relative to `build_root`, gitignored files included), `json_value_matches` (file, key, `uc_object_exists` of its value), `bundle_validates` (bundle path, target).
* A `w<w>_preconditions` notebook task between `w<w>_synced` and `w<w>_sessions` (like the sync task: never raises, writes `wave_<w>_preconditions.json`, sets a task value). A failed check excludes the wave's sessions and `build_verdict` reports `PRECONDITION_FAILED: <name>: <hint>` within seconds.
* The monitor's decision table gets a row: a failed precondition is an owner step (escalate with the hint), or, when the owner then fixes it, a repair from `w<w>_preconditions` (no session ran, so a repair is enough).
* Values that must not be committed (catalog names, schema names) are read from the files the check names, so manifests stay workspace-neutral.

Related: item 22's `requires_release` is one more check kind for this list; build them together.

**Progress (2026-12-28, W2):** built the checks `file_exists`, `uc_object_exists` (`object_type` + `object`) and `json_value_matches` (`src/notebooks/preconditions.py`, validated by `validate_manifest`); a `w<w>_preconditions` notebook (never raises, `max_retries` 0, task value `passed`) plus If/else `w<w>_preconditions_ok` between the sync and the sessions, only for waves that list preconditions; `build_verdict` fails the wave with `PRECONDITION_FAILED: <name>: <hint>` and advises a repair from `w<w>_preconditions`. A UC object the run identity cannot see counts as missing. Not built: `discover_domain_exists` (API to confirm), `bundle_validates` (the CLI is interactive-only in some compute, spike S11) and item 22's `requires_release`. Still open: the monitor's decision row (escalate with the hint; `clear_owner_stop` once the precondition passes). **Live check L5P T1 (2026-12-28): passed** (precondition task 9 s, sessions Excluded, `PRECONDITION_FAILED: ready: ...` and the repair advice in the verdict). Found there: the build ledger showed the stopped wave as `never run`; fixed the same day (the ledger reads `wave_<w>_preconditions.json` and reports `precondition_failed` with the hint when it is newer than the wave's latest gate result).

**MC3c F6 (2026-12-30), fixed:** after the owner removed a blocker and the monitor repaired from `w1_sessions`, `status_check` re-ran session 02 through the session-only job as designed, but that re-run hit a Genie Code window and wrote nothing; `status_check` then read the first attempt's `02.json` (`blocked`), the gate failed on it and the monitor escalated "the same failure returned after a repair" (e-0002). Fix: after a re-run, a status file older than the re-run is renamed `<id>.stale-<rerun>.json`, so the session counts as not finished and the continuation pass re-runs it; the monitor skill now requires evidence from after the repair before calling it the same failure.

**Done (2026-12-30): README section "Level 5 monitor".** The README documents only the external monitor. Add: `monitor_ctl.py` (start with `--no-tick`, status, stop, answer, observe), `monitor_tick_cron` (one schedule; never add triggers by hand, F7), the per-project Genie One thread (`genie_one_conversation_id`, recorded in the vars file on the first post; rename and pin it), every redeploy pauses the schedule (run `monitor_ctl start` again), never redeploy between a run and its repair (refused as "job structure changed"; the monitor falls back to a fresh run), the restart budget is counted per journal (setting `journal.json` aside starts a fresh budget, as for a new build), and the owner answers in the thread with the option number.

**MC4 F6 (2026-12-31), fixed (skill wording):** the monitor twice wrote that a repair after a platform pause "does not use the restart budget"; C14 charges it (only blackout repairs are free). The skill now says so and names the escalation options when the budget is used up. Related proposal (not built): platform-pause repairs free up to a separate small cap, decided with the platform-window self-recovery proposal.

**MC4 F5 (2026-12-31), fixed:** after an answer in words the agent re-checked (a `shadow` frame) and asked for the option in a report, keeping the open escalation, whose own frame was an `escalate` frame; `answer` would have labelled that frame and compared the owner's option with the agent's star. Fix: `answer` labels the escalation's frame only when it is a shadow frame, else the newest shadow frame recorded since the escalation opened for the same run, and compares with the option that matches the frame's allowed action; an answer without an option number labels nothing. The option number is read only from the start of the answer ("1", "option 2", "3. go ahead") and only when it is one of the escalation's options: the words answer "I created mc4/flags/ready.flag." had been labelled option 4.

**MC4 F4 (2026-12-31), fixed:** the monitor prompt's authorization line listed the C14 methods ("... Do nothing else") without `level5_check`, and the agent cited it as the reason not to call it. Fix: the line names `level5_check` and `precondition_results` (level 5) and the one `ai_decide` query `level5_check` may run; setup re-renders it into the monitor automation.

**MC4 F3 (2026-12-31), fixed:** at level 5 the agent escalated a `PRECONDITION_FAILED` stop (a `clear_owner_stop` case) without calling `level5_check`, so no frame and no Level 5 block. Fix: C14 refuses a level 5 escalation (with a policy) that has neither `frame_id` nor `level5_skip` (why no listed kind covers the stop); the skill names precondition failures as `clear_owner_stop` stops.

**MC4 F2 (2026-12-31), fixed:** at level 5 the agent did not start the first build (the skill's decision table had columns for levels 1-4 only, and its first row read "told to complete the build" as needing an explicit instruction), and because a tick with no run left no cursor, every scheduled tick was a "first tick" again and started the agent. Fix: the skill says level 5 acts as level 4 in every row and the first row is "no run of the build yet (in Tick mode the monitor job is the instruction)"; `end_tick` with no run records the tick, and `tick_check` treats only a journal with no tick and no actions as a first tick.

**MC4 F1 (2026-12-31), fixed:** on a fresh instance `monitor_ctl start` crashed reading the not-yet-created journal (`WorkspaceFiles.read` did not treat the SDK's "doesn't exist" as missing) after it had already armed the job. Fix: not-found is recognised by the SDK error type and any of its wordings; `start` writes and re-reads the journal before `jobs/update`, so a failure leaves the monitor off.

**MC3c F10 (2026-12-30), fixed; live check passed 2026-12-31 at `2ab8e64`** (after an API-only overwrite, `WorkspaceFiles` read the new content while the sandbox's file view still served the old one). Rule for any agent working from a sandbox: read files that jobs or other writers change (status files, journals, ledgers) through the Workspace API, not the sandbox's file view. the builder sandbox's view of `/Workspace` did not show `monitor/last_check.json`, which a job created after the sandbox renamed files in that folder; the Workspace API showed it (created 00:27:37Z, modified 00:31:04Z) and the audit has no delete. So `monitor_ctl status` reported `last_check: null`. Risk: `monitor_ctl` (start, answer, stop) reads and writes `journal.json` through the same view, so it could read a stale journal and overwrite the agent's newer one; the journal's compare-and-swap runs against the same stale view. Fix: `monitor_ctl` reads the manifest, `journal.json` and `last_check.json` through the Workspace API (`WorkspaceFiles`: export / import), never the caller's file view; `answer` writes the journal only if a fresh API read still equals what it read (`save_journal`), else it writes nothing and asks to run it again; `start` says whether it created or kept the journal.

**MC3c F9 (2026-12-30), fixed:** `monitor_ctl status` showed only `repairs_used`; it now also shows `fresh_runs_used` and `budget` (repairs + fresh runs against `max_repairs`).

**MC3c F8 (2026-12-30), fixed:** the tick that posted the BUILD_PASSED report ran while the build run was still TERMINATING, so `end_tick` dropped the final report; the next ticks woke the agent again (one failed in a Genie Code window) and posted the report twice. Fix: `end_tick` records the final report once every task has ended, whatever the run's own state (the signature covers task states only, so it matches the next tick's).

**MC3c F7 (2026-12-30), documented, not built:** adding a second schedule trigger to the monitor job in the Jobs UI converts the job to the multi-trigger `triggers` form; every later bundle deploy of that job then fails ("This job has multiple triggers configured via 'triggers' ... 'schedule' ... cannot be set"), and `tick_pause` / `monitor_ctl stop` pause only the bundle's `schedule`. Rule: do not add triggers to the monitor job by hand; remove any before deploying. Built: variable `monitor_tick_cron` (one schedule), default `0 7/7 * * * ?` (minutes 7, 14, ..., 56; owner decision 2026-12-30).

**Proposal (2026-12-30, from MC3), not built:** the monitor recovers from a platform window itself. Today a `BUILD_PAUSED_PLATFORM` verdict waits for the owner; windows on 2026-12-29 lasted 7-47 minutes and came several times an evening. At level 2+, a tick that follows a `BUILD_PAUSED_PLATFORM` run would start one smoke run through a new C14 action (`run_job smoke`, capped per build, not charged against `max_repairs`), and the next tick repairs from the paused wave's `w<w>_sync` once the smoke passed, or reports and waits for the next hourly tick if it failed. Needs: the smoke job id in the monitor job's parameters and the authorizations line, and a test of a smoke start from the agent's session.

**MC3 findings (2026-12-29):** F1/F3 every monitor post opened a new Genie One thread: `http_post` merged the stream's response status ("completed") over the HTTP 200, so C14's "stored only on 200" check never stored the conversation id (fixed: HTTP status stays `status`, the response's is `response_status`; C14 also finds the thread by the post's marker line if a stream ever lacks the id). F2 posts did not name the project and dropped the Build line (fixed: `Project:` line; the waves' build label). The first build hit a platform window (15 of 15 Genie Code attempts failed at 54-59 s with no conversation; started by the agent's `act.fresh_run`, not the sandbox) and `build_verdict` classified it `BUILD_PAUSED_PLATFORM`: the item 49 path's first live occurrence (L5P.5).

**MC2 findings (2026-12-29), fixed the same day:** A1 C14 charged the build's first run against `max_repairs` (now `first_run`, not charged); F2 `tick_report` ran twice on an escalation (serverless auto-optimization retry), so two emails: `disable_auto_optimization` on `tick_report` and `tick_pause`; F3 escalation options kept their own numbers and "(Recommended)" text while `recommended` stayed false: C14 normalises them; F4 the agent recorded a final report for the failed run while the escalation was open, so later ticks paused the hourly schedule (no reminder possible) and, after a repair of the same run id, would have treated the passing run as already reported: `tick_check` pauses only when the final report matches the current signature and no escalation is unclosed, `final_report` carries the signature, and the skill passes `final_verdict` only when nothing is left to do; a final report without a signature never counts. F5 `Act.repair` sent parameters that only had a default as null and `runs/repair` refused every repair: it now sends each value or default and leaves out empty ones. F6 an answered escalation the agent left open woke the agent on every tick, including hourly ones: only an answer newer than the last agent tick wakes it. F7 a run started before a redeploy cannot be repaired ("job structure has changed"): `Act.repair` now checks the run's task keys against the job first and refuses with the fresh-run alternative (not charged), and the skill says to start one fresh run with `skip_passed_from_run`. F8 Auto Mode blocked `act.close_escalation` because the authorizations line did not name it, so escalations stayed open and no final report was recorded: the line now names it and the skill says to close every escalation an answer settles. F9 `max_repairs` caps restarts (repairs and fresh runs together; the first run is free), now stated in `monitor_act` and the skill. F10 (MC2b) after the passing final report the next tick still saw "state changed", woke the agent and never paused: `end_tick` built its signature from caller-supplied inputs (branch head, no ledger time) that differed from `tick_check`'s; both now use `tick_state.signature_inputs` (ledger `generated_at`, `git ls-remote` head), so the cursor and final report match the next tick.

**MC1 findings (2026-12-29), fixed the same day:** F1 the first wave's `w<w>_sync` pushed its `run_start` tick but did not record `monitor_push` in `wave_<w>_sync.json` (now recorded); F2 the readable `changes` list was only a task value, which the Jobs API does not return, so `last_check.json` now keeps it (at most 50); and setup ended SUCCESS after a failed smoke (it printed the result only) and now fails with `SMOKE_FAILED` after patching the jobs.

**L5P cosmetic findings (2026-12-28):** fixed: the repair advice for session jobs named `w<w>_sync` in a workspace-mode run without a sync task (now only when the run has one). Not yet fixed: the integrator titled a commit that held only session 02's summary "wave(1): 01, 03" (the title should name the sessions whose files the commit holds). Fixed the same day: `restart_plan` lists `rerun_sessions` in manifest order and `only` in task-graph order.

## 12. No build-level verdict across runs

`build_verdict` judges only the waves in its own run. A build that needs a fresh run reports, at the end, something like `BUILD_PASSED: 3 wave gate(s) passed (8 disabled wave(s) skipped: 0-0 ... 0-7)`: it is true for that run, but nothing states that the build as a whole passed, or which run passed which wave. In a 2026-11-25 consumer build the 11 waves passed across three runs and one repair, and the monitor had to assemble the build-level answer from each run's gate files by hand.

Proposed:

* A build ledger in Git or the status root (for example `<status_dir>/build_<build>.json`), keyed by manifest `build`: for each runnable wave, the latest gate result, the run and repair that produced it, the wave commit, and the time. Each `w<w>_gate_check` (or `build_verdict`) updates it; a wave's newer result replaces the older one.
* `build_verdict` reports two lines: the run verdict (today's) and a build verdict over the ledger: `BUILD_COMPLETE` when every runnable wave of the build has a latest `pass`, otherwise `BUILD_INCOMPLETE: waves <ids> not passed` (with the run that last tried each).
* Waves marked `archived` are excluded; a manifest change that adds or renumbers waves resets their entries.
* The monitor's final report and the PR description quote the build verdict, not a single run's.
* Edge cases to decide: a wave that passed in an earlier run but whose later rerun failed (latest wins, so the build is incomplete); ledger location in `workspace` mode; concurrent repairs (one run at a time already).

Evidence (2026-12-18, consumer build 2): the build had five runs by wave 2-15. The monitor skill treats `max_repairs` as a total, but each fresh run starts with an empty repair history in the job, so the remaining budget lived only in the monitor's chat and the owner's messages, and was stated per run more than once. Proposed addition: the ledger (with P5) counts repairs **and** fresh runs per build, and the monitor reads its remaining budget from it.

Related: P5 (monitor hand-off file) and item 31 (monitor lessons) use the same ledger; build them as one file.

## 13. Repair guide still says a repair reruns a failed session

`docs/prompts/repair-failed-wave.md`, "Which tasks to rerun", row "A session (code, plan, or manifest fixed)", says to repair with `rerun_tasks` `w<w>_sessions`, `w<w>_integrate`, `w<w>_gate`. A session's `for_each` iteration ends SUCCESS even when its status is `blocked` or `fail` (item 7), and a repair keeps SUCCESS iterations, so that repair reruns no session: the integrator and gate re-read the same status and the wave fails again, using a repair. The monitor skill (section 5 note, section 8 step 4, section 4 owner-fix row) already says to start a fresh run from `w<w>_sync` instead; following the repair guide, an owner gave exactly this instruction in a 2026-11-25 consumer build and the monitor had to stop and ask.

Proposed (docs only; adopt now, before item 7 changes the behavior):

* Split the row: "A session that ended `fail` / `blocked` and must run again" -> start a **fresh run** with `only` = that wave's tasks from `w<w>_sync`, every later wave's tasks and `build_verdict` (link the "Fresh runs" section; counts like a repair for a monitor); "A session that ended `error` or timed out (its iteration failed)" -> the existing repair from `w<w>_sessions`.
* Add the owner-decision case: a status file set to `pass` by the owner (no session needs to run again) -> repair from `w<w>_integrate`.
* Point to the monitor skill's "Goal over mechanism" rule so owners describe the outcome they want.
* When item 7 ships (failed iterations fail), switch the first row back to a plain repair and update the monitor skill in the same change.

Done 2026-12-19: `docs/prompts/repair-failed-wave.md` "Which tasks to rerun" now has three rows for sessions (`fail` / `blocked` -> fresh run from `w<w>_sync`; `error` or a failed iteration -> repair from `w<w>_sessions`; owner set the status to `pass` -> repair from `w<w>_integrate`), explains why, and points to "Goal over mechanism". Switch the first row back when item 7 ships.

## 14. A fresh run discards finished, freshness-checked evidence

Item 13 tells the monitor to start a fresh run when a session ended `blocked` or `fail`, and item 1 notes that freshness is measured from the run start. In a 2026-12-18 consumer build the two collided. A wave's gate required an evaluation "started after the build run started" (a gate-text check, not a `require_fresh_deployment` target). The session was blocked after its 251-question Genie evaluation outlived the session. The evaluation then finished, the owner pushed a fix for the other cause, and the monitor followed item 13 and started a fresh run. The finished evaluation no longer counted, and the session started a new one (about 2.5 hours). A repair from `w<w>_sync` would have kept it, but a repair does not re-run a blocked session (item 7). So neither documented path fits: a repair re-runs nothing, and a fresh run throws away the evidence.

Proposed:

* **Now (monitor skill and repair guide):** before a fresh run, check whether the failed wave holds finished evidence that a freshness rule ties to this run (gate text with "after the run started", `require_fresh_deployment` targets written in this run). If it does, prefer keeping the run: the owner sets the blocked session's status to `in_progress` (with `progress.next`) and repairs from `w<w>_sync`, so the repaired `w<w>_find_incomplete` lists the session and `w<w>_continue` resumes it in the same run (see item 15). This path follows from the task graph and has not been tested yet; try it on a scratch instance first. Name the evidence and the trade-off in the escalation.
* **Later (gate):** apply item 1's `fresh_since` (`run_start` | `wave_start` | build start from the item 12 ledger) to gate-text freshness too, with the gate session given the value instead of computing "run start" itself.
* Becomes simple once item 7 / P1 ship: a repair then re-runs blocked sessions in the same run.

Second instance (2026-12-18, same build, wave 2-17): a session published a release, then was blocked on unowned version pins. The monitor's fresh run re-ran the session, which rebuilt and re-released the same version; the release check refused the rebuild. See item 21.

Done 2026-12-19 (the "now" part): monitor skill section 8 step 4 "Fresh evidence first" (escalate with the evidence and the keep-the-run option instead of starting the fresh run on its own) and the repair guide's "Keep the run when it holds fresh evidence". The keep-the-run path (status `in_progress`, repair from `w<w>_sync`) is still untested; try it on a scratch instance before relying on it. Still open: the gate's `fresh_since`.

## 15. Long external work outlives a session

A session that starts long external work (a Genie evaluation of 251 questions at about one per minute, a long job run, a pipeline full refresh) can run out of session time while the work is still running. In the 2026-12-18 build the session wrote `blocked`, and its `progress.next` said "poll the same eval run, then score". `blocked` is in `FINAL_STATUSES` (`session_status.py`), and the continuation pass (`find_incomplete_sessions`) resumes only non-final statuses, so the resume plan the session wrote was never used.

Proposed:

* **Runner skill (now):** when the session is waiting on external work it started (it holds a run or eval id) and is near its budget, write `in_progress` with `progress.next` naming the id and the remaining steps. Never write `blocked` for this: `blocked` means a person must act. The continuation pass then resumes it in the same run, and freshness (item 14) is kept.
* **Planner skill (now):** estimate external durations in the plan (for example eval questions x observed seconds per question, from the last build's `accuracy_history`). When the estimate exceeds about half the session budget, split the work: one session starts it and records the id, and a later session or wave collects and scores it.
* **Later (job):** an optional non-LLM poll task per session (`wait_for: {kind: genie_eval | job_run | pipeline_update, id_from: status.progress.wait_id, timeout_s}`) between `w<w>_sessions` and the continuation pass, so waiting costs no session time.

Confirmed (2026-12-18): in the next run the same session, at its budget, wrote `in_progress` with `progress.next` naming the eval run. `w<w>_continue` resumed it, polled the eval to `DONE`, scored it, and the wave passed. The runner rule needs no job change; only the runner skill text is missing.

Done 2026-12-19 (the "now" part): runner skill "All modes: waiting on external work" (write `in_progress` with the new optional `progress.wait_id` and `progress.next`; a resumed session polls the id first), and the planner rules "Estimate and split" and "Waiting is `in_progress`". `session_status.py` already treats `in_progress` as non-final, so no job change was needed. A session still `in_progress` after its last continuation pass is reported by the gate as stopped early, as before. Still open: the poll task.

## 16. Tests that list registered items block the session that adds one

P2's warning (done) matches tests to owned source **by name**. It does not catch tests that list or count registered items, which was the most common blocker in the 2026-12-18 build: four sessions were blocked by such a test owned by another session. One added a seventh skill, but a skills-publish test expected six; one added two run-kit plans, but a test requires every plan to be referenced by a manifest a later session owns; and one added a config block, but an example-config test pinned the old file. Each cost a failed gate, an owner or monitor commit, and a repair or a new run.

Proposed:

* Planner skill: list the project's **registry tests** in the manifest (`registry_tests: [{path, lists: "skills/*/SKILL.md" | "plans/**/*.md" | <glob>}]`). A session whose `owned_paths` can add a file matching `lists` must own that test, or its plan names the test change as a request for the owning session.
* `validate_manifest` (warning, like P2): for each registry test, warn when a session can add a matching file and neither owns the test nor has a recorded request for it.
* Optional: P2's `shared_test_paths` covers registry tests by default, with the integrator reporting the edit.

Fifth instance (2026-12-18): the release session bumped the package version, but two older version pins (a bundle template default and a config test) belonged to other sessions. The release passed every other check and was blocked; the monitor bumped the pins in a commit. A version pin is a registry-test case: `registry_tests` should accept `pins: <version source>` as well as `lists: <glob>`.

Related: extends P2's name-based warning; P2's planned `shared_test_paths` would cover registry tests by default.

## 17. Owner commits during a run race the integrator

The integrator never pulls, so an owner push during a run is safe only in the gap after `w<w>_integrate` pushes and before the next wave's `w<w>_sync` starts (one gate's length, often under a minute). A push outside the gap makes the integrator's push fail, or is missed until the next sync. In the 2026-12-18 build the owner made three such mid-run commits (a plan revision and two parts of a cross-session request), and two landed with seconds to spare.

Proposed (pick one):

* **Owner hold:** `w<w>_sync` waits, up to a bounded timeout, while an owner-hold marker exists (`<status_dir>/<run_id>/owner_hold`, or a job parameter the monitor can set), and reports the wait. The owner creates the marker, commits, and removes it.
* **Integrator rebase:** the integrator fetches and rebases onto the remote before it pushes, failing only on a real conflict (reported with the paths).
* Either way, document the safe window in the README until it ships, and relate it to P6 (`blackout_windows`).

## 18. Authorizations drift between the manifest and the job

Session scope and gate text are read from `waves.json` at run time, but `authorizations` are rendered into the job's `for_each` task inputs at setup. In the 2026-12-18 build the owner revised a session's deploy reason in the manifest between runs. The session read the new scope, but its prompt kept the old authorization text until the next setup run, and nothing reported the difference.

Proposed:

* `find_incomplete_sessions` (or the wave gate check) renders each session's authorizations from the current manifest, compares them with the task inputs of this run, and warns: `session <id>: authorizations differ from the job (re-run setup)`. Fail instead when an authorization was **added** in the manifest but is missing from the job (the session would be refused).
* Document in the manifest schema which fields need a setup re-run (task graph, authorizations, inputs) and which are read at run time (scope, gate text, context).

## 19. Gate checks that pass on empty or not-yet-registered evidence

Two gate-design gaps in the 2026-12-18 build:

* A wave's gate ran `EXPLAIN` on dashboard datasets against the **registered** metric views, but a session in the same wave changed the view definitions and re-registration was planned five waves later. The gate failed until the owner registered the views by hand.
* A gate required "one row per KPI tile". The dashboard generator produced no tile of the kind the reader counts, so zero rows met the check, and the agreement rate over zero tiles was 1.0. Three sessions had each built one part (generator, reader, tagged questions), and none tested the feature end to end.

Proposed (planner skill and gate guidance):

* A check on registered or deployed state comes after the session that registers or deploys it, or that wave registers first, or the check reads the committed definitions instead.
* "One row per X" also states the expected count or requires at least one X. A rate or ratio over zero items is reported as "not tested", never as a pass.
* When a feature spans sessions, one session owns an end-to-end acceptance test on the example data, and its gate names that test.

Done 2026-12-19: planner skill Step 3 gate rules "No checks that pass on nothing", "Registered state after registration" and "One end-to-end test per cross-session feature" (the same rules were already in the planner's SDK section; they now apply to every project).

## 20. Monitor cannot read its UC skill, silently

In the 2026-12-15 consumer build the level-4 monitor could not read the monitor skill published to Unity Catalog, and it followed the repository copy instead. The run went on, but the owner could not tell which skill version the monitor was following, and the cause was unconfirmed at the time (found 2026-12-19: the CLI path and the profile's OAuth scopes, not the UC grants; see below).

Proposed (extends P4's start checks):

* Section 0 of the monitor skill also reads the published skill (and its version or commit) at start, and reports in the first message which copy is in effect: `UC skill <name>@<version>`, or `repository copy at <commit>: UC read failed with <error>`.
* The requirements doc lists the exact scopes and grants the monitor's principal needs to read UC skills, and the setup or credential check verifies them.

Done 2026-12-19 (first bullet): monitor skill section 0 step 6 reports which copy is in effect (UC skill matching or differing from the repository at a commit, or the repository copy with the exact UC read error). Done 2026-12-19 (second bullet, docs): `docs/plans/2026-11-03_devin-monitor-requirements.md` now says the CLI profile needs `files` whenever setup publishes the monitor skill, gives the `dbfs:` read command and both failure texts in the grants row, and adds acceptance check 8 (the skill read succeeds at start). Still open: no setup or credential check verifies the scope automatically (pair with P4).

Causes found 2026-12-19 (two, the first hiding the second):

1. **Path.** The skill's own command `databricks fs cat /Skills/<catalog>/<schema>/genie_build_monitor/SKILL.md` had no `dbfs:` prefix, so the CLI read `/Skills/...` as a local path and failed with `file does not exist` before any API call. The monitor skill (intro and section 0 step 6) now uses `dbfs:/Skills/...`.
2. **OAuth scope.** With the `dbfs:` form, the read reached the Files API and returned HTTP 403 Forbidden: the monitor's CLI profile requested `scopes = jobs,workspace`, without `files`. Adding `files` (`scopes = jobs,workspace,files`, same principal and secret) made the read succeed; `databricks current-user me` still returned the monitor principal.

The grants were never the problem: the monitor's principal held `USE CATALOG`, `USE SCHEMA` and `READ_VOLUME` on the skill (effective permissions) throughout. The monitor skill intro already said the read "needs the `files` OAuth scope", but the path error hid the missing scope.

## 21. Re-runs repeat one-time side effects

A fresh run (item 13) or a re-run session starts again from the plan, and the runner skill has no input for what an earlier run of the same session already did. In the 2026-12-18 build a release session published version 0.2.0, then ended `blocked` on two unowned version pins (item 16). The fresh run re-ran the session from the start: it redeployed, which rebuilt the wheel with new zip timestamps (the build was not byte-reproducible), and ran the release job again. The job's "a published version is never changed" check compares whole-file sha256, so it refused the identical-content rebuild, and the wave failed a second time. An earlier session in the same build improvised the missing step and read the earlier run's status by hand ("prior run read").

Proposed:

* **Runner skill (now):** before any side effect (publish, release, register, deploy, start an eval), check whether the target already holds the result, and record each completed side effect in `progress.done` with its evidence (path, version, sha, run id).
* **Planner skill (now):** plans for publish or release steps say how a repeat is detected ("already published with identical content") and require such guards to compare content, not bytes, unless the build is proven byte-reproducible (fixed `SOURCE_DATE_EPOCH`, pinned build backend).
* **Job (with P1's interim mode):** a fresh run passes each re-running session the prior run's status file (`prior_status` input, for example from `skip_passed_from_run=<run_id>`), so `blocked` sessions resume from `progress.done` instead of from scratch, and passed sessions are skipped.

Done 2026-12-19 (runner and planner parts): runner skill "All modes: one-time side effects" (check the target first, reuse instead of repeating, compare contents not bytes, record evidence in `progress.done`) and planner tip "One-time side effects are guarded". Done 2026-12-23 (`prior_status` input, owner chose the seed file over a new runner parameter, all four non-pass statuses): in a skip-passed fresh run, `reuse_check` copies an earlier `blocked` / `fail` / `error` / `in_progress` status file to `status_dir/<run_id>/<session_id>.prior.json` with `prior_from` (`prior_seed_decision`, `prior_seed`, `prior_seed_path` in `session_status.py`; task value `prior_seed`). Runner skill "Prior status seed": read it before the provisional status file, re-check each `progress.done` step against its target before skipping it, start from the recorded cause, count only this run's converge attempts, copy `prior_from`. The gate, ledger and `prior_run_files` only read `<session_id>.json`, so the seed is never a status. Tests: `tests/test_prior_seed.py`.

## 22. SDK and library build practices

Projects that ship a versioned package (a wheel, a CLI, templates or skills that other projects install) hit the same failures in one consumer SDK build: a version bump blocked by pins in other sessions' files (five registry or pin tests in one build), a release check that refused an identical rebuild because the wheel build was not byte-reproducible, a fresh run that repeated a publish, a cross-session feature whose parts passed separately while the whole did not work, and an evaluation that outlived its session. Items 14, 15, 16, 19 and 21 cover the framework mechanics; this item collects the planning rules and adds the release-specific checks no other item has.

Proposed:

* **Now (planner skill, drafted):** the "SDK and library builds" section of `src/skills/genie-build-planner/SKILL.md`. It covers:
  * versions and releases: one version source, reproducible builds, publish once with content-based repeat checks, test the published artifact, one release session, recorded side effects;
  * tests and ownership: registry tests go with the items they list, default-on generator features prove the old output when switched off, clean test copies;
  * features across sessions: one end-to-end acceptance test, no checks that pass on nothing, registered state after registration;
  * evaluations: estimate and split, waiting is `in_progress`, versioned benchmarks;
  * running and distributing: repair over fresh run, consumers wait for the release, outputs tools cannot write.
* **Later (manifest and validator):** an optional `release` block, for example `{"version_source": "pyproject.toml", "version_pins": ["<glob or path>", ...], "session": "<release session id>", "artifact": "<build output glob>"}`. `validate_manifest` warns when a file in `version_pins` is owned by a session other than the release session, or when the release session does not own `version_source`.
* **Later (gate helpers):** two built-in checks the release wave's gate can name:
  * `version_consistent`: every pin equals `version_source`;
  * `artifact_reproducible`: build the artifact twice in a clean copy and compare bytes, or contents when the project opts out of byte reproducibility.
* **Later (consumer waves):** a consumer wave (a child build, an example install) can declare `requires_release: "<version>"`, checked before its sessions start. Build it with item 11 (machine-checked wave preconditions).

Not proposed: a framework-owned release job. Release steps stay in the project (its own bundle and checks); the framework only plans, checks and records them.

## 23. Owner authorizations vs runner guardrails: which wins

The runner skill forbids dropping objects the session did not create. In a 2026-12-15 build, a spike session's owner authorization explicitly approved dropping 51 named scratch views created earlier in the same build. The session followed the object-specific approval and limited the DDL to exactly those views, but recorded the tension and asked the framework to state which rule wins.

Proposed:

* **Runner skill:** state the precedence. An owner authorization that names the exact objects (or a pattern scoped to this build's own resources) overrides a general guardrail for those objects only. General or unnamed wording never does, and hard platform protections (`protected_resources`, P6) always win.
* **Planner skill:** destructive authorizations name the objects (list, or schema plus prefix created by a named earlier session) and say why. The session records each object it acted on in `assets_changed`.

Done 2026-12-19: runner skill "Which rule wins" paragraph (guardrail 2 and the Approvals paragraph now point to it) and planner tip "Destructive authorizations name the objects". There is no `protected_resources` field yet (P6); until then "protected" means what the manifest or plan marks protected, plus production targets, permissions, grants and secrets.

## 24. Self-checks that read a parallel session's files see mid-edit snapshots

In a 2026-12-18 build, a session's own pytest run read the manifest file of a scaffolded kit that a parallel session in the same wave was editing. It failed on a wave title the other session had just changed. On an earlier copy it also warned about a missing run approval, a warning that did not come back on a fresh copy (probably a mid-edit snapshot). The session spent time on a failure that was not its own, and recorded requests for the parallel session.

Proposed:

* **Planner rule:** a session's self-checks read only its owned paths, or files no session in the same wave edits. Tests whose inputs a parallel session owns run in the wave gate, after integration, not in the session.
* **Validator (later, with P2 and item 16):** warn when a session in a wave owns tests that read files owned by another session in the same wave (by name or by an explicit `test_inputs` field).

Done 2026-12-19 (planner rule): planner tip "Self-checks read only stable files". Still open: the validator warning.

## 25. No reference for known platform limits

Planners and sessions rediscover the same platform limits build after build, and the limits change under them. Examples from builds 1 and 2:

* The Databricks CLI cannot run from serverless notebook shells (web terminal only).
* Session tools cannot write dashboard `.lvdash.json` objects in a Git folder (item 4).
* `bundle destroy` and deletes are blocked for unattended sessions.
* An unchanged Genie agent file is not rewritten on deploy.
* A Genie evaluation runs about one question per minute (item 15).
* The Genie agent data-source limit was documented as 30 in a template README when it is 50. A session found it, and the owner corrected it.

Proposed:

* A framework reference file (for example `docs/design/platform-limits.md`): one row per limit with what it blocks, the workaround, the planning rule, and the date and build that last verified it.
* **Planner step:** before writing plans, read the reference and copy the rows that apply into `context_files` or the plans. Limits older than a set age, or used for a gate, are re-verified by a spike session.
* Build observations of type "platform limit" are copied into the reference (item 26).

## 26. Build lessons reach the framework only by hand

A consumer build records skill gaps, template fixes and platform limits in its own observations file, and a final docs session consolidates them. Lessons that belong to the framework (planner, runner, integrator, monitor, job notebooks) reach this backlog only if the owner triages them by hand. In build 2 that took several owner passes and added backlog items 14 to 22. Session requests have no target for "the framework".

Proposed:

* **Request schema (item 5):** allow `to: "framework"` with a `component` (planner, runner, integrator, monitor, job). The integrator lists framework requests in its wave summary, and `build_verdict` (with the item 12 ledger) collects them for the build.
* **Planner rule:** every build plans a final observations session whose file has a framework tag (or a separate framework table) and a gate that checks one row per reported item. The owner copies framework rows to this backlog, citing the build.
* Platform-limit rows also go to the item 25 reference.

Related: item 31 sends monitor lessons through the same `to: "framework"` route.

## 27. Plan text and authorizations are checked in one direction only

Setup warns when a plan's scope mentions a run with no `jobs.run_now` authorization. It does not warn in the other direction. In a 2026-12-18 build a plan's scope said "files only, deployment happens in another session", while the manifest gave that session `bundle.deploy`, and a session in the next wave had to point out the mismatch.

Proposed:

* **Setup warning:** for each session with a side-effect authorization (`bundle.deploy`, `jobs.run_now`, `uc_skills.publish`, destructive actions), warn when the plan's Scope or Tasks never mention that action or its target, or say the opposite ("files only", "no deploy").
* **Planner rule:** a plan's Scope names every side effect its authorizations allow, and nothing more.

Done 2026-12-19 (planner rule): planner tip "Scope names every side effect, and only those". Still open: the setup warning.

## 28. Monitor test edits that change what a test asserts

In the 2026-12-18 build the level-4 monitor unblocked a session with a commit to a test file no session owned. It replaced an assertion that a build-1 example config has no `features` block with a narrower conditional check (if the block exists, a named preview must not be `apply`), and dropped `cfg.features is None` from another assertion. The change was reasonable and the build continued. But only guardrail 5 ("smallest change") governed it, and a monitor that makes a failing test pass by weakening it is the failure mode the owner most needs to see. A second monitor commit only bumped two version pins, a different kind of test edit.

Proposed (monitor skill, section 6):

* Classify every test edit:
  * **pin update**: a literal that tracks a value the build changed on purpose (a version, a count after an item was added);
  * **assertion change**: what the test checks is different.
* A pin update is a normal level 3-4 fix.
* An assertion change quotes the old and new assertion in the report and the commit message, says why the old check no longer holds, and keeps an equal or stronger replacement check.
* Removing a check without a replacement is a stop condition (guardrail 9): escalate with the diff.
* Code review (section 7) lists assertion changes separately from other monitor commits.

Done 2026-12-19: monitor skill section 6 step 2 "Test edits" (pin update vs assertion change; removing a check without a replacement is a stop condition) and section 7 lists assertion changes separately.

## 29. Monitor commits carry the owner's identity

Both monitor commits in the 2026-12-18 build were authored as the owner. Only the `monitor:` message prefix marks them. Guardrail 8 asks for the monitor's own Git identity "if you have one" and a `Build-Run:` trailer, but nothing checks either, so `git log --author` and blame credit the owner with changes the owner never reviewed.

Proposed:

* **Section 0 (start):** report which author name and email commits will use. When it is the owner's, say so in the first message.
* **Guardrail 8:** make the trailers required: `Build-Run: <run_id> wave <w>` and `Monitor-Session: <id>`, plus `Co-authored-by` when the author is the owner.
* **Integrator and code review:** list commits with a `monitor:` prefix or `Monitor-Session` trailer as monitor commits.
* Pair with P4's credential checks.

Done 2026-12-19 (monitor parts): section 0 step 7 reports the commit identity, and guardrail 8 makes the `Build-Run` and `Monitor-Session` trailers required; section 7 lists monitor commits by prefix or trailer. Owner decision 2026-12-19: no `Co-authored-by` trailer (removed from guardrail 8 and section 0 step 7); the `monitor:` prefix and `Monitor-Session` trailer identify monitor commits. Still open: the integrator listing monitor commits in its wave summary.

## 30. Escalation channel not checked at start

The monitor skill already supports out-of-band escalation (`escalation_channel` with `owner_slack_user_id`: the report is posted in a Slack thread mentioning the owner, in `native_sync` or `poll` mode). In the 2026-12-18 build, an escalation posted at 18:23 UTC had no owner response for about five hours, and the build stood still. Whether that build's monitor had an escalation channel configured was not checked. Either way, nothing at start tells the owner whether escalations will reach them outside the session chat.

Proposed:

* **Section 0 (start):** state the escalation route in the first message: `Escalations: Slack <channel> mentioning <owner>` or `Escalations: session chat only (no escalation_channel)`, and post a test message to the channel when one is set.
* **Level 4 without a channel:** warn in the first message that unanswered escalations will stall the build, and recommend setting one.
* **Reminder:** in `poll` mode, one reminder mention after a set time (for example half of `max_wait_hours`) with the same options.

Done 2026-12-19: section 0 step 8 reports the escalation route and posts a test message when a channel is set; guardrail 10 adds the level 4 no-channel warning and, in `poll` mode, one reminder at half of `max_wait_hours`.

## 31. Monitor lessons stay in the monitor's own notes

Twice in the 2026-12-18 build the monitor said it had saved a lesson ("prefer a repair over a fresh run when a gate needs an artifact started after the run start") in its own notes. Neither the owner nor the next monitor session can read those notes. The lesson reached the framework only because the owner wrote it into this backlog (item 14).

Proposed:

* **Monitor skill:** a lesson that changes how the monitor decides goes:
  * into the hand-off file (P5), so the next monitor session reads it;
  * into the escalation thread or final report as a `to: "framework"` request (item 26), so the owner can turn it into a skill change.
* Private notes are fine as a cache, never as the only copy.
* The final report lists lessons learned during the build.

Related: build with item 12 and P5 (one hand-off file) and item 26 (`to: "framework"` route).

## 32. Level 5 monitor: decide for the owner within a written policy

Levels 1-4 grow the monitor's **actions** (report, repair, fix, run). Most escalations in the 2026-12-18 build were not missing actions but owner **decisions**:

* accept a published artifact whose contents match the source;
* add a clarifying note to a plan;
* re-run setup after a committed manifest edit;
* run a named registration job;
* clear an owner stop whose precondition is met;
* choose among design options.

Level 5 would let the monitor make some of these decisions under a written policy, without widening its permissions.

Proposed:

* **Decision policy in the manifest** (for example `owner_policy`), a list of allowed decision kinds, each with a limit per build:
  * `accept_identical_artifact`: content-identical republish;
  * `plan_clarification`: plan or manifest text edits that do not change `owned_paths`, scope, waves or authorizations;
  * `rerender_setup`: setup that only re-renders committed changes;
  * `run_named_job`: jobs listed by name;
  * `clear_owner_stop`: an owner stop whose precondition is machine-checked (items 11, 22);
  * `default_after_hours`: take the recommended option after N hours without an owner answer.
  * Anything not listed escalates as at level 4.
* **Only reversible decisions default.** Each decision kind is marked reversible or not. A timeout default applies only to reversible kinds, and design choices default only when the policy names them.
* **Decision log in Git** (with item 10): every level-5 decision records the options, the evidence (file and line), the option taken, and how to undo it. It is posted to the escalation channel (item 30) so the owner can veto after the fact.
* **Limits that stay at level 5:**
  * no merge or push to `main`;
  * no destroy or recreate;
  * no permissions, grants, secrets or groups;
  * no production targets;
  * no assertion removed without a replacement (item 28);
  * the build-level budget (item 12).
* **Shadow mode first:** at level 4, the monitor also writes what it would have decided at level 5 for each escalation. The owner compares those with their actual decisions over at least one build before enabling level 5.

**Go-live per policy kind (owner, 2026-12-23; replaces item 37 Q3 "live from the first build").** Shadow data is sparse per kind (seven bakehouse3 rows from one build), and the bakehouse3 findings (items 40-42) are the cases a measured gate keeps in shadow, so each kind is gated on its own:

* The Genie monitor ships at level 4 with `level5_mode: shadow` for every kind.
* A kind is **eligible** when its shadow record passes the gate. Proposed numbers (owner to set): at least 5 shadow decisions, the shadow option matches the owner's decision in at least 90 % (code scorer), an MLflow evidence judge (`make_judge`) passes at least 90 %, and no disagreement on an irreversible decision.
* Only the owner switches an eligible kind live in `monitor_policy`; the monitor never does. Irreversible kinds and `default_after_hours` always need an explicit owner decision, whatever their record.
* Devin's shadow rows (bakehouse3; to arrive with the GOMK SDK Build 2 results) and the Genie monitor's shadow entries form one labelled set.
* A later disagreement or owner veto on a live kind returns it to shadow.

Prerequisites, because each one is a level-4 gap that level 5 would make more costly:

* item 7 / P1: a repair re-runs blocked sessions (done 2026-12-22);
* items 14 and 21: a fresh run keeps finished evidence and does not repeat side effects (14 done for repairs with session jobs; 21 done 2026-12-23: rules plus the prior status seed for a non-pass prior status);
* item 12 / P5: build ledger and budget (done 2026-12-21);
* item 23: authorization precedence (done 2026-12-19);
* item 28: test edits (done 2026-12-19);
* item 30: escalation reach (done 2026-12-19);
* P6: `protected_resources` and `blackout_windows` (done 2026-12-22);
* item 33: the monitor can read the build Git folder (done 2026-12-22).

State 2026-12-23: every item in this list is done (item 21's `prior_status` input as a seed file). Before shadow mode still: the framework branch chain merged to `main` (owner merges), every consumer instance redeployed and set up from it (bakehouse3 first), and one level 4 build with shadow decisions recorded.

## 33. Monitor cannot read the project's Git folder

Setup grants the `monitor_principal` its `monitor_job_level` on the build job and read access to the monitor skill, but nothing on the Git folder that holds `build_root`. A Git folder created by the owner has only the owner and `admins` in its ACL. The monitor then cannot read the manifest, the status files under `.build-status/<run_id>/` or session summaries, so it cannot diagnose a failed wave; the failure is quiet: `workspace get-status` still succeeds, but `workspace export` says the path does not exist and `workspace list` returns an empty list.

Evidence (2026-12-19, a consumer's customer-path child build): the level 4 monitor's start checks passed and it started the run, then found it could not read `build_root`. The owner granted `CAN_READ` on the Git folder by hand; the monitor confirmed with an export of the manifest and a listing of `.build-status/`. The consumer's main build folder had the grant from an earlier manual step, which is why the gap stayed hidden.

Proposed: **adopt**.

* **Setup:** when `monitor_principal` is set, grant it `CAN_READ` on the Git folder that contains `build_root` (`PATCH /api/2.0/permissions/repos/<repo_id>`, `service_principal_name` = the application id), or report an `action` with the exact command when the setup identity cannot manage that folder's permissions.
* **check_prereqs / monitor start report:** prove read access with an export of `<build_root>/<manifest_path>` as the monitor identity (not `get-status`, which passes without access), and stop before starting a run if it fails.
* **README / usage:** list the grant next to `monitor_job_level` until setup does it.

Done 2026-12-22 (owner confirmed adopt with the plan; Q1: setup grants it itself). `monitor_grants.py` walks up from `build_root` to the Git folder, keeps any read-or-higher level the principal holds (direct, group or inherited) and otherwise PATCHes `CAN_READ`; setup reports `monitor_grants.git_folder`. The monitor skill's section 0 step 10 exports the manifest as the monitor before acting. Live check on scratch instance `-p6-e2e` with a non-admin SPN: a `run_as` probe could not export the manifest before setup (`ResourceDoesNotExist`) and could after it; a second setup run reported `already_held`.

First built 2026-12-20 on `mg-genie-build-waves-setup-checks` (session summary `docs/sessions/2026-12-20_setup-checks-items-33-34.md`) with `folder_*` helpers in `monitor_grants.py`, a summary key `monitor_git_folder` and a monitor start step 8. The 2026-12-23 merge of `mg-genie-build-waves-genie-one` into `mg-genie-build-waves-level5-prereqs` kept the 2026-12-22 code above and dropped those helpers, the key and the step. It kept the check built with them for build-2 observation 16 (framework part): in `git` / `hybrid` workflows setup checks that a `.gitignore` between the Git folder root and `<build_root>/<status_dir>` ignores the status folder (`gitignore_check.py`, Git's rules: anchoring, negation, `**`, ignored parent folders; tests in `test_setup_checks.py`) and reports `status_dir_ignored` with the line to add when none does. The scaffold change (write a project-root `.gitignore`) stays an SDK request.

## 34. Published UC skills that Genie Code cannot load

Setup publishes the runner, integrator and monitor skills to `<skills_catalog>.<skills_schema>`, and the thin prompt says "Load and follow the `<fqn>` UC Skill exactly. If you cannot load it, read and follow `<skills_dir>/<skill>/SKILL.md` instead." In the bakehouse2 child build (2026-12-19..20, schema `hls_fde_dev.dev_matthew_giglia_ontology_sdk`) every session summary reports "skill file not found" for the runner skill (and for the SDK skills in the same schema) and follows the workspace copy. Setup reported all three skills published, and nothing else notices.

Evidence (2026-12-20):

* `GET /api/2.1/unity-catalog/skills/<fqn>`: the child's runner skill and the SDK's `ontology_*` skills exist and are finalized (runner finalized 2026-12-19 08:24 UTC, SDK skills 2026-12-20 00:46 UTC).
* `readSkillFile` in an interactive Genie Code session as the same user: `skills/hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner/SKILL.md` and `...ontology_sdk.ontology_tuning/SKILL.md` are not found; `skills/hls_fde_dev.dev_matthew_giglia_build_waves.genie_build_session_runner/SKILL.md` (the copy build 1 sessions loaded in November) and a skill in another schema load.
* So the cause is not the skill name (a unique SDK skill fails too) and not publishing.
* **Cause confirmed (2026-12-20, interactive):** a skill published through the API appears under Customizations > Skills as "Your skill" with its toggle **Disabled**, and Genie Code loads only enabled skills. The owner enabled `ontology-domain-research` (not used by any remaining wave of the running child build); `readSkillFile` then loaded it by fqn and by bundle name, while `ontology_tuning` (still disabled) stayed "not found". The child's runner, integrator and monitor skills are also listed as Disabled; the `..._build_waves` copies that load were enabled earlier by hand. No public API to enable a skill was found. Not yet checked in a job task (sessions run as the same user, so the same setting is expected to apply).
* **No enable/disable API, public or internal (searched 2026-12-20):** the API catalog has none; the workspace settings metadata has only feature flags (`genie_uc_skills`, `genie_code_job_task`, ...), not per-skill toggles; no toggle state is stored in `~/.assistant/`; guessed internal paths (`/api/2.0/assistant/skills`, `/api/2.0/genie-code/skills`, `/api/2.1/unity-catalog/skill-installations`, ...) return 404. The toggle is per user, not per session. The Skills MCP server (`/ai-gateway/skills/`, JSON-RPC) has `load_skill`, `get_skill_files`, `list_skills`, `create_skill`, `update_skill`, `delete_skill`, but no enable tool.
* **But the published text is readable without the toggle:** for the still-disabled `ontology_tuning`, both the Skills MCP `load_skill` (`full_name` = fqn) and the Files API (`/Skills/<catalog>/<schema>/<skill>/SKILL.md`) returned the full SKILL.md.

Why it matters: sessions follow whatever `SKILL.md` is at `skills_dir` when they run, not the published text. For an instance source-linked to a live checkout (the child reads `mbp/genie-build-waves/src/skills/...`), an edit there reaches running sessions at once, and the published copy, which setup and the monitor treat as the reference, is never used.

Proposed: **adopt**.

* **Confirm in a job task:** one session (or the smoke automation) after enabling the runner skill reports that it loaded the UC copy.
* **README / setup summary:** after the first publish, the `run_as` user enables the runner and integrator skills in Customizations > Skills (a skill another identity runs as cannot be enabled this way; check the job's `run_as`); setup prints that as an `action` naming the skills. Enable them between runs, not during one: sessions switch from the workspace copy to the published text.
* **Built 2026-12-20:** `src/notebooks/skill_prompt.py` (`published_skill_path`, `mcp_load_code`, `files_load_code`, `skill_source_lines`), used by setup's `thin_prompt`; `tests/test_skill_prompt.py` (9 tests, including running the generated MCP code against a fake client); the generated MCP and Files lines also ran against the real skill (30,888 and 30,807 chars, file text inside the MCP text).
* **Preferred fix, no toggle needed:** change the thin prompt's fallback from the workspace `skills_dir` copy to the published copy: "If you cannot load it, read `/Skills/<catalog>/<schema>/<skill>/SKILL.md` with the Files API (`WorkspaceClient().files.download`) and follow it; only if that fails, read `<skills_dir>/<skill>/SKILL.md`." Sessions then follow the text setup published, not a live checkout. Two fallbacks, in order: the Skills MCP `load_skill` (JSON-RPC `POST /ai-gateway/skills/`, `tools/call`, `full_name` = fqn; skill text in `result.content[0].text`, after a `[Loaded <fqn>]` header line), then the Files API.
* **Spike passed 2026-12-20 (scratch job 1038307725269540, run 986577006157242, 60 s, conversation 159535215547588):** a Genie Code job task with a prompt in this fallback form, aimed at the still-disabled `ontology_tuning`, recorded: own skill loading `fail` ("Skill file not found", which also confirms the cause in a job task), MCP `load_skill` `ok` (26,247 chars, `[Loaded ...]` header), Files API `ok` (26,177 chars, sha256 `17770fb9...74a1`, contained in the MCP text), front matter `name: ontology-tuning`. Lengths and hash match an independent read. Untested: following the loaded text through a real session (the probe only read it), and a service principal `run_as`.
* **Real session passed 2026-12-20 (MCP as the main method):** scratch project `/Users/matthew.giglia@databricks.com/scratch/spike-skill-mcp` (workspace mode, one `edit` session owning `out/**`), automation `genie_code/tree/159535215547607/scheduled_insights/3acd754c76fb413895236b5f6c628671` whose prompt loads the runner skill (`...ontology_sdk.genie_build_session_runner`, still Disabled for the user) through MCP `load_skill`, then Files API, then the workspace copy. Run 486829603848010 (161 s, as the owner): status `pass`, check `skill_source` = `mcp:<fqn>`, `out/skill_inventory.md` with `count: 10` and a table of the 10 skills the API lists, session summary and status file in the runner's format, no other files. So a session follows a skill loaded through MCP, and skills need not be enabled per user.
* **Service principal `run_as`: blocked before the session starts.** Run 501366675385289 (job `run_as` = `hls_fde_admin`, which holds ALL_PRIVILEGES on the skill and CAN_MANAGE on the folder through `admins`) failed at once: "The job's run-as identity doesn't have Can run permission on this Genie Code task. Ask the task's owner to share it with that identity". The Permissions API has no object type for Genie Code automations (28 types; the automation's tree id is not a file, notebook, directory or genie object), and no sharing endpoint was found. Setup needs one of: share each automation with the `run_as` principal (UI only so far), or create the automations as the `run_as` principal. The Genie Code scheduled-tasks docs say scheduled tasks cannot be shared with other users; the owner decided (2026-12-20) to assume sharing will not work. Recorded in the README ("Build jobs run as the automation owner"). * **SPN-owned automation passed 2026-12-20 (owner-approved test):** a 1-hour OAuth secret for `hls_fde_admin` (deleted right after; never printed or stored) was used to create automation `genie_code/tree/159535215547661/scheduled_insights/03336c21d1b842e59fb6ff4f1eb7a42d` as the service principal, with the prompt setup now renders (`skill_prompt.skill_source_lines`). Job run 893191180804752 with `run_as` = that principal: SUCCESS in 141 s, status `pass`, `skill_source` = `mcp:<fqn>`. The session found run 486829603848010's summary from the same day, treated itself as a retry and re-validated the inventory (10 = 10 = 10) instead of rewriting it; it created its own status file. So a service principal build works when the principal owns the automations. Simplest route, no secret: run the setup job as the same service principal as the build job, so setup's `current_user` creates them (not yet tested). Recorded in the README. The scratch job is back on the owner's `run_as`.
* **Setup as a service principal passed end to end 2026-12-20 (no secret):** scratch instance created with the Jobs API from the three job YAMLs (the deploy script's CLI refuses on serverless, and the Genie Code CLI tool's cache rules it out), code from `mg-genie-build-waves-setup-checks`, skills schema `hls_fde_dev.scratch_gbw_spn`, all three jobs `run_as` = `hls_fde_admin`: build 831251903845123, smoke 380289582519774, setup 45558022471052. Setup run 1101858834345861 SUCCESS (120 s): published 3 skills (published runner SKILL.md byte-identical to the branch file), created 4 automations as the principal, patched both jobs (their `run_as` kept). Smoke run 581639651747373 SUCCESS, 2/2 iterations `smoke_ok session_id=A/B nonce=8ba6a54e`. Build run 1039653902770992 BUILD_PASSED (321 s); session status `pass`, runner `skill_source` = `mcp:hls_fde_dev.scratch_gbw_spn.genie_build_session_runner`, integrator gate `skill_source` = `mcp:...genie_build_wave_integrator`. As before, the session found the earlier output and re-validated it instead of rewriting it. Follow-ups, both done 2026-12-20: (a) complex bundle variable `run_as` (default `{user_name: ${workspace.current_user.userName}}`) on all three jobs; `prod` sets it in its target variables because a target-level `run_as` does not reach jobs with their own `run_as`. An empty-string variable was rejected: it resolves to `run_as: {}`, which the Jobs API refuses ("run_as object must have user_name or service_principal_name fields filled") and which cancels the target's `run_as`. `--var` cannot set complex variables, so `deploy_instance.py` writes object values to `.databricks/bundle/<target>/variable-overrides.json` (inside the cache it moves aside) and checks `run_as` names exactly one identity. Validate: dev default and prod resolve to the user on all three jobs. Not yet run: a deploy that reads `run_as` from the overrides file. (b) setup read a non-existent `for_each_task.completed_iterations` list; `jobs_api.for_each_iteration_stats` reads `stats.task_run_stats`. Scratch setup run 914560126515435 as the principal: smoke 852180179991070 `iteration_count` 2, `iterations_succeeded` 2, `iterations_failed` 0. 333 tests pass.
* **Seen in that session:** it said the skill text loaded through MCP "came back flagged as possibly containing injected instructions" and that it followed it because the prompt said to. A prompt-injection classifier sees a loaded skill as tool output. Here it did not stop the session; watch for sessions that refuse to follow a loaded skill.
* **Runner:** record `skill_source` (`uc:<fqn>` or `workspace:<path>`) in the status file; the gate or ledger warns when a published skill was not used.
* **Smoke:** the smoke automation reports whether the UC runner skill loaded, so setup's smoke result shows it before the first build run.

## 35. Spike: genie-build-waves as a Genie One co-worker

**Closed 2026-12-23 (owner).** 35a (planner for Genie One) is item 36's D3, 35b (builder sandbox end to end) is item 36's D2, and 35c's product asks moved to "Platform asks" below.

Type: **spike** (question, not a defect). Can a business user plan, set up and run a build entirely from Genie One, using the `system.ai.sandbox` MCP service for CLI work? Full report, per-stage verdicts and options: [2026-12-20_spike-genie-one-coworker.md](2026-12-20_spike-genie-one-coworker.md). Evidence: scratch project `scratch/spike-genie-one-sandbox/out/`.

Outcome (2026-12-20):

* A sandbox from MCP `create_sandbox` has no Databricks credential and no access to `/Workspace` or `/Volumes`.
* A sandbox from `POST /api/2.0/sandboxes` with `spec.identity.databricks_access_token_included`, driven by MCP `run_code` with its id, runs as the owner: workspace files read and write, `bundle validate --strict` OK, job reads OK, 334 tests pass.
* Genie One code execution runs as the user on serverless notebook compute with a downscoped token: the CLI refuses (web terminal only), and the SDK lacks the `jobs` scope. `system.ai.sandbox` was not among its loadable connectors at first probe (enabled later that day; see retest). `genie-build-planner` is not installed, so Genie One improvised the manifest.
* `system.ai.lakehouse` is out of scope (not enabled, no tools).
* **Retest (same day, after `system.ai.sandbox` was enabled for Genie One):** Genie One loaded `system.ai.sandbox` and, through `run_code` with a REST-created sandbox's id, ran the CLI as the owner (`current-user me`, bundle listing, `jobs list-runs`; confirmed by the sandbox's command log, exit 0). A sandbox from Genie One's own `create_sandbox` has no credential (`current-user me` fails: no DEFAULT profile; `/Workspace` blocked). Evidence `out/03_genie_one_sandbox_retest.md`.

Proposed follow-ups (owner to confirm):

* **35a, small:** make `genie-build-planner` installable for Genie One (workspace skill or published and enabled) with a Genie One note: no CLI in Genie One's own code execution, so CLI work goes to a builder sandbox (35b).
* **35b, next:** option B end to end: a way to create a builder's sandbox with a token, then from Genie One `bundle validate`, deploy a scratch instance and `jobs run-now` the smoke job; settle token lifetime and who may drive a sandbox. Option C (custom UC MCP service on Databricks Apps) is the fallback.
* **35c, watch:** product asks: credentials for MCP-created sandboxes (and their visibility in the Sandbox API), API scopes for Genie One code execution, an API to enable a published skill. (`system.ai.sandbox` in Genie One: done 2026-12-20.)

## 38. Integrator `git push` is not approved in its prompt

Numbered 34 until the 2026-12-23 merge with `mg-genie-build-waves-genie-one`, whose item 34 (published UC skills that Genie Code cannot load) was added first.

In `git` and `hybrid` workflows the integrator commits the wave and pushes `branch`, but the push is asked for only in the file the agent reads (`genie-build-wave-integrator/SKILL.md` steps 4 and 7). The prompt carries no approval for it:

* `waves_manifest.INTEGRATOR_PARAMS` has no `authorizations` entry (`RUNNER_PARAMS` starts with it).
* `setup_build_waves_job` `thin_prompt` puts `{{authorizations}}` first only when that parameter is listed, so the integrator prompt is "load the skill" plus five parameters.
* `authorizations.ACTIONS` has no push action, so adding the parameter alone would render "none beyond this session's scope".

`authorizations.py` records the rule this breaks: Genie Code job tasks auto-approve, a classifier blocks actions outside the prompt's scope, and in the 2026-11-15/16 tests approval text in a file the agent reads was refused 3 of 3 times. The integrator push is the one side-effecting step every git or hybrid build depends on that only a file asks for.

Evidence (2026-12-21, a consumer's customer-path child build): in two consecutive runs the wave 5 integrator made its commit, then reported that the execution safety check blocked `git push`. It recorded `push: blocked` in the wave gate file with a high-priority owner request and ended SUCCESS; the gate passed, so nothing failed. The commit stayed local until the next wave's integrator push (same prompt, same run) carried it, or the owner pushed it. Other integrator pushes in the same build went through, so the block is intermittent; in the next two runs the wave 6 integrator, refused on `git push`, pushed with the Git folder push-only tool and confirmed the remote matched, while the run 5 wave 5 integrator did not try another route. The outcome depended on the agent's choice; the missing approval explains why a refusal can happen, not which runs it hits. The classifier's reasoning is not visible, so this is the likely cause, not a proven one. Cost: a passed wave whose commit is not on the remote, an owner request the gate does not surface, and a monitor investigation.

Proposed: **adopt**, with item 27 (confirmed 2026-12-21).

* **Integrator skill (done 2026-12-21, owner decision):** the Git folder push-only tool is the intended route. Guardrail 4 pushes with it first, falls back to `git push` only when the tool is not available, tries the other route once if one is refused, checks `ls-remote` against the commit SHA, and records `push: blocked` with an owner request only when neither works. The branch, no-force and protected-branch rules are unchanged.
* **Authorizations:** a new action `git.push` with target `branch:<branch>`, implied (tier 1) for the integrator in `git` and `hybrid` workflows: fast-forward push of the `branch` parameter only, never `main` or `master`, never force. `validate_authorizations` rejects `git.push` to a protected branch.
* **Integrator prompt:** add `authorizations` first in `INTEGRATOR_PARAMS`; setup renders the integrator's approval (the same text for every wave) into the integrator task parameters, so `thin_prompt` puts it before the skill line.
* **Gate and verdict:** when the integrator records a blocked push (local branch ahead of `origin/<branch>` after integration), the gate result carries a warning with the commit SHA and `build_verdict` lists commits that never reached the remote.
* **Monitor skill:** a blocked push is a level 4 action: check fast-forward, push the recorded SHA, report it; never re-run the wave for it.
* **Tests:** the generated integrator prompt contains the push approval line; `git.push` to `main` or `master` fails validation; every integrator parameter appears in the prompt (extends the existing parameter test).
* **Rollout:** re-run setup on each instance so the integrator automation gets the new prompt.

Ported 2026-12-23 to `mg-genie-build-waves-level5-prereqs` from `mg-genie-ontology-build-2-plan` (commits 8e896b2, 4a01e19, 9817f0d; the SDK observation 34 stays on that branch).

## 43. Session jobs do not take `run_as`

Since item 7 / P1, the Genie Code runner runs inside the session job (`build_waves_session`, task `session`) and, in a repair, inside the session-only job (`build_waves_session_only`). The README rule "Build jobs run as the automation owner" (item 34) therefore applies to five jobs, but only setup, build and smoke set `run_as: ${var.run_as}`:

* `resources/build_waves_session.job.yml` and `resources/build_waves_session_only.job.yml` have no `run_as`, so they run as the deploying user.
* Setup's `reset_job_tasks` replaces only the tasks (and raises `max_concurrent_runs`); every other setting, including the run identity, is kept.
* `tests/test_deploy_run_as.py::test_all_three_jobs_take_run_as_from_the_variable` checks the three older jobs only.
* Item 34's service principal end to end (2026-12-20) ran before the session jobs existed; the failing-iterations plan lists "a run-as service principal" as not covered by S2; the `-fi-e2e` and `-mon-e2e` runs ran as the owner.

Expected effect on an instance whose `run_as` is a service principal: the session job's runner task starts as the deployer, who does not own the service principal's automation, and fails before the session starts ("The job's run-as identity doesn't have Can run permission on this Genie Code task"). Found by reading the code in the 2026-12-23 review; not reproduced live.

Proposed: **adopt** (owner, 2026-12-23).

* Add `run_as: ${var.run_as}` to both session job YAMLs; change "setup, build and smoke" / "all three" to all five jobs in `databricks.yml`, the README and `deploy_instance.py`.
* Extend the test to the five jobs.
* Check the permissions the chain needs when the identities are a service principal: the build job's run identity starts the session job (Run Job task), and `status_check` (session job identity) starts the session-only job and reads its own run's `repair_history` (failing-iterations plan, "The driver needs `CAN_MANAGE_RUN` on the session-only job").
* Scratch end to end as a service principal: setup with smoke, a one-session build, then a repair that re-runs a blocked session through the session-only job.
* Rollout: redeploy and re-run setup on each instance before it sets `run_as` to a service principal.

**Progress (2026-12-28):** done in code: both session job YAMLs set `run_as: ${var.run_as}`; `databricks.yml`, the README rule and `deploy_instance.py` say five jobs; `tests/test_deploy_run_as.py` checks all five and that every `resources/*.job.yml` sets it. Still open: the permission check and the scratch end to end as a service principal (setup with smoke, a one-session build, a repair through the session re-run job). With every job running as the same principal, the Run Job task and `status_check`'s start of the session re-run job should be allowed for the identity that owns the runs, but this is not verified; if the end to end shows a permission error, setup grants the run identity `CAN_MANAGE_RUN` on the two session jobs. **L5P finding F4 (2026-12-28):** setup running as a non-admin principal (mkgs-devin) failed at once: a job running as a principal gives that principal no rights on the job, and setup reads and resets the build, smoke and session jobs. The 2026-12-20 run passed only because that principal was in `admins`. Fixed: `deploy_instance.py` grants a service-principal `run_as` `CAN_MANAGE` on every job of the instance after deploy (`run_as_grants`, PATCH, never removes an entry); README to say so. A deploy straight from the bundle CLI must add the grant by hand.

## 44. Internal identifiers in a public repo

The repo is public. Plan and session docs merged to `main` include the workspace host, job, run and workspace object ids, a Genie Code automation path, service principal application and SCIM ids (scratch monitor service principals), the owner's email in paths and admin group names. None is a credential, but a best-practice repo does not need them.

Proposed: **adopt** (owner, 2026-12-23).

* Replace them with placeholders (`<workspace-host>`, `<job-id>`, `<spn-application-id>`, `/Users/<owner>/...`) in `docs/plans/` and `docs/sessions/`; keep the evidence wording ("run X passed") without the id.
* A test that fails on workspace hosts, UUID-shaped ids outside `tests/` fixtures and `@databricks.com` addresses in `docs/` (allow-list for placeholders).
* Planner and session-summary rule: session logs name runs by role ("the scratch build run"), not by id.
* Out of scope: history rewrite (ids stay in old commits).

## 45. `prod` target hardcodes the owner

`databricks.yml` says "Do NOT edit this file with project-specific values. Keep it generic.", but the `prod` target sets the owner's email in `workspace.root_path`, the target `run_as` and the `run_as` variable. Both targets also name one workspace host.

Proposed: **adopt** (owner, 2026-12-23). Use `${workspace.current_user.userName}` in `root_path`, take the production identity from the deploy vars file (`run_as`, as for service principals), and keep the host as an example placeholder or a documented override.

## 46. Backlog document upkeep

* The header still says items 14-32 and batch A reach `main` with a consumer build branch's pull request; they are on `main` since PR #26 (2026-12-23).
* Items 36, 37 and 39-42 have summary rows but no sections (36 and 37 point to their plans; 39-42 are only in the table).

Proposed: **adopt** (owner, 2026-12-23). Refresh the header, add short sections for 39-42 (36 and 37 keep pointing to their plans), and keep the "Done when" decision state in step with the table.

## 47. Superseded Genie automations stay forever

Before item 39's fix, every redeploy or re-setup created four new Genie automations and left the old ones. They count toward the Genie automation limit (200, reported by the platform as `maximum number of Genie automations`), are not shown in the user's automation list when created through the API, and are never reused (setup reuses only the newest successful setup run's ids). A 2026-12-25 audit found 56 such leftovers across five live instances and freed them by hand, after a reference check against every job's tasks.

Proposed: **adopt** (owner, 2026-12-25). Add `scripts/cleanup_superseded_automations.py` (and a setup option, default off):

1. Collect every `configuration_id` referenced by any task of any job the caller can see (`jobs/list?expand_tasks=true`, all pages, including `for_each` inner tasks; `jobs/get` for jobs with more than 100 tasks).
2. Collect the ids recorded by each instance's setup runs (successful runs' `configuration_ids`), grouped by instance and by run.
3. Candidates: recorded, still existing, readable by the caller, and referenced by no job task; exclude the newest successful setup run's ids of every instance.
4. `--list` (default) writes a report (id, name, created time, recording setup run, instance, live or destroyed); `--delete` requires the exact id list from a report produced in the same run, re-checks references immediately before each delete, deletes one id at a time, stops on the first non-2xx other than 404, and verifies 404 afterwards.
5. Document the limit: orphans recorded only by deleted setup jobs are invisible to this method.
6. Verify deletion by name form: a deleted `users/`-parented automation returns 404, but a deleted `tree/`-parented one (setup's current form) returns 403 (observed 2026-12-27). Treat 403 as deleted only when the same caller got 200 just before the DELETE, the DELETE returned 2xx, and the id is absent from the automation list and from every job task; otherwise report it as unverified. The audit log's delete rows confirm it later.

## 48. Scratch-instance classification

Grouping candidates by "scratch" instance used "suffix starts with `-s`", which also matches ordinary suffixes. Proposed: **adopt** (owner, 2026-12-25; with item 47). Classify an instance as scratch only by an explicit marker: a `scratch: true` manifest field or bundle variable, or a job name prefix `[scratch]`; treat everything else as live. Never let the classification alone select ids for deletion.

## 49. Platform failures to start Genie Code look like missing sessions

Observed 2026-12-25 in one workspace: every Genie Code job task (runner, integrator, smoke, capability probe; new and old automations) ended `INTERNAL_ERROR` about 55 s after start with "Genie Code ran into an unexpected problem" and no conversation, for hours; interactive Genie Code worked. The framework retried each task, the continuation pass re-ran the sessions, the gate reported `outcome: missing`, and the verdict said a session "wrote no status file". Nothing pointed at the platform.

Proposed: **adopt** (owner, 2026-12-25).

1. **Classify:** a Genie Code task attempt whose run state is `INTERNAL_ERROR` (or whose error text is the platform message above) with no conversation and no status file is a **platform start failure**, recorded per attempt (task key, run id, duration, message).
2. **Session iterations:** when every attempt of a session is a platform start failure, the iteration ends FAILED with `status: platform_unavailable` instead of leaving it to the continuation pass; the continuation pass skips those sessions.
3. **Gate and verdict:** `outcome: platform_unavailable` per session and a verdict `BUILD_PAUSED_PLATFORM` (not `BUILD_FAILED`) when any session or the integrator hit it, listing the run ids for a support case.
4. **Smoke and setup:** smoke reports `platform_unavailable` distinctly, and setup prints "Genie Code job tasks cannot start in this workspace right now" rather than a capability failure.
**Cause found for most of the 2026-12-25 failures (2026-12-26):** runs launched or repaired from the builder sandbox (its delegated, sandbox-issued credential) failed on every Genie Code attempt; launches from the browser, interactive Genie Code, a job notebook and a service principal worked. Intermittent first-attempt failures remained (one run with no sandbox involvement), recovered by the task's 2 retries and the continuation pass. So: keep `task_retries` of at least 2 on Genie Code tasks, and setup and the docs should say not to launch Genie Code runs from a sandbox. **Confirmed 2026-12-27 by a controlled A/B test:** the same single-task Genie Code job was launched 12 times, alternating launchers, each after the previous run ended, over 77 minutes. All 6 sandbox launches (3 with `databricks jobs run-now`, 3 with `databricks api post` to the same endpoint and body Genie Code used) failed every attempt (18 of 18, `INTERNAL_ERROR` at 55-60 s); all 6 browser and interactive Genie Code launches passed on the first attempt. The audit log shows the sandbox launches with a delegated `run_by` (not the owner) and `pat` auth. In the failed attempts the agent loaded its tools (about 22 MCP calls in the first 15 s), went quiet, and never wrote a response. Separately, a platform failure window from 2026-12-25 07:07Z also failed launches of every type for some hours (43 failed attempts that day); that window and this sandbox-credential failure are two different problems. What is confirmed: every failed attempt ended `INTERNAL_ERROR` after 53-60 s with no conversation and the same message, with no safety-check or timeout text, in a window that started 2026-12-25 07:07Z; so item 49's classification and `BUILD_PAUSED_PLATFORM` stand.
**Correction (2026-12-27, audit log):** "no conversation" means none is returned in `genie_task_output`; the agent does start. A failed attempt authenticated, created a Genie chat response, loaded skills, made about 49 MCP calls and read and wrote workspace files before the task ended `INTERNAL_ERROR` at about 55 s; the successful retry did the same work. So classify on the Jobs-side signature (state, duration band, message, empty `genie_task_output`), and never treat files a failed attempt wrote as complete output: the next attempt or the continuation pass must redo or verify them.
**Per-second audit timelines (2026-12-27, 6 failed vs 6 successful attempts):** failed attempts end at 53-58 s from task start whether busy or idle (two had no gap over 8 s; one was idle for its last 39 s), so the cutoff is a fixed deadline or a server-side termination, not an activity timeout. No failed attempt ran code (no `runCodeInSandbox` or notebook commands), which rules out the execution-safety timeout here; five of six polled the agent's code sandbox (`GetSandbox`) without running code, while every success ran code from about 27-62 s. A platform-side cause; retries (2 x 60 s) remain the mitigation, and each failed attempt costs only about a minute.
**Progress (2026-12-28):** library and tests done: `src/notebooks/platform_failures.py` (`is_platform_start_failure`, `attempts_summary`, `classify_origin`, `platform_problem`), session outcome `platform_unavailable` (`session_outcome`, `incomplete_sessions`, `session_problem`), and `build_verdict(..., platform_waves=...)` with `paused_platform` and the `BUILD_PAUSED_PLATFORM` message (`tests/test_platform_failures.py`). Wired 2026-12-28: the gate reads every Genie Code attempt of each session (session jobs: the child run's `session` task attempts; inline: every attempt of the iteration) and records `platform_unavailable`; `build_verdict` passes `platform_waves_from(...)` (sessions plus `w<w>_integrate` tasks whose attempts all had the signature). Continuation passes still re-run `platform_unavailable` sessions on purpose (a pass after the window recovers them, as in S1's T0). Still to do: a scratch-build check (a smoke or T0-style run during a platform window, or a sandbox-origin run, to see `BUILD_PAUSED_PLATFORM`).
**Live check (L5P, 2026-12-28/29):** L5P.5 (`BUILD_PAUSED_PLATFORM` on a real run) could not be exercised: sandbox-launched runs no longer fail every attempt (T6, T6 repeat, T6b: all passed; the 2026-12-25 to 12-28 failure did not reproduce). Closed as covered by the unit tests; the live check happens at the next real platform window. Detection still matters: a platform window (2026-12-25) or an origin failure, if it returns, has the same signature.
**Origin classes (2026-12-28, spike S11):** `classify_origin` now separates `genie_code_agent` (auth/runtime with a delegated `run_by`: a Genie Code job task's agent; clean, its `run_now` and `repair_run` start Genie Code tasks normally) from `sandbox_origin` (auth/pat with a delegated `run_by`).
**Detection rule (2026-12-28):** a Genie Code run that fails every attempt at about 55 s with no conversation, and whose chain origin in the audit log is `auth/pat` with a delegated `run_by` (the Databricks Sandbox credential), is a sandbox-origin failure, not a platform incident: report `sandbox_origin`, do not retry or repair, and name the origin. Retries help only the platform case.

5. **Level 5 monitor (L200-01, L300-01):** a platform start failure is a transient stop: no repair, no repair budget, no fresh run; report it once, then check again on later ticks (or the hourly safety tick) with one smoke run, and resume from the earliest affected wave once smoke passes.
6. **Runbook:** a short troubleshooting entry (interactive check, one smoke retry, the run ids to collect).

## 50. Build Waves launcher App and MCP for Genie One

**Why.** Runs started with a Databricks Sandbox credential cannot run Genie Code tasks: in a controlled A/B test (2026-12-27) 6 sandbox launches failed all 18 attempts while 6 browser and interactive Genie Code launches passed. A service principal launch (OAuth M2M, `run_by` = the principal, not a delegated actor) started Genie Code runs normally. The job-based monitor is unaffected (its ticks are pushed by notebooks), but a Genie One monitor or front door that works through a sandbox has no reliable way to launch or repair a build.

**Proposal.** A Databricks App deployed with the framework (optional bundle resource):

1. **Launch identity:** the App's own service principal calls `run_now` and `repair_run`; runs still execute as the job's `run_as` (the developer). Setup grants the App's principal `CAN_MANAGE_RUN` on the build, monitor and push jobs through `monitor_principal` (existing variable). Do not use the App's on-behalf-of-user token for launches (untested; it may behave like the sandbox's delegated token).
2. **MCP tools (small and named):** `build_status`, `read_journal`, `push_tick`, `start_build`, `repair_from_wave` (item 40's helper), `answer_escalation`. Every write tool runs the same checks as C14 (policy, budgets, ledger, single writer) and records the action; nothing outside this set is exposed.
3. **Who may call:** the App reads the forwarded user identity and acts only for the build's owner (or an allowed group); on Unity Gateway the MCP service grants `EXECUTE` to the owner only, with a tool allowlist.
4. **Cross-workspace:** Genie One in another workspace reaches the App's MCP through a Unity Gateway MCP service with per-user OAuth (cross-workspace note, pattern P3); the App acts in its own workspace with its principal. This covers spike S15 and item 36.

**Variant B: Agent Bricks monitor (research F5, brain option B2, spike S14).** Instead of a plain App driven by Genie One, deploy an Agent Bricks agent on Agent Runtime (itself a Databricks App): its identity is the app's service principal, it serves background requests with persistent run state and crash recovery, and it has managed sessions and memory and MLflow tracing. It would be the monitor's brain (the owner calls it, or Genie One, Slack or a push invokes it) using the same tool set, declared with `auth = app` for launches and repairs. Rules: (1) launches and repairs only through those declared tools, never from code the agent runs in its Databricks Sandbox (the sandbox credential cannot start Genie Code runs); (2) the coding work stays in Genie Code tasks in the build jobs, so no Genie Code CLI inside the agent (it is a local terminal tool with its own, smaller tool set, and in the sandbox it would carry the sandbox credential); (3) it is approved like any level 5 brain: the labelled set (`level5_labelled.jsonl`), MLflow judges and the go-live gate (L200-05, D22); "custom trained" means tuned instructions, skills and memory measured against that set, not a fine-tuned model. Order: the job-based monitor (B1, proven in S1) is level 5 v1; Variant B follows S14 and the first live level 5 build.

**Update 2026-12-29:** sandbox-launched Genie Code runs work again (L5P T6b), so for same-workspace use the App is no longer needed to get around the sandbox; its value is now cross-workspace control, a durable Agent Bricks monitor (Variant B) and a narrow, audited tool surface. Re-check the sandbox behaviour before relying on either.

**Open questions:** App compute cost (always on); one App per build workspace or per instance; how the App authenticates the caller when reached through Unity Gateway; how the sandbox-origin taint propagates (open with the Sandbox, Jobs and Genie Code owners). Tested 2026-12-27/28: neither a pusher job started from the sandbox (0 of 3) nor a file-arrival trigger fired by a sandbox-written file (0 of 5) works, while a cron schedule (9 of 9) and an owner-uploaded file (1 of 1) do; so for agent-driven launches the App (or Variant B) is needed. Untested: a trigger file written by a clean-origin job task.

**Done when (Variant A):** a Genie One conversation, through the App's MCP, pushes a tick, repairs a build from a named wave and reads the result, with every launch attributed to the App's principal and every action in the journal.
**Done when (Variant B):** spike S14 passes (app-principal launch runs Genie Code; sandbox control fails), then the agent runs one scratch build's ticks end to end like S1 with every action recorded, and its decisions on the labelled set meet the go-live gate.

## Platform asks

Product gaps found by spikes that the framework cannot fix itself. Re-check each against current docs before raising it.

* **Credentials for sandboxes created through MCP** (from 35c): a sandbox from the `system.ai.sandbox` MCP `create_sandbox` has no Databricks credential and is not visible in the Sandbox API. Re-check against the Sandbox SDK (Beta), now the documented path for code.
* **API scopes for Genie One code execution** (from 35c): its downscoped token lacks the `jobs` scope and the CLI refuses outside the web terminal.
* **An API to enable a published skill** (from 35c): API-published UC skills start Disabled per user (item 34 works around it by loading through the Skills MCP server).
* **Genie Code task in bundles and the Jobs API** (docs, 2026-12-23: "Jobs UI only"): the framework's `jobs/reset` patch works but is outside the documented path.

## Done when

The owner has confirmed adopt / defer / drop for each item, with a branch or plan for the adopted ones.

Decision state (2026-12-19):

* **Confirmed adopt, done or partly done:** 1, 2, 3, 5 (planner parts, 2026-11-15); P2, P4, P8 (2026-12-15); 6, 13, 14, 15, 19, 20, 21, 23, 24, 27, 28, 29, 30 (batch A, 2026-12-19: the owner asked for them to be built).
* **Confirmed adopt, not started:** 7 (with P1), P3, P5, P6, 25, 26, 31, and 8, 10, 11, 12, 16, 17, 18 (confirmed 2026-12-19); the planner guidance in 4 (evidence only so far); and the open parts of the batch A items (the gate's `fresh_since`, the poll task, `prior_status`, the item 20 scopes and grants, the item 24 validator warning, the item 27 setup warning, the item 29 integrator listing, the item 6 integrator hint, item 22's `release` block and gate helpers).
* **Confirmed defer:** 9, P7, 32 (confirmed 2026-12-19: shadow mode first, after its prerequisites).
* **Done 2026-12-22:** P6 and 33 (owner confirmed both with the plan `2026-12-22_protected-resources-and-monitor-read-plan.md`); 7 / P1 (item 7 plan).
* **Confirmed adopt 2026-12-21, partly done:** 38 (numbered 34 until the 2026-12-23 merge; integrator skill push route done; prompt approval, gate warning, monitor step and tests open).
* **Still to confirm:** 34 (proposed adopt, added 2026-12-20; built, merged into `mg-genie-build-waves-level5-prereqs` 2026-12-23); 36 (plan written 2026-12-20; off the level 5 path 2026-12-23). Item 35 closed 2026-12-23 (follow-ups in 36 and "Platform asks"); 37 updated 2026-12-23 (push tick plus hourly safety schedule; measured go-live per kind). Every other item has an owner decision; the remaining "Done when" condition is a branch or plan for each adopted item that is not started.
* **Plans:** items 12, 26, 31 and P5: `docs/plans/2026-12-19_build-ledger-handoff-plan.md` (approved 2026-12-19: monitor journal in Git, budget counts every repair and fresh run, gate `checked_at`, JSON only). Phases 1 and 4 done 2026-12-20 on `mg-genie-build-waves-build-ledger`.
* **Branch chain and merge order (2026-12-20):** `mg-genie-ontology-build-2-plan` -> `mg-genie-build-waves-build-ledger` -> `mg-genie-build-waves-failing-iterations` -> `mg-genie-build-waves-setup-checks`, each branched from the one before, so `setup-checks` holds all three framework branches plus build-2 commits up to its branch point. Merge build 2's PR into `main` first, then one PR from `setup-checks` (it covers ledger and failing-iterations; delete those two branches afterwards). After it merges: re-run each instance's setup between builds (republishes skills, patches the prompt and job graph) and set `run_as` in the deploy vars file for any service principal instance.
* **Merge 2026-12-23:** `mg-genie-build-waves-genie-one` (which holds `mg-genie-build-waves-setup-checks`) is merged into `mg-genie-build-waves-level5-prereqs`, so one PR from the level 5 branch covers every framework branch; the branch chain above is history. Backlog numbering: genie-one's item 34 (UC skills Genie Code cannot load) keeps 34; the integrator push item became 38.
* **Next session, from 2026-12-20 (`docs/sessions/2026-12-20_item-34-spn-run-as-setup-fixes.md`):** confirm item 34's decision; a deploy with `run_as` in the vars file; setup on a real instance with `monitor_principal` set; item 7 / P1 phases 2-7 and ledger phases 2, 3, 5, 6 after build 2.

* **Confirmed adopt 2026-12-23, not started:** 43, 44, 45, 46 (from the 2026-12-23 review of `main` after PR #26).
* **Confirmed adopt 2026-12-25, not started:** 47, 48 (from the automation audit during spike S1); 49 (platform start failures, from spike S1).
* **Proposed 2026-12-27:** 50 (launcher App and MCP for Genie One).

The owner confirmed items 23-32 on 2026-12-19: 23, 24, 27, 28, 29, 30 (already built in batch A), 25, 26, 31 (adopt) and 32 (defer). The same day the owner confirmed adopt for the remaining proposed items: 4, 8, 10, 11, 12, 16, 17, 18 and 22. On 2026-12-21 the owner confirmed adopt for items 33 and 38 (then numbered 34).
