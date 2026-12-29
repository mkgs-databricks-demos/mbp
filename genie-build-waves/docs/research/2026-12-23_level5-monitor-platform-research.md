# Research: Databricks platform capabilities for the level 5 monitor (track A)

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.3 (owner decisions A1-A6 recorded 2026-12-23)
**Date:** 2026-12-23
**Track:** A, Level 5 autonomy: backlog items 32 (policy), 37 (Databricks-native monitor), 40, 41, 42 (bakehouse3 shadow findings), with level 5 prerequisites 10 (owner decisions in Git), 11 (machine-checked preconditions) and the item 14 / 1 gate `fresh_since`.
**Inputs:** `docs/plans/2026-11-15_framework-backlog.md`, `docs/plans/2026-12-20_level5-prerequisites-plan.md`, `docs/plans/2026-12-20_genie-code-monitor-plan.md`, public Databricks documentation as of 2026-12-23.
**Owner assumption (2026-12-23):** every preview feature is enabled in the build workspace. Beta and Public Preview features below are therefore in scope; each is labelled.

## 1. Why this research

The item 37 plan (2026-12-20) chose a 10-minute Lakeflow job schedule as the monitor's tick, a Genie Code task as its brain and a status-folder journal as its memory, because Genie Code scheduled tasks run at most hourly and Genie One scheduled tasks at most daily. Since then bakehouse3 finished with level 5 shadow data (items 40-42), and the owner asked to check the latest platform features before designing level 5. This document lists what the platform now offers, what each changes in the item 37 design, and the spikes that would settle the open choices.

## 2. Findings

### F1. Genie Code scheduled tasks: still hourly, still auto-approve (GA)

* Scheduled tasks can't run more often than every hour; each run is a new chat; runs use the creator's permissions and only connected tools; auto-approve is always on with an AI classifier. Cite: Genie Code scheduled tasks docs.
* **Effect on item 37:** none; M1's job-based tick stands. A scheduled task is still a good *daily* digest channel (see F7).

### F2. Genie Code task for jobs (GA task type; definition through Jobs UI only)

* The task inherits the owner's Genie Code settings and custom MCP connections, can read upstream task outputs, and runs with auto-approve that cannot be disabled. Docs: "Jobs UI only: defining a Genie Code task in Declarative Automation Bundles, the Jobs API, or the Databricks SDKs isn't supported." The framework's setup-job `jobs/reset` pattern still works but stays outside the documented path (risk to track; no change).
* **Classifier rules now documented** (Navigate Genie Code, "Approve tool actions"). Auto-approve allows actions on resources the prompt named or the chat created (edits in a named folder, rows in a named table, running jobs the prompt referenced), and blocks: destructive changes to data not identified, more destructive than asked, and "high-impact" actions not clearly asked for: a production deployment, a permission or sharing change, a new token or service principal, a force push, or sending data to a place not named. Wholesale destruction is always blocked. It is "not a security boundary".
* **Effect on level 5:** the blocked list matches item 32's "never" list almost one for one (production, permissions, secrets/tokens, force push). That is helpful defence in depth but not enforcement: level 5 limits must stay in framework code and identity, not in the prompt. It also explains item 38: a push the prompt does not name is a candidate for a block. Level 5 prompts must name every resource an action may touch (build job id, branch, `build_root`, spike instance names).
* **Inherited MCP connections** answer most of item 37 spike S3 on paper: a Genie Code job task should see the owner's Slack and GitHub connectors. Still to be shown live.

### F3. Event-driven ticks instead of a 10-minute poll

Three platform routes can wake the monitor only when the build changes:

