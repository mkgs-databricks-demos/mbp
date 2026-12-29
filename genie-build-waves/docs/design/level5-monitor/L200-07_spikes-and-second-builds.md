# L200-07 — Spikes and second builds

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.2 (owner answers Q1-Q3, 2026-12-24)
**Date:** 2026-12-23
**Parent:** [L100](L100_level5-monitor.md) sections 7.1, 7.3 and 11 (component C11); item 37 M5 and M6; decision kinds `design_spike` and `second_build` (R1)
**Status:** Draft. Nothing built. Spikes S7 (parallel spike) and S12 (Sandbox SDK from a job task) decide the open points.

## 1. Overview

When a live level 5 kind has more than one real option, the monitor settles it with a **design spike**: each option is tried side by side, and the single winner is taken (L100 7.3). A **second build** builds a listed scratch instance to compare a change before it reaches the monitored build. Both run outside the monitored instance, within budgets, and are cleaned up.

## 2. Dependencies

| Needs | Why | State |
|---|---|---|
| Databricks Sandbox SDK (Beta) | Code-only spikes; a place to run the CLI for spike instances | Enabled by assumption; S12 |
| `deploy_instance.py`, setup, build jobs | Spike instances and second builds | Exist |
| `automation_quota.py` | Spike instances create automations (4 to 5 each) | Exists (item 39) |
| `level5_check.py` and C14 | Frames for `design_spike` and `second_build`; acting steps | L200-04 |
| Protection (`protection.py`) | Protected resources copied into every spike | Exists (P6) |
| Monitor runs as the developer (A4) | Sandboxes and spike instances belong to the developer | Decided |

## 3. Design

### 3.1 Two spike forms

| Form | Use for | How | Cost |
|---|---|---|---|
| **Sandbox probe** | Code-only questions (does command X work, which API shape, which library version) | One non-persistent sandbox per option (`w.sandbox.create_sandbox`), the option's probe run with `execute_command_sync` (long commands detached with a log file), result read on a later tick | Seconds to minutes; serverless sandbox time |
| **Spike instance** | Options that need Genie Code sessions or a deployed resource | A generated one-wave spike manifest (one session per option, each with the question, the option and a pass check) deployed as a scratch instance `-spike-<run>-<n>` and built with the genie-build-waves runner itself | Minutes to an hour; one instance's automations |

The monitor picks the form in the proposal; `level5_check` checks the budget and limits for it.

### 3.2 Generated spike manifest

* Built by `src/notebooks/spike_manifest.py` from the proposal: `waves: [{wave_id: "s1", sessions: [one per option]}]`, each session `mode: edit` or `converge`, `owned_paths` under `spikes/<id>/<option>/`, `scope` = question + option + pass check, the project's `protected_resources` and `blackout_windows` copied in, `workflow.mode: git` on a spike branch `spike/<run>/<n>`.
* Validated with `validate_manifest` before deploy; a manifest that fails validation escalates.

### 3.3 Where the CLI runs

**What the builder sandbox did reliably throughout the spikes (2026-12-24 to 12-29, audit log):** the builder Genie One worked through the owner's persisted Databricks Sandbox, so every call was the owner's identity through the sandbox's delegated credential (`auth/pat`, a delegated `run_by`, sandbox source addresses; Genie One's own calls outside the sandbox carry a different delegated `run_by`). About 3,150 write calls went through it and all succeeded, apart from expected "not found" replies on existence checks and one expected refusal on another principal's Genie Code task: jobs (23 created, reset or updated 12 times, 23 deleted, 28 permission changes), Genie Code automations (created, prompts updated, 67 deleted), bundle deploys and destroys and project files (about 2,800 workspace file writes and notebook imports), Git folders (created, pulled, deleted), Unity Catalog cleanup (schemas, a table, volumes) and folder permissions. Automations created through it ran normally on their first cleanly started run. It never started a repair; catalog objects and skills were created by the setup and session jobs under their own identity. **Only starting Genie Code runs was affected:** all 17 runs started from the sandbox on 2026-12-25 and 12-27, and the Genie Code runs that notebook jobs started from the sandbox started, failed every attempt (the last such failure was a sandbox-written trigger file on 2026-12-28 at 14:37Z); from 2026-12-29 the identical path (same delegated identity, client and auth) started normally.


