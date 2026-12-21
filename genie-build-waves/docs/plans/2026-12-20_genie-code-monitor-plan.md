# Plan: a Databricks-native build monitor to replace Devin (backlog item 37)

**Date:** 2026-12-20
**Status:** Proposed 2026-12-20, awaiting the owner's answers to Q1-Q6. Nothing built yet.
**Backlog:** item 37 in `docs/plans/2026-11-15_framework-backlog.md`. Builds on item 36 (Genie One front door, `docs/plans/2026-12-20_genie-one-front-door-plan.md`; its Q4 "repairs from Genie One" points here) and item 32 (level 5 monitor, deferred: shadow mode first).

## Goal

The owner can hand a running build to a monitor that lives entirely in Databricks, with no Devin session and no extra app or agent. Every 10 minutes it checks the build and does what the Devin monitor does today at levels 1-4 (report, repair, fix and repair, act for the owner), plus level 5 under item 32's rules. It may also run its own spikes in a throwaway sandbox, and start or deploy a second build as the owner through the owner's builder sandbox (item 36).

Done when, on a scratch instance with one wave made to fail on purpose (a transient cause, then a cause that needs a one-line fix), the monitor alone takes the build to `BUILD_PASSED` at level 4. That means it reports each wave, repairs the transient failure, pushes the fix with trailers and repairs from `w<w>_sync`, and escalates once on a planted stop condition. The owner answers from Genie One, and the next tick acts on that answer. Each step is confirmed by independent Jobs API, Git and journal reads.

## What the platform allows (checked 2026-12-20)

* **A scheduled task cannot tick every 10 minutes.** Genie Code scheduled tasks run at most hourly (docs, "Genie Code scheduled tasks", Limitations). Genie One scheduled tasks run at most daily since the June 2026 release (AI/BI and Genie One release notes 2026). The owner's idea of a Genie One skill that sets up a 10-minute scheduled task is therefore not possible as stated. A **Lakeflow job schedule** can run every 10 minutes, and the framework already runs Genie Code as job tasks (runner and integrator). The tick is a job.
* **Unattended Genie Code runs auto-approve actions,** with a classifier that blocks actions it judges risky against the prompt, as in job tasks today. Monitor actions must be stated plainly in the tick prompt, or the classifier may block them (to be tested, S1).
* **A sandbox belongs to its creator only** (item 36 tests): another identity cannot list, read or run in it, and there is no sharing API. Driving the owner's persistent builder sandbox therefore means the monitor runs **as the owner**. A service-principal monitor can still create and use its own throwaway sandboxes.
* **A sandbox command call returns after about 45 s.** A monitor uses the item 36 detached-with-log pattern for anything longer, and a background process dies when the sandbox stops.
* **Automations cannot be shared;** a Genie Code job task must run as the automation's owner (item 34). The monitor's automation is created by setup, owned by the monitor's run-as identity.

## Design

### M1. Monitor job `genie_build_monitor` in the instance bundle

A new job in the instance bundle, deployed by `deploy_instance.py` with the build and setup jobs:

* Schedule `0 */10 * * * ?`, **paused** by default; `max_concurrent_runs = 1`, no queueing (an overlapping tick is skipped, not stacked).
* Run as the owner by default (`monitor_run_as` variable; Q2).
* Parameters: `build_job_id`, `level` (1-5), `max_repairs`, `repo`, `build_branch`, `escalation_channel` (optional), `spike_budget` (level 4-5), plus the build's `build_root` and `manifest_path`.
* Tasks:
  1. `tick_check` (notebook, deterministic, no model): read the build job's runs (active, and the latest run with its repair history), plus the monitor journal (M2). Output `needs_agent = true` only when something changed since the last journal entry: a task ended, a run started or ended, a repair finished, an owner answer arrived, or a spike or second build the monitor started has finished. Also report the action due when the build has ended and the final report is written (`pause`). Unchanged ticks end here, so they use no Genie usage.
  2. `tick_needs_agent` (condition task) -> `monitor` (Genie Code task with the monitor skill, M3) when true.
  3. `tick_pause` (notebook, only when `tick_check` says `pause`): pause this monitor job's own schedule, and nothing else. It is the only job-settings change the monitor may make, and it applies only to its own job.

### M2. Monitor journal (the memory between ticks)

Each tick is a fresh conversation, so all state lives in one file: `<build_root>/<status_dir>/monitor/journal.json` (a workspace file in the git-ignored status folder, so ticks never commit). It holds:

* the monitor run's level, `max_repairs`, and the build run and repair id it follows;
* every action taken (time, tick run id, kind, ids, commit SHA, reason);
* repairs used and attempts per failure signature (guardrail 3);
* the last report per wave;
* open escalations with numbered options, the owner's answer and who gave it;
* spikes and second builds started, with sandbox ids for cleanup;
* level 5 decisions (shadow or live, M6).

`tick_check` and the agent both read it; only the agent writes it, through one helper (`scripts/monitor_journal.py`, schema-checked, append-only actions). When the build ends, the monitor commits a short summary under `docs/sessions/` in a gap between runs (one writer at a time). The journal file itself stays in the status folder. Relation to the build ledger (`mg-genie-build-waves-build-ledger`): the ledger's monitor journal entry is replaced by this file. The ledger links to it.

### M3. Monitor skill: tick mode

`genie-build-monitor` stays the single monitor skill (Devin can still use it). A new section **"Tick mode (Databricks monitor job)"** says:

* One tick: read the journal, read the run (section 1), report (section 3), decide (section 4), take **at most one** acting step (repair, fresh run, commit and push, spike step, second-build step, escalation), write the journal, end. Waiting is never done inside a tick.
* Tools: Genie Code's own Jobs and workspace APIs instead of the CLI, `runGit` in the build Git folder for commits, and sandbox REST calls from code execution for spikes. All section 1-4 rules are unchanged. Guardrail 1's monitor principal is the tick's run-as identity.
* Escalation (guardrail 10) without a live chat: write the escalation into the journal, notify (M4), end the tick. A later tick acts only on an answer recorded in the journal by the owner.
* Section 0 start checks run on the first tick of a monitor run (journal empty) and are recorded in the journal: identity, push dry-run, effective level, skill copy, `build_root` read and escalation route.

### M4. Escalation and owner answers inside Databricks

* **Notify:** the monitor task posts to `escalation_channel` through the Slack connector if Genie Code job tasks can use connectors (S3). Otherwise the `monitor` task ends with a deliberate failure whose message starts `ESCALATION:`, and the job's failure email (to the owner) delivers it. This is the fallback that works today.
* **Answer:** the owner answers in Genie One with the front door's new `answer` step, or in Genie Code. The answer writes `{escalation_id, option, note, answered_by, time}` into the journal through the builder sandbox (Genie One) or directly (Genie Code). `answered_by` must be the owner (the identity of the writing call). The next tick sees it, re-reads the run and branch head, and acts (guardrail 10 rules, incl. goal over mechanism).
* While an escalation is open and unanswered, `tick_check` skips the agent, so waiting costs nothing. A reminder goes out after half of `max_wait_hours`, as today.

### M5. Sandboxes: spikes and second builds