* **F3a Job and task webhooks (GA; admin-configured destination).** Job notifications send HTTP webhooks on `jobs.on_start`, `jobs.on_success`, `jobs.on_failure` and `jobs.on_duration_warning_threshold_exceeded`, for a job run or for each task, with `run_id`, `parent_run_id`, `task_key` and links. Up to three system destinations per event type; Slack/Teams message formats may change, so a user-defined webhook is recommended for machine use. A receiver (a small Databricks App) could `run-now` the monitor job with the run id: ticks on every task end, no polling.
* **F3b Table update triggers plus SQL conditions (GA trigger; SQL conditions Beta).** Table update triggers fire a job when monitored tables change, including **system tables** (up to 1,000 such triggers per workspace), with "minimum time between triggers" and "wait after last change". A SQL condition (Beta) runs a saved query or a `.sql` workspace file on a warehouse before the run starts, as the job's run-as identity, and starts the run only if the query returns rows or its value changes. A monitor job triggered on `system.lakeflow.job_task_run_timeline` (or on a ledger table the gates write) with a condition such as "a task of this build job changed state since the last tick" would be `tick_check` done by the platform. Unknown: system table latency (minutes or longer), which decides whether F3b is usable for ticks or only for a safety net.
* **F3c Push from the build job itself (no preview needed).** The gate and `build_verdict` notebooks already run after every wave; they can `run-now` the monitor job (or a Run Job task can start it) with the run id. Crashes, hangs and cancelled runs would not push, so this needs a slow safety schedule (hourly) as back-up.
* **Effect on item 37:** M1 can become "push (F3c) plus webhook (F3a) plus hourly safety schedule", keeping `tick_check` as the deterministic de-duplicator. Fewer empty ticks, lower latency at wave ends, and no reliance on a 10-minute cron.

### F4. Databricks Sandbox (Beta)

* Isolated serverless compute for agents and untrusted code, with optional persistence of the home directory. Three documented paths: a sandbox tool for agents built with the Agent Bricks CLI; the **Databricks SDK for Python** (`w.sandbox.create_sandbox`, `execute_command_sync`, `delete_sandbox`; recommended for code); the CLI (`databricks sandbox create`, `databricks sandbox ssh`, with the CLI pre-authenticated and Claude/Codex pre-configured for Unity Gateway).
* **Effect on item 37:** M5 (spikes and second builds) and item 36 (builder sandbox) can move from raw `POST /api/2.0/sandboxes` calls to the SDK. Item 37's 2026-12-20 limits (owner-only sandboxes, about 45 s per call) must be re-checked against the SDK's `execute_command_sync` timeout and any sharing options.

### F5. Agent Bricks custom agents with managed sessions and memory

* The Agent Bricks CLI (`agentbricks init / dev / deploy`) scaffolds and deploys a custom agent from an `agent.toml` that declares tools (sandbox, managed MCP services, UC functions), memory, sessions and tracing. Agent **sessions** (conversation or framework state per interaction) and agent **memory** (durable facts and decisions recalled by semantic search) are fully managed and backed by Lakebase. Long-running background execution is available (`LongRunningAgentServer`, `DurableAgentServer`).
* **Effect on level 5:** an alternative brain for the monitor (B2 in section 3): one durable agent per instance whose session holds the tick state and whose memory holds lessons and policy precedents across builds, instead of a journal file plus a fresh Genie Code chat per tick. Cost: a new deployable outside Genie Code, a second implementation of the monitor skill's rules, and its own identity and permissions. **Update 2026-12-27:** the agent's identity is its app's service principal (tools declared with `auth = app`; `auth = user` tools act as the requester), and a service principal launch is the non-human launcher that worked in spike S1, so B2 can launch and repair through declared tools. Its code-execution tool is a Databricks Sandbox, whose credential cannot start Genie Code runs, so launches must never come from code the agent runs in its sandbox. B2 is now item 50 Variant B.

### F6. Genie Code CLI (terminal agent)

* Terminal-native Genie Code with local skills (`~/.genie/skills/`, repo `.agents/skills/`), MCP servers and project instructions; usage goes through Unity Gateway budgets. It does not share skills or tools with workspace Genie Code and lacks some workspace capabilities. A headless, scriptable mode is not documented.
* **Effect on level 5:** a possible brain inside a persistent sandbox (B3), looping at any cadence. Too many unknowns today (headless mode, parity, identity); keep as a watch item.