**Spike instances (spike S11, 2026-12-28):** a Genie Code job task cannot run `deploy_instance.py` (the CLI refuses non-interactive use there and child processes do not inherit the login), so a spike-instance deploy must run as a named deploy job that the monitor starts with `run_now`; test where the CLI works non-interactively (job notebook or classic compute) before relying on it. The agent's own `run_now` starts Genie Code runs cleanly, so the launcher identity is not the blocker.

**Design option: launcher App (backlog item 50).** If a Genie One monitor or front door must launch or repair builds, it calls a Databricks App's MCP tools instead of using the sandbox: the App's own service principal starts runs (which still run as the developer), and each tool applies the C14 checks. The job-based monitor does not need it. Variant B puts an Agent Bricks agent (research F5, option B2, spike S14) behind the same tools as the monitor's brain; it too must launch only through tools that use its app service principal, never from its sandbox.

**Launch rule (spike S1, 2026-12-26):** the builder sandbox must not start or repair runs that contain Genie Code tasks: those runs failed on every Genie Code attempt with the sandbox's delegated credential. The sandbox creates, edits and reads jobs; Genie Code runs are launched by a push notebook task (as the monitor's push already is, L300-05), from the Jobs UI, or by Genie Code itself. **Confirmed 2026-12-27 by a controlled A/B test:** the same single-task Genie Code job was launched 12 times, alternating launchers, each after the previous run ended, over 77 minutes. All 6 sandbox launches (3 with `databricks jobs run-now`, 3 with `databricks api post` to the same endpoint and body Genie Code used) failed every attempt (18 of 18, `INTERNAL_ERROR` at 55-60 s); all 6 browser and interactive Genie Code launches passed on the first attempt. The audit log shows the sandbox launches with a delegated `run_by` (not the owner) and `pat` auth. In the failed attempts the agent loaded its tools (about 22 MCP calls in the first 15 s), went quiet, and never wrote a response. Separately, a platform failure window from 2026-12-25 07:07Z also failed launches of every type for some hours (43 failed attempts that day); that window and this sandbox-credential failure are two different problems. **Origin rule (spike results 2026-12-25 to 12-28):** a Genie Code task fails on every attempt when the event that started its run chain was made with the Databricks Sandbox credential: the sandbox started the run, started a pusher job that called `run_now`, or wrote the file that fired a file-arrival trigger (0 of 14 sandbox-origin runs, 0 of 42 attempts). The same chains pass when they start from the owner's browser, interactive Genie Code, a cron schedule (9 of 9) or a file the owner uploaded (17 of 17 clean-origin runs). The taint survives hops and is not visible on the chained `run_now` in the audit log. So the sandbox must never originate a chain that contains a Genie Code task (no `run_now`, `repair_run`, pusher start or trigger-file write); its other work (repo, bundle validate and deploy, read-only checks, notebook-only jobs) is unaffected. **Not reproduced since 2026-12-29 ~00:30Z (L5P T6, T6 repeat, T6b):** five sandbox-launched runs (audit: the same delegated `run_by` and `auth/pat`), including the 2026-12-27 A/B shape (single `capability_probe`, three launches), started every Genie Code task normally; the likely cause is a platform-side change we cannot see. **Owner decision 2026-12-29:** the builder sandbox may start Genie Code runs again (setup, smoke, builds, repairs). Safeguards: it makes no other calls while a run's Genie Code tasks start (first 2 minutes; F3, unconfirmed), and if a Genie Code task fails every attempt at about 55 s with no conversation it stops, reports the run and the audit launch row, and falls back to the owner or interactive Genie Code starting runs. **First data point (MC1, 2026-12-29 06:02Z):** the first sandbox-started setup's smoke failed every Genie Code attempt with that signature; a second sandbox-started setup 6 minutes later, with no sandbox calls during start-up, passed with the same automations, and every later sandbox-started run in MC1 passed on its first attempt. So the failure is intermittent now, not gone: keep the tripwire, and on a hit retry once after a few quiet minutes before falling back. The MC1 audit rows show the launch identity does not explain it: the failed setup, its passing retry and the passing MC1 build were all launched with the same delegated sandbox identity (and the sandbox's delegated `run_by` changed mid-session with no effect); the build's own pushes run as the owner (`auth/runtime`).

