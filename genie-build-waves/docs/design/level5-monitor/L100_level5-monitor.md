# Level 5 monitor — L100 (system overview)

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.2 (draft; C14, queueing, run-start push and heartbeat added 2026-12-23)
**Date:** 2026-12-23
**Status:** Draft after the 2026-12-23 design review gate (diagrams approved, review questions R1-R7 answered). Nothing built.
**Validated with:** not yet (spikes S1, S6, S8, S11, S12 and S13 pending)
**Backlog:** items 32 (level 5 policy), 37 (Databricks-native monitor), 40-42 (bakehouse3 shadow findings); prerequisites 10 (W1), 11 (W2), 1 / 14 (W4) and 43.
**Inputs:** [research v0.3](../../research/2026-12-23_level5-monitor-platform-research.md), [item 37 plan](../../plans/2026-12-20_genie-code-monitor-plan.md), [level 5 prerequisites plan](../../plans/2026-12-20_level5-prerequisites-plan.md), [framework backlog](../../plans/2026-11-15_framework-backlog.md).

This is the constitution for the level 5 monitor. It fixes the components, their contracts and the cross-cutting rules. The L200 documents in this folder apply it per component; the L300 documents hold schemas and algorithms. Where an L200 or L300 disagrees with this document, this document wins until it is changed.

## 1. Purpose and scope

The owner hands a running genie-build-waves build to a monitor that lives entirely in Databricks. The monitor does what the Devin monitor does at levels 1-4 (report, repair, fix and repair, act for the owner) and adds level 5: at a stop condition it **decides for the owner** within a written policy, instead of always escalating.

In scope:

* the monitor job, its triggers and its state;
* the level 5 policy (`monitor_policy`), its decision kinds and their narrowing rules (items 40-42);
* the per-kind go-live gate and its evaluation harness;
* the owner channels (repo, Slack, job failure message, Genie One thread);
* spikes and second builds that level 5 starts.

Out of scope: the Genie One front door for builders (item 36, separate track); service principal identity for the monitor (later, after item 43); changes to levels 1-4 beyond what the tick model needs.

## 2. Background

* **Levels 1-4 today** run in Devin with the `genie-build-monitor` skill, a dedicated service principal and a long-lived session.
* **Most level 4 escalations were decisions, not missing actions** (item 32): accept a republished artifact, clarify a plan, re-run setup after a committed manifest edit, run a named job, clear an owner stop, choose between design options.
* **bakehouse3 shadow findings** (Devin, to be published with the GOMK SDK Build 2 results) show where an unguarded level 5 would have gone wrong: restarting from a later wave than the fix affected (item 40), accepting an unchanged artifact without causal evidence (item 41), and treating a clarification that needs a settings change as text-only (item 42).
* **Platform changes since the item 37 plan** (research F1-F9): Genie Code scheduled tasks are still hourly at most; job webhooks, table update triggers with SQL conditions (Beta), the Sandbox SDK (Beta), Agent Bricks sessions and memory, the Genie One API (Beta) and MLflow 3 judges are available. The owner assumes every preview is enabled for this work.

## 3. Principles

1. **Code and identity enforce limits; prompts only describe them.** Auto-approve's classifier is "not a security boundary". Every level 5 limit (never list, protected resources, blackout windows, budgets) is checked in framework code before an action, and again by the classifier.
2. **The prompt names every resource an action may touch** (build job id, branch, `build_root`, spike instance names, named jobs), so the classifier allows the intended action and blocks anything else.
3. **One acting step per tick.** A tick reads, decides, takes at most one acting step, records it and ends. Waiting never happens inside a tick.
4. **State lives in files, not in a chat.** Each tick is a fresh conversation; the journal, the ledger and `owner_decisions.json` are the only memory.
5. **Unknown means escalate.** Any rule that cannot be evaluated (missing evidence, unknown impact, a tie) falls back to level 4 behaviour.
6. **Earn trust per decision kind.** Every kind starts in shadow; only the owner switches an eligible kind live; irreversible kinds and `default_after_hours` never go live on their record alone.
7. **Every level 5 decision is reversible or reported as not, and is logged with its undo.** The owner can veto after the fact.
8. **Deterministic first.** Anything computable from Git, the manifest, the ledger or the Jobs API (restart point, equivalence, precondition checks, de-duplication) is a framework helper, not a model judgement.