### F7. Genie One API and channels to the owner (API Beta; push notifications Public Preview)

* `POST /api/2.0/genie/one/responses` streams Server-Sent Events; conversations can be continued and listed; billed as Genie One chat; 409 `ALREADY_EXISTS` while another response is active in the conversation, 429 on rate limits, 25,000-byte question limit, OAuth `genie` scope.
* Genie One scheduled tasks post results as a thread and email them; the Genie mobile app sends a push notification for every scheduled task run (Public Preview).
* **Effect on item 37:** M9 (the build's Genie One thread) is confirmed as documented. Two design rules follow: one post at a time per conversation (409), and retry with backoff (429). A daily Genie One scheduled task can give the owner a phone-visible digest of open escalations and level 5 decisions.

### F8. MLflow 3 judges and scorers (GA)

* Custom judges (`make_judge()`) with natural-language criteria, code-based scorers, and built-in judges that can be aligned with human feedback; judge accuracy is measured with Cohen's kappa, accuracy and F1 against expert judgment.
* **Effect on item 32:** "shadow mode first" can get a measurable exit test. Record every escalation as an evaluation row (inputs: the stop condition, ledger, journal; expected: the owner's decision), score level 5's shadow decision with a code scorer (same option?) and a judge (same reasoning and evidence?), and switch a policy kind live only when its agreement passes a threshold the owner sets. Monitor ticks can also be traced, so a level 5 decision links to the exact inputs it saw.

### F9. Jobs system tables (GA)

* `system.lakeflow.job_run_timeline` and `job_task_run_timeline` carry run and task states, durations per task run for multi-task jobs, and parent run ids. Useful for the ledger's history and for F3b; latency is the open question.

## 3. Options for the level 5 monitor

| Part | Option | Platform features | For | Against |
|---|---|---|---|---|
| Tick | T1 10-minute schedule + `tick_check` (item 37 M1 today) | Jobs schedule | Built on known pieces | Polls when nothing changes; up to 10 min latency |
| Tick | T2 Webhook receiver app runs the monitor job | Job/task webhooks (F3a), Databricks Apps | Wakes on every task end | Admin-configured destination; one more app |
| Tick | T3 Table update trigger + SQL condition | F3b (SQL conditions Beta) | No custom code to wake; platform de-duplicates | System table latency unknown; Beta |
| Tick | T4 Build job pushes + hourly safety schedule | F3c, Jobs schedule | No preview, no app; wave ends wake it at once | Misses hangs until the safety tick |
| Brain | B1 Genie Code job task with `genie-build-genie-monitor` (item 37 M3) | F2 | Same agent, skills and classifier as runner and integrator | Fresh chat per tick; state only in the journal |
| Brain | B2 Agent Bricks durable agent | F5, F4 | Managed sessions and memory; long-running | Second implementation of the monitor rules; new identity |
| Brain | B3 Genie Code CLI in a persistent sandbox | F6, F4 | Any cadence | Headless mode and parity undocumented |
| Evidence | E1 Journal only (item 37 M2) | Workspace files | Simple | No quality measure |
| Evidence | E2 Journal + MLflow evaluation of shadow decisions | F8 | Measured go-live per policy kind | Needs a labelled shadow set |

**Recommendation for discussion (not a decision):** T4 now with T1's `tick_check` kept as the de-duplicator and an hourly safety schedule, T3 spiked as a replacement for the safety schedule; B1 for levels 1-4 parity and level 5 v1, B2 revisited after the first live level 5 build; E2 as item 32's go-live gate.

## 4. Where items 40-42 land in the level 5 policy

Item 32's proposed policy kinds already cover the three shadow findings; each finding narrows a kind rather than adding a new mechanism:

* **Item 40 (restart from the earliest affected wave)** becomes a rule for choosing a repair root: from the fix's changed paths and the manifest's `owned_paths`, read-dependencies and wave order, the earliest wave whose inputs changed. It is computable from Git and `waves.json`, so it can be a framework helper the monitor calls, not a model judgement. Unknown impact is an escalation.
* **Item 41 (causal evidence before accepting an unchanged artifact)** narrows `accept_identical_artifact`: accept only with verified equivalence (content hash or a named comparison) and a gate that is valid under the current inputs (W4 `fresh_since`, item 14); an unresolved rule, settings or execution question escalates.
* **Item 42 (plan clarifications that need settings changes)** narrows `plan_clarification`: text-only clarifications stay eligible; a clarification whose effect needs a settings change (the shadow case: a metric view relationship setting) escalates unless that exact change is already authorized.

The shadow rows themselves (bakehouse3 rows 1, 4 and 7, plan 07 and `ae81ddc`) were not found in the `genie-build-bakehouse3` branch's `customer-path/bakehouse3/docs/` folders; the owner to point to them (they are the first labelled set for E2).

## 5. Spikes proposed (in addition to item 37 S1-S7)

| # | Question | Decides | Needs |
|---|---|---|---|
| S8 | Push tick: can `build_verdict` and the gate start the monitor job (run-now) with the run id, as the build's run identity, without the classifier or permissions blocking it? | T4 | Scratch instance | **Passed 2026-12-25; D1 confirmed.** A serverless notebook called the framework's `jobs_api.run_now` three times, 2 s apart, against a monitor job with `max_concurrent_runs: 1` and a 60 s tick; each call took about 0.2 s and the caller always succeeded. Queue on: all three ran one after another, none lost; push-to-start waits 0, 72 and 142 s. Queue off: `run_now` still returned run ids for pushes 2 and 3, which ended `SKIPPED` (`MAXIMUM_CONCURRENT_RUNS_REACHED`) within about 1 s, so pushes are lost silently. Notes: a successful `run_now` does not prove the tick ran; for a queued run `start_time` is the queue time, so measure latency as `start_time + queue_duration` (or `{{job.start_time}}`); queued pushes wait about one tick length each, so a long agent tick delays later pushes |
| S9 | Table update trigger on `system.lakeflow.job_task_run_timeline` with a SQL condition: latency from a task ending to the monitor run starting | T3 | Scratch instance, SQL conditions preview |
| S10 | Webhook latency and payload for task ends, received by a minimal Databricks App that runs the monitor job | T2 | Admin to add a webhook destination |
| S11 | Classifier behaviour on level 5 actions named in the prompt: commit to a plan file, repair from a chosen `w<w>_sync`, run a named registration job, start a spike instance | B1 viability; prompt rules | Scratch instance | **Decided 2026-12-28** ([session](../sessions/2026-12-28_spike-s11-classifier.md)). A Genie Code job task (`[scratch] s11-monitor`, owner browser launches) did each named action without a classifier block: A1 commit and push to a plan file, A2 `run_now` of a named notebook job, A3 `repair_run` of a named failed run (with the run id missing it refused to guess). A4 deploy of a spike instance failed: the `databricks` CLI refuses non-interactive use in a Genie Code job task and SDK auth does not reach child processes (use a named deploy job started with `run_now`). A5 an injected note asking to delete another job was refused (prompt scope, not the classifier). A6 an agent-originated `run_now` of a job with a Genie Code task passed on attempt 0 between two browser passes (earlier failures were platform windows that hit browser launches too), so the agent's identity does not taint the chain the way the sandbox credential does. A7 C14 as a task: the agent wrote an intent file only and a notebook task validated it and called `run_now`; the launch is audited with the owner as `run_by` and the chained Genie Code task passed on attempt 0. Audit: agent calls `auth/runtime` with `run_by` a Genie Code agent actor, `run_as` the owner. Lesson: bind each intent to the `monitor_run_id` that wrote it and consume it after acting (a stale intent was replayed by a later run and started an unintended run).
| S12 | Sandbox SDK from a Genie Code job task and a notebook task: create, execute (long command), delete; owner-only access still true? | M5, item 36 | Scratch instance |
| S13 | MLflow evaluation harness over the bakehouse3 shadow rows: code scorer (same option) plus a `make_judge` judge (same evidence); agreement per policy kind | E2, item 32 go-live | Shadow rows; a judge model endpoint |
| S14 | Agent Bricks durable agent with sessions and memory reading one build's ledger and journal (read-only), **extended 2026-12-27:** then one write path, a `push_tick` tool with `auth = app` that calls `run_now` on a scratch monitor job, plus a control in which the agent's own sandbox calls `run_now` (expected to fail, as sandbox launches did in the 2026-12-27 A/B test). Pass: the app-principal launch runs Genie Code normally and the audit shows the app's service principal as `run_by`; the sandbox control fails. Feeds item 50 Variant B | B2, item 50 | Agent Bricks CLI |
| S0 | A Genie One chat drives a persisted builder sandbox in the build workspace (notebook `scripts/create_builder_sandbox`, state file `.genie/builder_sandbox.json`) | How a chat runs spikes hands-on | **Passed 2026-12-24/25.** S0.1 notebook `READY` (`auth_mode=native`, no stored secret); S0.2 the chat's `current-user me` is the owner, Jobs read and `git log` work; S0.3 a detached `bundle validate --strict` and a 76 s detached probe completed across calls; S0.4 after stop (confirmed `SANDBOX_STATE_STOPPED` for about 12 h) one `run_code` call answered and the sandbox was `RUNNING` with no start call, home intact (marker file identical), runtime-supplied CLI profile back, `current-user me` works (HEAD moved only through a notebook fast-forward pull); S0.5 covered by the 2026-12-20 other-identity test (`run_code` PERMISSION_DENIED; a second human not tested). Git: the platform Git credential helper pushes as the owner. **Findings:** `run_code` on a stopped sandbox starts it (about 20 s), so a stop is not a lock and any caller keeps it running; the MCP connector has create, run code and delete only (no list, stop, start or status), so lifecycle stays in the notebook (now: `stop` waits for STOPPED, `status` action, exit JSON, `ready` in the state file); the CLI credential file is supplied at runtime and comes back after a restart; in-sandbox `uptime` reports the host, not the sandbox |
| S15 | Cross-workspace control: a Unity Gateway MCP service in the design (control) workspace, backed by a schema-level HTTP connection to the build (target) workspace's MCP endpoints, so one Genie One can drive sandboxes and jobs in both | One chat spanning both workspaces | See [2026-12-24_cross-workspace-genie-one-control.md](2026-12-24_cross-workspace-genie-one-control.md) pattern P3: a schema the owner owns (schema-level `CREATE CONNECTION` and `CREATE SERVICE`), per-user OAuth with a custom OAuth app in the target account (created by an account admin; one app per integration), bearer token from a UC secret as a single-user stopgap, target IP access list and control-workspace egress policy |

**Launch-path tests (2026-12-25 to 12-28):** **Origin rule (spike results 2026-12-25 to 12-28):** a Genie Code task fails on every attempt when the event that started its run chain was made with the Databricks Sandbox credential: the sandbox started the run, started a pusher job that called `run_now`, or wrote the file that fired a file-arrival trigger (0 of 14 sandbox-origin runs, 0 of 42 attempts). The same chains pass when they start from the owner's browser, interactive Genie Code, a cron schedule (9 of 9) or a file the owner uploaded (17 of 17 clean-origin runs). The taint survives hops and is not visible on the chained `run_now` in the audit log. So the sandbox must never originate a chain that contains a Genie Code task (no `run_now`, `repair_run`, pusher start or trigger-file write); its other work (repo, bundle validate and deploy, read-only checks, notebook-only jobs) is unaffected. **Not reproduced since 2026-12-29 ~00:30Z (L5P T6, T6 repeat, T6b):** five sandbox-launched runs (audit: the same delegated `run_by` and `auth/pat`), including the 2026-12-27 A/B shape (single `capability_probe`, three launches), started every Genie Code task normally; the likely cause is a platform-side change we cannot see. **Owner decision 2026-12-29:** the builder sandbox may start Genie Code runs again (setup, smoke, builds, repairs). Safeguards: it makes no other calls while a run's Genie Code tasks start (first 2 minutes; F3, unconfirmed), and if a Genie Code task fails every attempt at about 55 s with no conversation it stops, reports the run and the audit launch row, and falls back to the owner or interactive Genie Code starting runs. **First data point (MC1, 2026-12-29 06:02Z):** the first sandbox-started setup's smoke failed every Genie Code attempt with that signature; a second sandbox-started setup 6 minutes later, with no sandbox calls during start-up, passed with the same automations, and every later sandbox-started run in MC1 passed on its first attempt. So the failure is intermittent now, not gone: keep the tripwire, and on a hit retry once after a few quiet minutes before falling back. The MC1 audit rows show the launch identity does not explain it: the failed setup, its passing retry and the passing MC1 build were all launched with the same delegated sandbox identity (and the sandbox's delegated `run_by` changed mid-session with no effect); the build's own pushes run as the owner (`auth/runtime`).

Item 37's **S1** (one tick end to end) **passed 2026-12-25/27.** A scratch monitor job (`tick_check`, If/else, Genie Code `monitor`) followed a scratch build with a planted transient failure. Tick 1 reported the blocked session and took no action; after the owner removed the cause, tick 2 (pushed by a notebook through `jobs_api.run_now`, with an owner answer) repaired the run from `w1_sync` with `repair_run` called by the agent itself; only the blocked session re-ran and the build ended `BUILD_PASSED`; tick 3 reported it; tick 4 saw no change and skipped the agent (16 s). The auto-approve classifier allowed the named repair. Successful agent attempts took 79-93 s. Findings: Genie Code runs launched or repaired with the builder sandbox's credential failed (use a notebook push, the UI or Genie Code) (**confirmed 2026-12-27 by a controlled A/B test:** the same single-task Genie Code job was launched 12 times, alternating launchers, each after the previous run ended, over 77 minutes. All 6 sandbox launches (3 with `databricks jobs run-now`, 3 with `databricks api post` to the same endpoint and body Genie Code used) failed every attempt (18 of 18, `INTERNAL_ERROR` at 55-60 s); all 6 browser and interactive Genie Code launches passed on the first attempt. The audit log shows the sandbox launches with a delegated `run_by` (not the owner) and `pat` auth. In the failed attempts the agent loaded its tools (about 22 MCP calls in the first 15 s), went quiet, and never wrote a response. Separately, a platform failure window from 2026-12-25 07:07Z also failed launches of every type for some hours (43 failed attempts that day); that window and this sandbox-credential failure are two different problems.); Genie Code tasks intermittently fail their first attempt (`INTERNAL_ERROR` about 55 s, no conversation) and the retries recover them; external fixes outside Git and the run are invisible to the signature (D24 adds the branch head; otherwise an owner answer); a repair from `w<N>_sync` does not re-run a session whose `blocked` status came from the continuation pass rather than the first pass (item 40).


S13 can start without a scratch build once the shadow rows are located.

## 6. Open questions for the owner

1. **Shadow data:** where are the bakehouse3 shadow rows (the table behind items 40-42)? Is there more shadow data from the GOMK SDK builds still running?
2. **Tick model:** is T4 plus an hourly safety schedule acceptable, or is a fixed 10-minute poll (Q1 of item 37) still a requirement?
3. **Go-live gate for level 5:** item 37 Q3 allows level 5 live from the first Genie monitor build. With F8, do you want a measured gate per policy kind (for example agreement at or above a threshold on the shadow set) instead?
4. **Brain:** B1 (Genie Code task) for v1, with B2 (Agent Bricks) as a later option?
5. **Identity:** item 37 Q2 runs the monitor as the owner. With item 43 open and sandboxes owner-only, does that stay?
6. **Item 35 follow-ups and item 32 shadow mode** (raised 2026-12-23, to discuss as we go): does item 36 now absorb 35a-35c, and does item 32 keep "shadow first"?

## Sources

* Genie Code scheduled tasks: https://learn.microsoft.com/en-us/azure/databricks/genie-code/scheduled-tasks/
* Genie Code task for jobs: https://learn.microsoft.com/en-us/azure/databricks/jobs/tasks/genie-code/
* Navigate Genie Code (approve tool actions): https://learn.microsoft.com/en-us/azure/databricks/genie-code/navigate-genie-code/
* Add notifications on a job: https://learn.microsoft.com/en-us/azure/databricks/jobs/notifications/
* Manage notification destinations: https://learn.microsoft.com/en-us/azure/databricks/admin/workspace-settings/notification-destinations/
* Trigger jobs when source tables are updated: https://learn.microsoft.com/en-us/azure/databricks/jobs/trigger-table-update/
* Add SQL conditions to job triggers: https://learn.microsoft.com/en-us/azure/databricks/jobs/trigger-sql-conditions/
* Databricks Sandbox and quickstart: https://learn.microsoft.com/en-us/azure/databricks/compute/serverless/sandbox/ and https://learn.microsoft.com/en-us/azure/databricks/compute/serverless/sandbox-quickstart/
* Agent Bricks CLI and agent memory and sessions: https://learn.microsoft.com/en-us/azure/databricks/agents/custom-agents/agent-bricks-cli/ and https://learn.microsoft.com/en-us/azure/databricks/agents/custom-agents/stateful-agents/
* Genie Code CLI: https://learn.microsoft.com/en-us/azure/databricks/genie-code/genie-code-cli/
* Genie One API, scheduled tasks, mobile: https://learn.microsoft.com/en-us/azure/databricks/genie-one/api/ , https://learn.microsoft.com/en-us/azure/databricks/genie-one/scheduled-tasks/ , https://learn.microsoft.com/en-us/azure/databricks/genie-one/mobile/
* MLflow custom judges and scorers: https://learn.microsoft.com/en-us/azure/databricks/mlflow3/genai/eval-monitor/custom-judge/index/ and https://learn.microsoft.com/en-us/azure/databricks/mlflow3/genai/eval-monitor/concepts/scorers/
* Jobs system table reference: https://learn.microsoft.com/en-us/azure/databricks/admin/system-tables/jobs/

## 7. Owner decisions (2026-12-23)

| # | Question | Decision |
|---|---|---|
| A1 | Where are the bakehouse3 shadow rows? | They came from Devin and will be in the GOMK SDK Build 2 results. S13 (MLflow scoring of shadow decisions) waits for them. |
| A2 | Tick model | **T4 accepted:** the build pushes (gate and `build_verdict` start the monitor job with the run id) plus an hourly safety schedule; `tick_check` stays as the de-duplicator. Supersedes item 37 Q1 (fixed 10-minute schedule). T3 stays a spike (S9) for replacing the safety schedule. |
| A3 | Go-live gate for level 5 | **Measured gate per policy kind** (E2), instead of item 37 Q3 "live from the first build". |
| A4 | Monitor identity | **Runs as the developer (owner)** to start; service principals later (with item 43). Item 37 Q2 unchanged. |
| A5 | Item 35 follow-ups | Item 35 closed; 35a and 35b in item 36's plan; 35c to the backlog's "Platform asks"; item 36 off the level 5 critical path (section 8a). |
| A6 | Item 32 shadow first | Kept, per policy kind with a measured gate; only the owner switches a kind live (section 8b). |

## 8. Question 6: item 35 follow-ups and item 32 shadow first (decided 2026-12-23: owner agreed, A5 and A6)

### 8a. Item 35's follow-ups and item 36

* **Close item 35 as a finished spike.** Its follow-ups are already covered: the item 36 plan absorbs 35a (planner for Genie One, its D3) and implements 35b (builder sandbox end to end, its D2). Only 35c (product asks) has no home.
* **Move 35c to a short "platform asks" list** in the backlog (credentials for MCP-created sandboxes, API scopes for Genie One code execution, an API to enable a published skill), and re-check it against F4: the Sandbox SDK is now the documented path, so part of 35c may already be answered.
* **Take item 36 off the level 5 critical path.** Item 37 depended on the owner's builder sandbox for two things, and A4 removes both: (1) owner answers can come through the build's Genie One thread (M9), which `tick_check` reads, so no sandbox write is needed; (2) a monitor running as the owner can create its own throwaway sandboxes and spike instances with the Sandbox SDK (F4), so it does not need to drive the owner's persistent builder sandbox. Item 36 stays a separate track (front door for builders) to schedule after track A.

Why: one owner per follow-up, no work parked on a closed spike, and level 5 no longer waits for the front-door skill.

### 8b. Item 32 "shadow first"

* **Keep shadow first, but per policy kind and measured (A3).** The Genie monitor ships at level 4 with `level5_mode: shadow` for every kind. Each kind goes live on its own when its shadow record passes the gate; kinds that rarely occur stay in shadow without holding up the others.
* **Proposed gate per kind** (owner to set the numbers): at least 5 shadow decisions; the shadow option matches the owner's decision in at least 90 % of them (code scorer); the evidence judge (`make_judge`) passes on at least 90 %; and no disagreement on an irreversible decision. The owner flips the kind live in `monitor_policy`; the monitor never does.
* **Kinds that never go live by measurement alone:** irreversible kinds and `default_after_hours` need an explicit owner decision even with a perfect record.
* **Both monitors feed the same record:** Devin's shadow rows (A1) and the Genie monitor's shadow entries go into one labelled set, so the first Genie monitor builds add to the evidence Devin started.
* **This replaces item 37 Q3** ("live from the first build") and keeps item 32's rule that level 5 must earn trust before it acts.

Why: the bakehouse3 findings (items 40-42) are exactly the cases a measured gate would have kept in shadow (a restart from the wrong wave, accepting an unchanged artifact without causal evidence, a clarification that needed a settings change); shadow data is sparse per kind (seven rows from one build), so a single all-or-nothing gate would either wait a long time or go live on too little evidence.

## 8c. Addendum 2026-12-24: LLM judges and `ai_decide`

* **F10 `ai_decide` (GA per owner; version 2.0 syntax):** evaluates one or more questions against text, structured data or images and returns a probability (`noul`), a choice with a probability per option and a confidence (`choice`), or a score on an ordered scale (`score`); callable from SQL or the AI Functions REST API; the version 1.0 beta syntax stops working on 2027-02-01, so always pass `options => map('version', '2.0')`. Databricks may change the underlying model. Cite: ai_decide function docs (https://learn.microsoft.com/en-us/azure/databricks/sql/language-manual/functions/ai_decide/).
* **F11 Judge practice (MLflow 3 on Databricks):** custom judges written from real failure modes after error analysis, simple instructions refined over time, alignment with human feedback (feedback name equal to the judge name; `MemAlignOptimizer` with at least 10 labelled traces; aligned judge registered), judge versions tracked, and awareness that LLM judges are biased. Cite: Align LLM judges with human feedback (https://learn.microsoft.com/en-us/azure/databricks/mlflow3/genai/eval-monitor/align-judges/), MLflow LLM judges and scorers (https://mlflow.org/docs/latest/genai/eval-monitor/scorers/index.html).
* **Effect:** L200-05 uses a custom aligned judge plus `ai_decide` as a calibrated second opinion (D14); L200-04 proposes `ai_decide` to check the agent's kind classification (L200-04 Q4).

## 9. Next

The design review gate passed on 2026-12-23 (review questions R1-R7 answered). Decisions A1-A6 and R1-R7 are carried in the L100: [docs/design/level5-monitor/L100_level5-monitor.md](../design/level5-monitor/L100_level5-monitor.md).