For how a Genie One conversation in another workspace can drive this sandbox (or the build workspace in general), see [Driving another workspace from one Genie One](../../research/2026-12-24_cross-workspace-genie-one-control.md).

Spike instances need `bundle deploy` and `jobs run-now`, which a Genie Code task cannot run itself. The monitor uses **its own persistent builder sandbox** (`gbw-monitor-<owner>`), created on the first spike with the Sandbox SDK, with the CLI authenticated as the developer (A4) and no Git credential beyond push to `spike/*` branches. Commands longer than one call are run detached with a log, read by later ticks (item 36 pattern). Q3. Spike S0 (2026-12-25): the sandbox restarts by itself on the next `run_code` after an idle stop, so a tick needs no start step; home and credential survive a restart. Because any call restarts it, cost control is the inactivity stop plus not calling it, and `delete` when the project ends.

### 3.4 Running and comparing

1. **Start** (one tick, one C14 step `spike_start`): create sandboxes or deploy the spike instance, run it, record ids in the journal `spikes[]`.
2. **Wait** (no ticks needed): the spike instance's own `build_verdict` pushes the monitor (L200-01) if it is given the monitor job id; sandbox probes are checked by the hourly tick or the next push.
3. **Compare** (the tick that sees all options finished): evidence files `monitor/spikes/<id>/option-<k>.json` (verdict, checks, changed files, repairs). Winner rule: pass first, then smallest change (files and lines), then fewest repairs; a tie or no pass escalates.
4. **Take the winner** through the decision's own kind (for example `listed_path_fix` applies the winning change to the build branch), recorded in `owner_decisions.json` with the spike results (L200-03 3.4).
5. **Clean up** (3.6).

### 3.5 Second builds

* Only instances listed in `monitor_policy.kinds.second_build.instances`; never the monitored instance, never production (validated, L200-04 3.1).
* The monitor updates the listed instance's Git folder to the build branch (or a spike branch), redeploys and re-runs setup through its builder sandbox, starts the build and compares its verdict and evidence with the monitored build's.
* One second build per build (v1 limit, D6).

### 3.6 Budgets, timeouts and cleanup

* `spike_budget` 3 per build, `max_parallel_spikes` 3, `spike_timeout_minutes` 120 (D6).
* Before a spike instance: `automation_quota` check (stop with `AUTOMATION_QUOTA` before reaching the limit).
* Cleanup after the comparison or on timeout: sandboxes deleted (and `GET` returns 404); spike instances' jobs and automations deleted and their bundle destroyed; spike branches kept until the build ends, then deleted. Every tick removes orphan sandboxes older than 2 hours and flags spike instances past their timeout.
* **Exception to the never list (owner decision Q1):** destroying a spike instance is allowed only for an instance the monitor created, recorded in the journal, whose name has the `-spike-` prefix.

### 3.7 Security

* Sandboxes get no Git credential (sandbox probes) or push only to `spike/*` (builder sandbox); a Databricks token only when the probe needs Databricks.
* Every spike manifest carries the project's protected resources and blackout windows; a spike never deploys to a production target.

## 4. Non-functional requirements

* A sandbox probe finishes within one tick interval; a spike instance within `spike_timeout_minutes`.
* No spike runs inside a blackout window or its margin.

## 5. Testing

* `tests/test_spike_manifest.py`: generated manifests validate, carry protected resources and windows, own only `spikes/<id>/...`.
* `tests/test_spike_compare.py`: winner rule, ties, no pass.
* `tests/test_spike_budget.py`: budget, parallel limit, quota check, timeout and cleanup decisions.
* Spikes S12 (Sandbox SDK from a Genie Code job task and a notebook task: create, long command, delete) and S7 (a generated two-option spike instance built in parallel; the monitor compares and picks).

## 6. Deployment

* New modules `spike_manifest.py`, `spike_runner.py`; C14 actions `spike_start`, `spike_cleanup`, `second_build_start`. No new resources in the monitored instance.

## 7. Decisions (owner, 2026-12-24)

1. **Q1:** the monitor may destroy spike instances it created (`-spike-` prefix, recorded in the journal); nothing else.
2. **Q2:** spike changes on `spike/<run>/<n>` branches; the winner is applied to the build branch afterwards.
3. **Q3:** one persistent builder sandbox per owner (`gbw-monitor-<owner>`).

None open.
