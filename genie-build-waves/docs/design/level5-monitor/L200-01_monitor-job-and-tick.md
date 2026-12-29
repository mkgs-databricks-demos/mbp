# L200-01 — Monitor job and tick

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.2 (owner answers Q1-Q3, 2026-12-23)
**Date:** 2026-12-23
**Parent:** [L100](L100_level5-monitor.md) sections 4-6, 9-12 (components C1, C2, C3)
**Status:** Building (2026-12-29). Built: `src/notebooks/monitor_push.py` (C1 `push_tick`, never raises, skips when the monitor job is absent or its `level` is 0) and `src/notebooks/tick_state.py` (C3 rules 1-8, signature, heartbeat, cursor), with `tests/test_monitor_push.py` and `tests/test_tick_state.py`. Also built (2026-12-29): `resources/build_waves_monitor.job.yml` (paused, `level` 0, queue on, retries explicit, `monitor` a placeholder until setup creates the monitor automation), notebooks `tick_check`, `tick_report` and `tick_pause`, the pushes (first wave's `w<w>_sync` `run_start`, every `w<w>_gate` `wave_end`, `build_verdict` `verdict`, recorded as `monitor_push` in their result files) and setup passing `monitor_job_id` (`tests/test_monitor_wiring.py`). Not yet: `build_start` for workflows without sync (they get `wave_end` and the hourly tick), owner answers in `tick_check` (spike S6) and setup patching the `monitor` Genie Code task (L200-02). `scripts/monitor_ctl.py` built 2026-12-29 (`start`, `status`, `stop`; `start --observe` sets job parameter `agent_mode=observe`: ticks decide and record `would_run_agent`, keeping their own cursor in the heartbeat, and never start the agent). A bundle deploy resets the monitor job's parameter defaults to the YAML (level 0): run `monitor_ctl.py start` again after a redeploy. Spikes S1 and S8 passed; live check MC1 (observe mode) passed 2026-12-29; S5 open.

## 1. Overview

This workstream builds the part of the monitor that wakes up and decides whether there is anything to do:

* **C1 push hooks** in `w<w>_gate` and `build_verdict` that start the monitor job after each wave and at the end of the run;
* **C2 the monitor job** in the instance bundle, with an hourly safety schedule;
* **C3 `tick_check`**, a deterministic notebook that compares the build's current state with the tick journal and starts the agent only on a change or an owner answer;
* the two small notebooks around the agent: `tick_report` (job failure message for escalations) and `tick_pause` (pauses the monitor's own schedule).

The agent itself (C4) is L200-02; the journal and decision files (C5, C8) are L200-03.

## 2. Dependencies

| Needs | Why | State |
|---|---|---|
| `jobs_api.run_now`, `get_run`, `list_runs` | Push and state reads | Exist (`src/notebooks/jobs_api.py`); `session_status_check` already calls `run_now` from a notebook |
| Build ledger (`build_ledger.py`) | Budget and per-wave state for `tick_check` | Exists |
| Tick journal schema | Cursor and open escalations | L200-03 / L300-02 |
| Genie One API (Beta) | Read owner answers in the build's thread | Enabled by assumption; spike S6 |
| Item 43 | Session jobs take `run_as`; same rule for the monitor job | Open |
| Monitor automation | `monitor` Genie Code task | Setup creates it (L200-02); one more automation per instance |

## 3. Design

### 3.1 Monitor job resource

New file `resources/build_waves_monitor.job.yml`:

* `name: "${var.project_name}: Build Waves Monitor"`, `run_as: ${var.run_as}` (decision A4: the developer by default), `max_concurrent_runs: 1`.
* **Start paths must have a clean origin.** **Origin rule (spike results 2026-12-25 to 12-28):** a Genie Code task fails on every attempt when the event that started its run chain was made with the Databricks Sandbox credential: the sandbox started the run, started a pusher job that called `run_now`, or wrote the file that fired a file-arrival trigger (0 of 14 sandbox-origin runs, 0 of 42 attempts). The same chains pass when they start from the owner's browser, interactive Genie Code, a cron schedule (9 of 9) or a file the owner uploaded (17 of 17 clean-origin runs). The taint survives hops and is not visible on the chained `run_now` in the audit log. So the sandbox must never originate a chain that contains a Genie Code task (no `run_now`, `repair_run`, pusher start or trigger-file write); its other work (repo, bundle validate and deploy, read-only checks, notebook-only jobs) is unaffected. For the monitor: the hourly safety schedule (cron) is proven clean, and pushes are clean when the build that pushes was itself started by the owner, a schedule or a clean push; a Genie Code agent's own job calls are clean (S1 tick 2's `repair_run`). Prefer the schedule as the always-available path; keep the push for latency. **Not reproduced since 2026-12-29 ~00:30Z (L5P T6, T6 repeat, T6b):** five sandbox-launched runs (audit: the same delegated `run_by` and `auth/pat`), including the 2026-12-27 A/B shape (single `capability_probe`, three launches), started every Genie Code task normally; the likely cause is a platform-side change we cannot see. **Owner decision 2026-12-29:** the builder sandbox may start Genie Code runs again (setup, smoke, builds, repairs). Safeguards: it makes no other calls while a run's Genie Code tasks start (first 2 minutes; F3, unconfirmed), and if a Genie Code task fails every attempt at about 55 s with no conversation it stops, reports the run and the audit launch row, and falls back to the owner or interactive Genie Code starting runs. **First data point (MC1, 2026-12-29 06:02Z):** the first sandbox-started setup's smoke failed every Genie Code attempt with that signature; a second sandbox-started setup 6 minutes later, with no sandbox calls during start-up, passed with the same automations, and every later sandbox-started run in MC1 passed on its first attempt. So the failure is intermittent now, not gone: keep the tripwire, and on a hit retry once after a few quiet minutes before falling back. The MC1 audit rows show the launch identity does not explain it: the failed setup, its passing retry and the passing MC1 build were all launched with the same delegated sandbox identity (and the sandbox's delegated `run_by` changed mid-session with no effect); the build's own pushes run as the owner (`auth/runtime`).
* **Retries set explicitly on every task.** Serverless notebook tasks retry by default even when the job sets none (spike S11: a failing notebook task ran 3 attempts); `tick_check`, push and act tasks set `max_retries` explicitly (0 for push and act tasks, so an action is never repeated by a retry).
* **Queue: enabled** (owner decision Q1, 2026-12-23; replaces item 37 M1's "no queueing"; **confirmed by spike S8, 2026-12-25**: with the queue off, overlapping pushes were `SKIPPED` with `MAXIMUM_CONCURRENT_RUNS_REACHED` although `run_now` returned a run id; with it on, every push ran in order). With queueing off, a push that arrives while a tick runs is skipped, and if that push was the run's final `build_verdict`, nothing looks again until the hourly tick. With queueing on, the push waits and runs right after; `tick_check` makes a run with no change cost seconds.
* **Schedule:** `quartz_cron_expression: "0 7 * * * ?"` (minute 7 of every hour), `timezone_id: UTC`, `pause_status: PAUSED` at deploy. `monitor start` unpauses it (section 3.6); `tick_pause` pauses it.
* **Job parameters:** `build_job_id` (default `${resources.jobs.build_waves.id}`), `build_run_id` (empty on scheduled ticks), `reason` (`schedule`, `run_start`, `wave_end`, `verdict`, `owner`), `wave`, `level` (`0`-`5`, default `0` = off), `max_repairs`, `level5_mode` (`shadow` default), plus the existing `build_root`, `manifest_path`, `branch`.
* **Tasks:**

| Task | Type | Runs when | Does |
|---|---|---|---|
| `tick_check` | notebook | always | Section 3.3; task values `needs_agent`, `pause`, `reason`, `changes` |
| `tick_needs_agent` | If/else | after `tick_check` | `needs_agent == "true"` |
| `monitor` | Genie Code (placeholder, patched by setup) | outcome true | The monitor skill's tick (L200-02) |
| `tick_report` | notebook, `run_if: ALL_DONE` | after `monitor` | Reads the journal entry this tick wrote; fails with `ESCALATION: ...` when it opened an escalation, so the job failure email reaches the owner |
| `tick_should_pause` | If/else | after `tick_check` | `pause == "true"` |
| `tick_pause` | notebook | outcome true | Pauses this job's own schedule (Jobs API `jobs/update`, `schedule.pause_status` only) |

* No `permissions` block (the job YAML pattern from P6 / item 33: setup grants additively).

### 3.2 Push hooks (C1)

* New module `src/notebooks/monitor_push.py` with `push_tick(api, monitor_job_id, *, build_run_id, reason, wave, now)`:
  * calls `jobs_api.run_now(api, monitor_job_id, job_parameters={...})` with `build_run_id`, `reason`, `wave`;
  * **never raises** and never fails the gate: errors are returned and written into the gate result (`monitor_push: {status, run_id | error}`) and the ledger;
  * no-op when `monitor_job_id` is empty (monitor not deployed) or the monitor's `level` default is `0` (monitor off); this read costs one `jobs/get`.
* **Run start (owner decision Q2):** the first runnable wave's `w<w>_sync` calls it with `reason: run_start` before it pulls, so a first wave that fails early (for example an initial setup that is missing a committed file) gets a tick at once. Manifests without branch sync get a one-task `build_start` notebook at the head of the graph that only pushes.
* `w<w>_gate` calls it after it writes its gate file, pass or fail, with `reason: wave_end`. `build_verdict` calls it after the ledger, with `reason: verdict`.
* Setup passes `monitor_job_id` to both notebook tasks (from the setup job's base parameter `${resources.jobs.build_waves_monitor.id}`, like `session_job_id`). A setup job deployed before this change passes nothing, so the gates do not push.
* Fire-and-forget (decision R4): the gate does not wait for the tick. A Run Job task is not used because it would block the build until the tick ended.
* **Identity:** the gate runs as the build's run-as identity and the monitor job as `${var.run_as}`; today both are the developer, who owns both jobs. For a service principal later, setup must grant the build identity `CAN_MANAGE_RUN` on the monitor job (same pattern as `monitor_grants.jobs`). Spike S8 confirms that `run_now` from a gate notebook works and that the classifier is not involved (notebook tasks are not Genie Code).

### 3.3 `tick_check` (C3)

A notebook (`src/notebooks/tick_check.ipynb`) over a pure module (`src/notebooks/tick_state.py`) so all rules are unit-tested on recorded JSON.

Inputs: job parameters; the tick journal (`<build_root>/<status_dir>/monitor/journal.json`); the build ledger; `jobs_api.list_runs(build_job_id, active_only)` and the latest finished run; `get_run(run_id, include_history=true)` for the followed run; the Genie One thread items after the journal's last monitor post (when `conversation_id` is set).

Rules, in order:

1. `level == 0` or no journal and `reason == schedule`: `needs_agent = false` (monitor off or not started).
2. **Wrong target:** the run's job id is not `build_job_id`, or `build_root` differs from the journal: `needs_agent = false`, fail the task with `TICK_TARGET_MISMATCH` (owner sees it as a job failure).
3. **Blackout:** inside a window or its margin (`protection.active_blackout`): `needs_agent = false`, reason `blackout` (the monitor acts on nothing; P6).
4. **State signature:** `sig = hash(run_id, repair count, sorted (task_key, life_cycle_state, result_state) for every task, ledger.updated_at, branch_head)`, where `branch_head` is the remote head SHA of the build branch (`git ls-remote origin <branch>`, one cheap call per tick). Changes are listed (task ended, run started or ended, repair finished, **new commit on the build branch**). Adding `branch_head` (decided 2026-12-25 from spike S1 planning) means a fix the owner pushes wakes the monitor without an answer. A fix made outside Git and outside the run (a workspace file, a setting, an external system) is still invisible to the signature; it reaches the monitor only through an owner answer (rule 5) or the next push.
5. **Owner answer:** a user message in the thread without the marker `[gbw-monitor tick ...]`, newer than the last monitor post.
6. **Open escalation:** while one is open and unanswered, `needs_agent = false` unless rule 5 found an answer or the reminder time (half of `max_wait_hours`) has passed.
7. `needs_agent = sig != journal.cursor.sig or owner_answer or reminder_due or first_tick`.
8. **Pause:** `pause = true` when the followed run is terminal and the journal has a final report for it, or no build run exists for 24 h.

Output: task values `needs_agent`, `pause`, `reason`, `changes` (JSON, at most 50 entries, passed to the monitor prompt). `tick_check` writes nothing except the heartbeat file (`monitor/last_check.json`: time, tick run id, reason, sig, decision; owner decision Q3), so the owner can see that empty ticks happen; the journal belongs to the guarded executor (L200-03, L200-04 C14).

### 3.4 One acting step

`tick_check` does not act. The agent takes at most one acting step per tick and records it before ending (L200-02). Because the next tick re-reads state, a step that changes the run (repair, fresh run) produces a new signature and its own tick when it ends, through the gate's push.

### 3.5 `tick_report` and `tick_pause`

* `tick_report` reads the journal's newest entry for this tick run. When it opened an escalation, the task fails with `ESCALATION: <build_run_id> wave <w>: <stop condition>; options: <1..n>; answer in the Genie One thread or <repo file>`; otherwise it succeeds. The job's failure email then carries the escalation (item 37 M4 channel 3).
* `tick_pause` updates only `schedule.pause_status` of the job that runs it (it reads `{{job.id}}`). It is the only job-settings change the monitor may make (L100 7.2).

### 3.6 Starting and stopping

`scripts/monitor_ctl.py` (runs as the developer from a terminal, a notebook or a sandbox):

* `start --level N [--max-repairs K] [--level5-mode shadow]`: sets the monitor job's parameter defaults, unpauses the schedule and pushes one tick with `reason: owner`.
* `status`: last heartbeat, journal summary (level, repairs used, open escalations).
* `stop`: pauses the schedule and sets `level` to `0`.

These are owner actions; the monitor itself never runs them.

## 4. Non-functional requirements

| Requirement | Target |
|---|---|
| Wave end to tick start | Under 5 minutes when no agent tick is running (S8: about 0 s for an idle job; each queued push waits about one tick length). A push queued behind an agent tick waits for that tick (up to `tick_timeout_minutes`); acceptable because the next tick reads the latest state, and several queued pushes collapse into one agent start through the signature check |
| Hang detection | Within 1 hour (safety schedule) |
| Empty tick cost | One serverless notebook run of seconds; no Genie Code usage |
| Push effect on the build | None: never raises, adds one API call to the gate |
| Idempotency | Duplicate pushes and queued runs produce the same signature, so only the first starts the agent |

## 5. Failure modes

| Failure | Effect | Handling |
|---|---|---|
| Push fails (permissions, API error) | No tick at that wave end | Recorded in the gate result and ledger; the hourly tick catches up |
| Push skipped (queue off, tick running) | Delay up to 1 h | Queue on (Q1) |
| `tick_check` cannot read the journal | Unknown state | Fails the task; failure email; agent not started |
| Genie One API 404, 409 or 429 | No owner answer read this tick | Treated as "no answer"; retried next tick; noted in the heartbeat |
| Monitor task blocked by the classifier | Step not taken | Agent escalates (L200-02); `tick_report` fails with the escalation |
| Automation quota reached | Setup cannot create the monitor automation | Setup fails fast (`AUTOMATION_QUOTA`, item 39) |

## 6. Testing

* `tests/test_tick_state.py`: every rule in 3.3 on recorded run payloads (fresh run, wave end, repair, terminal run, owner answer, open escalation, reminder, blackout, wrong target).
* `tests/test_monitor_push.py`: no-op paths, error capture, parameters passed.
* `tests/test_waves_manifest.py`: the first runnable wave's sync task pushes `run_start`; without sync, `build_start` is the first task and the first wave depends on it.
* `tests/test_waves_manifest.py`: gate and verdict tasks get `monitor_job_id` when it is set and not otherwise.
* `tests/test_deploy_run_as.py`: the monitor job takes `${var.run_as}` (with item 43's five jobs, six in total).
* **Spikes:** S8 (push from a gate notebook, queue behaviour with `max_concurrent_runs: 1`), S5 (overlap and `tick_pause`), S1 (end to end with a planted transient failure).

## 7. Deployment

* `bundle deploy` creates the monitor job paused; setup restores the `monitor` Genie Code task (same patch as the build job) and passes `monitor_job_id` to the gate and verdict tasks.
* Instances without the monitor resource keep working: no `monitor_job_id`, no push.
* Re-run setup after every deploy (existing rule).

## 8. Open questions

Decided 2026-12-23 (owner):

1. **Q1 Queueing:** enabled, so every push gets a tick.
2. **Q2 Push at run start:** yes, from the first wave's sync (or a `build_start` task), because an initial setup can be missing a committed file and the first wave then fails before any gate runs.
3. **Q3 Heartbeat file:** yes, `monitor/last_check.json` written by `tick_check`.

None open.