## 4. Architecture

> See [docs/diagrams/mermaid/01_level5-monitor-architecture.md](../../diagrams/mermaid/01_level5-monitor-architecture.md)

The build instance gains a **monitor job** (in the same bundle). The build pushes it at every wave end; an hourly safety schedule covers crashes, hangs and cancellations. `tick_check` (a notebook, no model) decides whether anything changed; only then the **monitor task** (Genie Code with the `genie-build-genie-monitor` skill) runs. The monitor reads and writes four state files, acts on the build job, and reaches the owner through four channels. At level 5 it may start throwaway sandboxes and spike instances. Shadow and live decisions feed an MLflow evaluation that gates each decision kind.

## 5. Component inventory

| # | Component | What it does | Where | Detailed in |
|---|---|---|---|---|
| C1 | Push hooks | `w<w>_gate` and `build_verdict` start the monitor job (fire-and-forget run-now) with the build run id and a reason | `src/notebooks/` (gate, verdict) | L200-01 |
| C2 | Monitor job | Tasks `tick_check`, `tick_needs_agent`, `monitor`, `tick_pause`; hourly schedule; `max_concurrent_runs: 1`; runs as the developer | `resources/` (instance bundle) | L200-01 |
| C3 | `tick_check` | Reads build runs, repair history, journal and Genie One thread; outputs `needs_agent`, `pause` | `src/notebooks/` | L200-01 |
| C4 | Monitor skill `genie-build-genie-monitor` | Tick mode: follows `genie-build-monitor` sections 1-4 by reference, adds level 5 | `src/skills/` | L200-02 |
| C5 | Tick journal | Cursor, last seen states, open escalations, Genie One `conversation_id`, budgets used | `<build_root>/<status_dir>/monitor/journal.json` (gitignored) | L200-03 |
| C6 | Git journal | Lessons and actions, append-only | `<plans_dir>/monitor.journal.json` | L200-03 (exists) |
| C7 | Build ledger | Build-level verdict, budget, requests | status folder (exists) | L200-03 (exists) |
| C8 | Owner decisions | Owner and level 5 decisions (W1), `decided_by` owner or `monitor_level5` | `<plans_dir>/owner_decisions.json` | L200-03 |
| C9 | `monitor_policy` | Decision kinds, their mode (shadow or live), limits and gate thresholds | manifest `authorization_policy.monitor_policy` | L200-04 |
| C10 | Decision helpers | Restart point (item 40), artifact equivalence (item 41), settings-change detector (item 42), precondition checks (W2) | `src/notebooks/` | L200-04 |
| C11 | Spike runner | Throwaway sandboxes (Sandbox SDK) and generated spike instances | `src/notebooks/`, `scripts/` | L200-07 |
| C12 | Owner channels | Repo escalation file, Slack, job failure message, Genie One thread | skill and notebooks | L200-06 |
| C14 | Guarded executor `monitor_act.py` | The only route for acting steps at every level: re-checks guard, budget and (level 5) the decision frame; writes the journal action and the decision record | `scripts/` | L200-04 |
| C13 | Evaluation harness | Labelled shadow set (JSON Lines in Git) loaded into an MLflow evaluation dataset; code scorer and evidence judge; per-kind eligibility report | `src/eval/` | L200-05 |

## 6. The tick

> See [docs/diagrams/mermaid/02_tick-sequence.md](../../diagrams/mermaid/02_tick-sequence.md)