* **Spike (level 4: only when a repair needs a probe the skill allows; level 5 by policy):** the tick creates a **non-persistent** sandbox `gbw-spike-<run_id>-<n>` (no token unless the spike needs Databricks; never the owner's Git credential), runs the probe detached with a log, and records the id in the journal. A later tick reads the log, records the result and deletes the sandbox (GET 404). Each tick removes orphans older than 2 h. `spike_budget` limits spikes per build.
* **Second build (level 5 by policy only):** through the owner's persistent builder sandbox `gbw-<owner>` (item 36 D1 catalog: `check`, `deploy`, `setup`, `start`, `status`), with the detached-log pattern for steps over 40 s. Only for an instance named in the policy (M6). Never the instance being monitored or a production target.
* Both need the tick to run as the owner (builder sandbox) or as an identity that may create sandboxes (spikes); S2 tests both from a Genie Code job task.

### M6. Levels

* **Levels 1-4:** as in the skill today, applied per tick.
* **Level 5 (item 32):** at a stop condition, instead of escalating, decide within a written policy `monitor_policy` in the manifest's `authorization_policy`. Proposed allowed kinds, each with limits:
  * a fix outside the bundle source in listed paths;
  * a spike to settle a design question;
  * a second build of a listed scratch instance to compare;
  * accepting a listed kind of gate warning.
  * Never: grants or permissions, job settings (other than M1's own pause), production, destroy or recreate, `main`, secrets, manifest or plan edits outside the listed paths.
  * Every level 5 decision is a journal entry with the policy line it used and is reported like an escalation (notify, no wait).
* **Shadow first** (item 32, confirmed 2026-12-19): with `level = 5` and `level5_mode = shadow`, the monitor acts at level 4 and records what level 5 would have decided; the owner reviews these entries before `level5_mode = live` (Q3).

### M7. Genie One front door additions (item 36)

New catalog steps: `monitor start` (set the monitor job's parameters and unpause it), `monitor status` (journal summary: level, repairs used, open escalations), `answer <escalation_id> <option>`, and `monitor stop` (pause). Genie One is the owner's console; the job does the watching.

### M8. Setup and packaging

Setup creates the monitor's Genie Code automation, owned by `monitor_run_as`, like the runner's and integrator's. Setup also publishes the monitor skill as today. No new grants when the monitor runs as the owner. With a service principal, the existing monitor grants apply, and the builder sandbox steps are unavailable (README says so).

## Devin today vs this monitor

| | Devin | Databricks monitor |
|---|---|---|
| Wakes | Long-lived session, polls | Job every 10 min; agent only on change |
| Identity | Dedicated service principal and GitHub token | Owner (default) or service principal |
| State | Session memory | Journal file (survives every tick) |
| Escalation | Session chat or Slack, waits | Slack connector or failure email; answer via Genie One |
| Spikes | In its VM | Throwaway sandbox |
| Second builds | No | Through the owner's builder sandbox (level 5) |
| Cost | ACUs | Serverless ticks and Genie usage on changes only |
| PR review at the end | Yes | Genie Code task with GitHub connector, if job tasks can use it (S3); otherwise a review summary in the session file |

## Spikes before building

* **S1 tick end to end:** a hand-made monitor job on a scratch build with one planted transient failure. The tick reads the run, writes the journal and repairs. Measure tick time, turns, Genie usage, and whether the classifier blocks a repair or a push.
* **S2 sandboxes from a Genie Code job task:** create, use and delete a non-persistent sandbox. Run a command in the owner's persistent sandbox when the task runs as the owner, and confirm 403 when it runs as a service principal.
* **S3 connectors in job tasks:** can a Genie Code job task post to Slack and read GitHub through the owner's connectors? Does the failure email carry the `ESCALATION:` text?
* **S4 answer round trip:** Genie One writes an answer into the journal through the builder sandbox, and the next tick acts on it.
* **S5 overlap and pause:** a tick that runs past 10 minutes skips the next one, and `tick_pause` pauses the schedule after the final report.

## Phases

1. S1-S5 on a scratch instance (each spike records its evidence in `scratch/spike-genie-monitor/out/`).
2. M2 journal helper and tests; M1 `tick_check` logic and tests (pure functions over recorded run JSON).
3. M3 skill tick mode; M6 policy schema in `validate_manifest` and tests.
4. M1 job and M8 setup in the bundle; M7 front-door steps (with item 36 D4 helpers).
5. Acceptance run (Goal) at level 4, then one build at level 5 shadow; owner reviews the shadow entries.
6. Retire Devin for the next real build if the acceptance run and the shadow build pass; Devin remains an option through the same skill.

## Risks

* **Running as the owner gives the monitor the owner's rights.** Today's guardrails are skill rules; the run-as identity no longer enforces them, as Devin's narrow service principal did. Mitigations: the policy file, the journal audit trail, trailers on every commit, and `tick_check` refusing to start the agent if the build job or `build_root` differs from the parameters.
* **Classifier blocks.** An unattended tick may be blocked on a legitimate push or repair; it then escalates rather than retries (S1 measures this).
* **Genie usage limits** stop ticks like interactive sessions; a failed tick emails the owner.
* **A forgotten monitor job** keeps ticking. `tick_pause` and the M7 `monitor stop` handle it; `tick_check` also pauses after 24 h with no build run.

## Questions for the owner

* **Q1 Cadence:** a monitor job every 10 minutes instead of a scheduled task, since scheduled tasks cannot run that often. Recommended: yes.
* **Q2 Identity:** run as the owner (needed for second builds through the builder sandbox) or as a service principal (narrower, no builder sandbox)? Recommended: owner, as you described.
* **Q3 Level 5:** shadow first for one build (item 32), or live from the start? Recommended: shadow first.
* **Q4 Level 5 policy:** which kinds in M6 to allow, and which instances count as scratch for second builds.
* **Q5 Escalation:** Slack (if S3 passes) or failure email plus Genie One answers?
* **Q6 Devin:** keep the skill usable by Devin (tool-agnostic sections plus a tick mode section)? Recommended: yes.