* **Triggers (decision A2):** push from C1 at run start (first wave's sync), at every wave end and at the verdict; hourly safety schedule; the monitor job queues pushes so none is lost. Optional later: a table update trigger with a SQL condition (spike S9) to replace the safety schedule.
* **De-duplication:** `tick_check` compares the run's task states, repair ids and the thread's newest owner message with the journal cursor. No change, no agent. Pushes that arrive during a tick wait in the job queue (`max_concurrent_runs: 1`, queue on) and cost seconds when nothing changed. `tick_check` writes a heartbeat file each run.
* **One acting step:** repair, fresh run, commit and push, spike step, second-build step, escalation or a level 5 decision record. Then the journal is written and the tick ends.
* **Pause:** after the final report, `tick_pause` pauses the monitor job's own schedule (the only job setting the monitor may change). A push still starts a run while the schedule is paused.

## 7. Level 5 decisions

> See [docs/diagrams/mermaid/03_level5-decision-flow.md](../../diagrams/mermaid/03_level5-decision-flow.md)

### 7.1 Decision kinds in v1 (decision R1)

| Kind | Meaning | Narrowing rule | Reversible |
|---|---|---|---|
| `choose_restart_point` | Pick the repair root after a fix | Earliest wave whose inputs the fix changed (item 40 helper); unknown impact escalates | Yes |
| `accept_identical_artifact` | Accept a republished artifact that matches its source | Verified equivalence and a gate valid under current inputs (item 41); an unresolved rule, settings or execution issue escalates | Yes |
| `plan_clarification` | Plan or manifest text edits that do not change `owned_paths`, scope, waves or authorizations | Escalate when the clarification needs a settings change that is not already authorized (item 42) | Yes |
| `rerender_setup` | Re-run setup that only re-renders committed changes | Setup diff limited to prompts and graph from committed files | Yes |
| `run_named_job` | Run a job listed by name in the policy | Listed jobs only, never production | Per job (listed) |
| `clear_owner_stop` | Clear an owner stop whose precondition is machine-checked | Precondition (W2) names the stop and passes | Yes |
| `design_spike` | Settle a design question with a parallel spike | Spike budget, `max_parallel_spikes`, timeout | Yes (throwaway) |
| `second_build` | Build a listed scratch instance to compare | Listed scratch instances only; never the monitored instance or production | Yes (scratch) |
| `listed_path_fix` | A fix outside the bundle source in listed paths | Listed paths only; tests unchanged or replaced (item 28) | Yes (revert commit) |

Not in v1: accepting a listed gate warning; `default_after_hours` (never on by measurement).

### 7.2 Never, at any level

No merge or push to `main`; no destroy or recreate (one exception: spike instances the monitor created, D19); no grants, permissions, secrets, tokens or groups; no production targets; no job settings except the monitor's own pause; no assertion removed without a replacement; no action touching a protected resource or inside a blackout window; no manifest or plan edits outside a kind's limits.

### 7.3 One option, several options

With one real option a live kind takes it. With several, a `design_spike` runs one session per option (generated spike manifest or one sandbox per option) and the monitor takes the single winner (pass first, then smallest change, then fewest repairs). A tie or no pass escalates.

### 7.4 Recording

Every live level 5 decision is an entry in `owner_decisions.json` (shadow decisions go to the labelled set and the tick journal instead, so the gate and integrator never apply them; L200-03) with `decided_by: monitor_level5`, `policy_kind`, options with evidence (file and line), `taken`, `reversible`, `undo`, the policy line, and spike results when any. It is reported on every owner channel without waiting.

## 8. Go-live per decision kind

> See [docs/diagrams/mermaid/04_policy-kind-go-live.md](../../diagrams/mermaid/04_policy-kind-go-live.md)

* **States:** shadow, eligible, live; a disagreement or veto returns a kind to shadow.
* **Gate defaults (decision R2), set per kind in `monitor_policy`:** at least 5 shadow decisions; the shadow option matches the owner's in at least 90 % (code scorer); the evidence judge (`make_judge`) passes at least 90 %; no disagreement on an irreversible decision.
* **Labelled set (decision R3):** JSON Lines in Git, one row per escalation: inputs (stop condition, ledger and journal excerpt), the shadow decision, the owner's decision, labels. Devin's bakehouse3 rows and the Genie monitor's shadow entries share it. The harness loads it into an MLflow evaluation dataset and writes a per-kind eligibility report.
* **Who flips:** only the owner, in `monitor_policy`. The monitor reports eligibility; it never changes a kind's mode.

## 9. Interface contracts (summary; schemas in L300)

| Contract | Producer and consumer | Key fields |
|---|---|---|
| Push | C1 to C2 | `build_job_id`, `build_run_id`, `reason` (`wave_end`, `verdict`), `wave` |
| Tick output | C3 to C2 and C4 | `needs_agent`, `pause`, `changes[]`, `owner_answer` |
| Tick journal | C4 and C3 | `cursor`, `actions[]`, `escalations[]`, `budget_used`, `conversation_id`, `shadow[]` |
| Owner decision entry | C4 and owner to integrator, gate, C13 | W1 fields plus `policy_kind`, `options[]`, `taken`, `reversible`, `undo`, `policy_line`, `spike` |
| `monitor_policy` | owner to C4 and C10 | `kinds[]` {`name`, `mode`, `limits`, `gate`}, `spike_budget`, `max_parallel_spikes`, `listed_jobs`, `listed_paths`, `scratch_instances` |
| Evaluation row | C4 and owner to C13 | `escalation_id`, `kind`, `inputs`, `shadow_option`, `owner_option`, `evidence`, `labels` |

## 10. Technology decisions

| Decision | Choice | Feature status | Rationale | Alternatives kept |
|---|---|---|---|---|
| Tick trigger | Push from gate and verdict plus hourly schedule (A2) | GA | Wakes at every wave end without polling; no preview needed | Table trigger with SQL condition (Beta, S9); webhooks (admin destination) |
| Brain | Genie Code job task with the monitor skill | GA task type (defined through the setup patch) | Same agent, skills and classifier as runner and integrator | Agent Bricks durable agent (sessions and memory) after the first live build |
| Identity | The developer (A4) | n/a | Owner's sandboxes and connectors; simplest start | Service principal after item 43 |
| Spikes | Sandbox SDK and generated spike instances | Beta | Documented code path; runs as the developer | Raw REST (item 36 spike) |
| Owner thread | Genie One API | Beta | Two-way thread with the owner; answers read by `tick_check` | Repo file only |
| Go-live evidence | MLflow 3 code scorer, custom judge (aligned, versioned) and `ai_decide` second opinion | GA | Measured, per kind, aligned with owner feedback | Owner review of a table |
| Notifications | Repo file, Slack (inherited connector), job failure message, Genie One thread | GA and Beta | Item 37 Q5 order | Genie One scheduled-task digest with mobile push (Public Preview) |

## 11. Cross-cutting patterns

* **Identity:** the monitor job and its automation run as the developer; item 43 must ship before any service principal instance; the monitor never runs as another user's identity.
* **Guardrails:** protected resources and blackout windows (P6) checked in code before any action and any spike; the never list in code and in the prompt; budgets from the ledger.
* **Observability:** each tick traced (MLflow tracing), linked to the build run, the journal entry and, for level 5, the decision entry; the ledger shows monitor actions per run.
* **Cost:** the agent runs only on change; Genie One posts are billed as chat (one post per tick at most); spike budgets per build.
* **Failure handling:** a classifier block escalates instead of retrying; Genie One 409 waits for the active response, 429 backs off; a failed tick emails the owner through the job failure message; a missing or unreadable state file escalates.
* **Security:** no secrets in journals or posts; spike sandboxes get no Git credential and a token only when the spike needs Databricks; orphan sandboxes removed after 2 h.

## 12. Operational standards

* **Latency:** a wave end starts a tick within minutes (push); a hang is noticed within one hour (safety schedule).
* **Escalation:** reminder at half of `max_wait_hours`; while an escalation is open, `tick_check` skips the agent.
* **Budgets:** repairs, fresh runs and spikes counted in the ledger; exhausting a budget escalates.
* **Stop:** `tick_pause` after the final report; 24 h without a build run pauses too; the owner can pause the job at any time.

## 13. Rollout and Devin

* **Phase 1:** prerequisites (item 43, W1, W2, W4, item 40 helper) and spikes (S1, S6, S8, S11, S12; S13 when the shadow rows arrive).
* **Phase 2:** build C1-C13 at level 4 with every kind in shadow.
* **Phase 3:** acceptance build (item 37 goal) at level 4 with shadow entries.
* **Phase 4:** the harness reports eligible kinds; the owner flips the first kinds live.
* **Devin (decision R6):** stays at level 4 with shadow entries for GOMK SDK Build 2 until the Genie monitor passes acceptance; both feed the same labelled set.

## 14. Work plan and documents

> See [docs/diagrams/mermaid/05_track-a-work-plan.md](../../diagrams/mermaid/05_track-a-work-plan.md)

Planned documents in `docs/design/level5-monitor/` (each L200 is one assignable workstream; those without arrows between them in diagram 05 can run in parallel):

| Doc | Covers |
|---|---|
| [L200-01 Monitor job and tick](L200-01_monitor-job-and-tick.md) (v0.1) | C1, C2, C3; push permissions; safety schedule; pause |
| [L200-02 Monitor skill (tick mode)](L200-02_monitor-skill-tick-mode.md) (v0.2) | C4; prompt rules; level 1-4 reuse; one-step rule |
| [L200-03 State files](L200-03_state-files.md) (v0.1) | C5-C8; W1 owner decisions; journal ownership |
| [L200-04 Level 5 policy and decision helpers](L200-04_level5-policy-and-decision-helpers.md) (v0.1) | C9, C10; v1 kinds; items 40-42 helpers; W2 preconditions |
| [L200-05 Go-live evaluation](L200-05_go-live-evaluation.md) (v0.2) | C13; labelled set; scorers and judge; eligibility report |
| [L200-06 Owner channels](L200-06_owner-channels.md) (v0.2) | C12; Genie One thread rules; Slack; escalation files |
| [L200-07 Spikes and second builds](L200-07_spikes-and-second-builds.md) (v0.2) | C11; Sandbox SDK; generated spike manifests; budgets |
| [L300-01 `monitor_policy` schema](L300-01_monitor-policy-schema.md) (v0.1) | validation rules, defaults, examples |
| [L300-02 Journal and decision entry schemas](L300-02_journal-and-decision-schemas.md) (v0.1) | tick journal, owner decision entry |
| [L300-03 Restart-point algorithm (item 40)](L300-03_restart-point-algorithm.md) (v0.1) | inputs, dependency walk, unknown-impact rule, tests |
| [L300-04 Evaluation dataset and scorers](L300-04_evaluation-dataset-and-scorers.md) (v0.1) | row schema, scorer and judge definitions, thresholds |
| [L300-05 Push contract and permissions](L300-05_push-contract-and-permissions.md) (v0.1) | run-now call, parameters, identities, failure modes |
| [L400 Operations runbook](L400_level5-monitor-operations.md) (v0.1) | start, watch, answer, level 5 operations, spikes, incidents, cost, recovery, checklists |

## 15. Decision log

| # | Date | Decision |
|---|---|---|
| A1 | 2026-12-23 | bakehouse3 shadow rows come from Devin and arrive with the GOMK SDK Build 2 results |
| A2 | 2026-12-23 | Tick = push from gate and verdict plus an hourly safety schedule (replaces item 37 Q1's 10-minute schedule) |
| A3 | 2026-12-23 | Measured go-live gate per decision kind (replaces item 37 Q3) |
| A4 | 2026-12-23 | Monitor runs as the developer; service principals later |
| A5 | 2026-12-23 | Item 35 closed; item 36 off the level 5 critical path |
| A6 | 2026-12-23 | Shadow first, per kind; only the owner flips a kind live |
| R1 | 2026-12-23 | v1 kinds: the six from item 32 (restart point, identical artifact, plan clarification, rerender setup, named job, clear owner stop) plus design spikes, second builds and listed-path fixes |
| R2 | 2026-12-23 | Gate defaults 5 decisions, 90 %, 90 %, no irreversible disagreement, per kind |
| R3 | 2026-12-23 | Labelled set as JSON Lines in Git, loaded into MLflow |
| R4 | 2026-12-23 | Push is a fire-and-forget run-now from the gate and verdict notebooks |
| R5 | 2026-12-23 | Monitor job lives in the instance bundle |
| R6 | 2026-12-23 | Devin stays at level 4 with shadow entries until acceptance |
| R7 | 2026-12-23 | Design docs in `docs/design/level5-monitor/` (L100, L200s, L300s) |
| D1 | 2026-12-23 | Monitor job queue on (L200-01 Q1) |
| D2 | 2026-12-23 | Push also at run start (L200-01 Q2) |
| D3 | 2026-12-23 | `tick_check` heartbeat file (L200-01 Q3) |
| D4 | 2026-12-23 | Guarded executor `monitor_act.py` (C14) at every level (L200-04 Q1) |
| D5 | 2026-12-23 | Settings detector seeded from `runtime_targets` plus known settings (L200-04 Q2) |
| D6 | 2026-12-23 | v1 per-build limits set (L200-04 Q3) |
| D7 | 2026-12-23 | Shadow decisions only in the labelled set and the journal, not in `owner_decisions.json` (L200-03 Q1) |
| D8 | 2026-12-23 | The monitor records owner decisions stated in answers, quoted; `monitor_may_record_decisions` defaults to true (L200-03 Q2) |
| D9 | 2026-12-23 | One project-level labelled set `<plans_dir>/level5_labelled.jsonl`, rows tagged with build and run id (L200-03 Q3) |
| D10 | 2026-12-23 | Monitor imports C14 in Genie Code code execution; C14 is also a stand-alone executable (L200-02 Q1) |
| D11 | 2026-12-23 | End-of-build code review with Git in the build Git folder; PR comments wait for the GitHub connector (L200-02 Q2) |
| D12 | 2026-12-23 | Tick timeout 20 minutes by default, configurable, revisited after spikes (L200-02 Q3). **Revised 2026-12-27: default 12 minutes** after spike S1 (successful agent ticks 79-93 s; owner chose 12 over the computed 5 to leave room for real builds); revisit after the first real build |
| D13 | 2026-12-24 | Project rows decide a project's gate; all projects' rows form a general record ("trained in general") (L200-05 Q1) |
| D14 | 2026-12-24 | Evidence judge per Databricks and MLflow practice (custom `make_judge`, aligned, versioned) plus `ai_decide` as a calibrated second opinion (L200-05 Q2) |
| D15 | 2026-12-24 | Evaluation on label ticks, verdict tick and on demand (L200-05 Q3) |
| D16 | 2026-12-24 | Slack answers decided by spike S3b; Slack MCP enabled (L200-06 Q1) |
| D17 | 2026-12-24 | One Genie One thread per build (L200-06 Q2) |
| D18 | 2026-12-24 | Daily Genie One digest with mobile push included (L200-06 Q3) |
| D19 | 2026-12-24 | The monitor may destroy spike instances it created (L200-07 Q1) |
| D20 | 2026-12-24 | Spike changes on `spike/<run>/<n>` branches, winner applied afterwards (L200-07 Q2) |
| D21 | 2026-12-24 | One persistent builder sandbox per owner (L200-07 Q3) |
| D22 | 2026-12-24 | General gate: 20 labelled decisions from 3 projects, 0.9 same option, 0.9 evidence pass, no irreversible disagreement (L200-05) |
| D23 | 2026-12-24 | `ai_decide` checks the agent's kind classification, confidence 0.8 (L200-04 Q4) |
| D24 | 2026-12-25 | `tick_check` signature includes the build branch's remote head SHA, so an owner push wakes the monitor; fixes outside Git and the run still need an owner answer (L200-01 3.3, L300-02) |

## 16. Open questions

1. Spike limits for `design_spike` and `second_build` (`spike_budget`, `max_parallel_spikes`, timeout): proposed in L200-07.
2. Which named jobs and listed paths a first project allows: per project, in its manifest.
3. Whether the Git journal (C6) and the labelled set should merge into one file: L200-03 and L200-05.
4. Branch for track A: `mg-genie-build-waves-level5` from `main` (recommended in the review; to confirm).

## 17. Glossary

* **Tick:** one run of the monitor job.
* **Push:** a run of the monitor job started by the build itself.
* **Decision kind:** a class of owner decision level 5 may take, listed in `monitor_policy`.
* **Shadow decision:** what level 5 would have decided, recorded while level 4 escalates.
* **Eligible:** a kind whose shadow record passes its gate; not live until the owner flips it.
* **Narrowing rule:** a condition that limits a kind (items 40-42).
* **Labelled set:** escalations with the shadow decision and the owner's decision, used to score a kind.
