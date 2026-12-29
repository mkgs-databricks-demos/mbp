# L200-02 — Monitor skill (tick mode)

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.2 (owner answers Q1-Q3, 2026-12-23)
**Date:** 2026-12-23
**Parent:** [L100](L100_level5-monitor.md) sections 3, 5-7 and 11 (component C4; uses C3, C10, C12, C14)
**Status:** Building (2026-12-29). Built: setup creates the `monitor` automation (when the monitor job is deployed and the monitor skill published) and resets the monitor job with the real `monitor` Genie Code task (`waves_manifest.monitor_job_tasks`, `MONITOR_PARAMS`, `monitor_authorizations`); the monitor skill's "Tick mode" section; C14 `src/notebooks/monitor_act.py` and the journal module `monitor_journal.py` (levels 1-4: report, escalate, answer, lesson, repair, fresh run, end of tick; level 5 frames refused until built). Not yet: start checks (3.4), owner channels (L200-06), level 5 frames (L200-04). Spikes S1 and S11 passed; the agent's own SDK calls are a clean launch path. Live check MC2 (level 4: escalate, owner answer, repair, final report, pause) passed 2026-12-29 after fixes F1-F10.

## 1. Overview

The monitor task in the monitor job (L200-01) is a Genie Code task that loads a new skill, **`genie-build-genie-monitor`** (`src/skills/genie-build-genie-monitor/SKILL.md`). Item 37 decision Q6 stands: Devin keeps `genie-build-monitor` unchanged, and the new skill follows that skill's guardrails and sections 1-4 **by reference**, so the decision table has one source. The new skill only states what differs in tick mode and adds level 5.

One tick of the skill: read state, report, decide, take at most one acting step through C14, record, end. Waiting never happens inside a tick; the next push or the hourly schedule brings the next tick (L100 principle 3).

## 2. Dependencies

| Needs | Why | State |
|---|---|---|
| `genie-build-monitor` sections 0-10 and guardrails | Decision table, repair rules, stop conditions | Exists (235 lines) |
| `tick_check` task values (`reason`, `changes`, `owner_answer`) | What changed since the last tick | L200-01 |
| C14 `monitor_act.py`, `level5_check.py` | The only route for acting steps and level 5 frames | L200-04 |
| Tick journal and labelled set | State between ticks | L200-03 |
| Owner channels (Genie One thread, Slack, repo file, failure message) | Escalations and answers | L200-06 |
| `skill_prompt.py` | Thin prompt that loads the published skill through the Skills MCP server, then the Files API, then the workspace copy (item 34) | Exists |
| Setup automation reuse (`prior_setup_configuration_ids`, item 39) | The monitor automation is a fifth automation per instance | Exists; extend to `monitor` |

## 3. Design

### 3.1 Prompt

Setup creates the `monitor` automation (owned by the monitor job's run-as identity, decision A4: the developer) and patches the `monitor` task with `genie_task.parameters` (not `context`):

* `build_job_id`, `build_run_id`, `reason`, `changes` (`{{tasks.tick_check.values.changes}}`), `owner_answer`, `level`, `max_repairs`, `level5_mode`, `build_root`, `manifest_path`, `branch`, `tick_run_id` (`{{job.run_id}}`);
* **`authorizations` first** (the item 38 lesson: an approval only in a file the agent reads can be refused). The rendered line names the exact resources: "You may run `scripts/monitor_act.py` and `scripts/level5_check.py` for build job `<id>`, branch `<branch>` and `build_root` `<path>`; actions: repair, fresh run, commit and push to `<branch>` (fast-forward, never `main`), run the listed jobs `<names>`, start spikes in listed scratch instances `<suffixes>`, post to the build's Genie One thread and Slack channel `<id>`." Only what the level and `monitor_policy` allow is listed (L100 principle 2).
* `thin_prompt` then loads the skill (MCP `load_skill`, Files API, workspace copy), as for the runner and integrator.

### 3.2 What the tick skill changes from `genie-build-monitor`

| Base skill | Tick mode |
|---|---|
| Guardrail 1 identity via `databricks current-user me` | Identity via the SDK (`current_user.me()`); it must equal the monitor job's run-as identity recorded in the journal |
| Guardrail 2 never write in the workspace | Writes only through C14, only into `<status_dir>/monitor/` and the Git files of L200-03; everything else unchanged |
| Guardrail 4 push only while no run is active | Unchanged, enforced by C14 (it checks `list_runs(active_only)` itself) |
| Guardrail 10 escalate, then wait in the session | Escalate through C14 (all channels, L200-06), record the open escalation, **end the tick**; `tick_check` skips the agent until an owner answer or the reminder time |
| Section 0 start checks (once per session) | Once per monitored build: on the first tick (journal empty), results stored in the journal's `start_checks` and repeated only when the skill copy or identity changes |
| CLI commands (`databricks jobs ...`, `workspace export`) | Genie Code's own Jobs and workspace tools for reads; C14 for every action; `runGit` in the build Git folder for read-only Git checks |
| Section 10 Git journal append | Through C14 (`lesson` entries), same file and schema |
| Polling | Removed: ticks replace it |

Everything else (sections 1-9: finding the run, reading results, reporting, the decision table, repair, fix and repair, act for the owner, grants) is followed as written in `genie-build-monitor`.

### 3.3 One tick

1. **Load state:** journal, ledger (section 0 step 9 rules for staleness), manifest, `monitor_policy`; on the first tick run the start checks (3.4).
2. **Read what changed:** `changes` and `owner_answer` from `tick_check`; re-read the followed run and the branch head (they may have changed since `tick_check`).
3. **Report** (base section 3) on every wave that changed since the last report: one post per tick at most (L200-06), with the marker line `[gbw-monitor tick <tick_run_id>]`.
4. **Decide** with the base decision table (section 4) at the given level.
5. **At a stop condition with level 5 enabled:** classify it into a decision kind, write a proposal (`{kind, stop, options[], chosen, evidence[]}`), call `level5_check.py`; act on the frame's verdict (`allow`: act through C14 with the frame id; `shadow`: C14 records the shadow row, then escalate; `escalate`: escalate with the frame's reasons quoted).
6. **Act:** at most one acting step, always `monitor_act.py <action>`; C14 writes the journal action and any decision record.
7. **Owner answer present:** re-read run and branch, act only on the chosen option (base guardrail 10, including "goal over mechanism"); C14 records the owner decision when the answer states one (`monitor_may_record_decisions`, default on), and labels the shadow row if one is open (L200-03 3.6).
8. **End:** C14 updates the cursor; nothing waits.

### 3.4 Start checks (first tick)

Stored in the journal and reported in the first post:

* identity (3.2); effective level after the push check (`runGit` push dry-run; failure keeps level 2, as base section 0 steps 2-3);
* which skill copy is in effect (MCP, Files API or workspace) and whether it matches the repo copy at the branch head (base section 0 step 6);
* Git folder read and ledger read (base steps 9-10);
* escalation routes: Genie One thread created and its `conversation_id` stored; Slack test post when a channel is set (base step 8; L200-06);
* `monitor_policy` summary: each kind's mode and limits, the master switch, and the latest eligibility report (L200-05).

### 3.5 Level 5 rules in the skill text

* Classify honestly: when no listed kind fits, the answer is "escalate", not the nearest kind.
* Name every action with its exact resource ids and state "do nothing else": in spike S11 the agent refused a planted instruction to delete an unnamed job because the prompt forbade it (the classifier never saw the call), so the prompt scope and C14 are the guard, not the classifier.
* Say how to read ids from SDK results (for example `run_now(...)` returns a waiter: use `.response.run_id` or the API response's `run_id`); an S11 agent stumbled reading a repair id.
* Never call C14 for a level 5 action without a frame id from `level5_check.py`, and never change the proposal after the frame was issued (C14 refuses a mismatch).
* Quote the frame's checks in every report of a level 5 decision; for shadow decisions, include "what level 5 would have done" in the escalation so the owner's answer labels it.
* A `design_spike` or `second_build` is several ticks: start it (one step), then later ticks read its result (L200-07); the decision is taken in the tick that sees the single winner.

### 3.6 Limits and timeouts

* Task timeout `tick_timeout_minutes` (default 12, revised 2026-12-27 from 20 after spike S1; decision Q3); Genie Code step limit as configured. If a tick ends before recording, C14 has either recorded the step (it records before returning) or not acted; the next tick reads the journal and the run, never assumes.
* Retries: the monitor task gets the framework's `task_retries` for `start_agent_run` errors only.

## 4. Non-functional requirements

* A tick that only reports finishes in a few minutes; a tick that acts adds the action's own time (C14 calls are fire-and-forget for repairs and runs).
* Genie Code usage only on ticks with a change (L200-01); one Genie One post per tick at most.
* The skill is self-contained for tick mode and stays under about 200 lines; everything shared stays in `genie-build-monitor`.

## 5. Testing

* `tests/test_skill_frontmatter.py`: the new skill's frontmatter.
* `tests/test_skill_prompt.py`: the monitor prompt has `authorizations` first, names the build job, branch and `build_root`, lists only the actions the level and policy allow, and loads the skill by MCP, Files API, then workspace.
* `tests/test_waves_manifest.py` (or a new `test_monitor_job.py`): setup patches the `monitor` task with the parameters in 3.1, including `{{tasks.tick_check.values.changes}}`.
* **Spikes:** S1 (tick end to end with a planted transient failure: report, repair through C14, journal entries), S11 (the classifier allows the named C14 calls and blocks an unnamed action), S6 (Genie One thread post and owner reply).
* **Acceptance (item 37 goal):** level 4 build to `BUILD_PASSED` on a scratch instance with every kind in shadow; every action confirmed by Jobs API, Git and journal reads.

## 6. Deployment

* Setup publishes `genie-build-genie-monitor` with the other skills and creates or reuses the `monitor` automation.
* Instances without the monitor job do not get the automation (no change to the automation count).

## 7. Decisions (owner, 2026-12-23)

1. **Q1 How the agent calls C14:** import the module in Genie Code's own code execution from the deployed bundle files. C14 is also built as its own executable (a `python -m` entry point that can be packaged as a small SDK command line tool), so the same code runs from a notebook, a sandbox or a terminal.
2. **Q2 Code review at the end of the build:** done by the monitor task with Git in the build Git folder (`runGit`: diff of the build branch against `main`), which works in the workspace and in Genie Code job tasks. The review is written to the repo (session summary) and posted to the owner channels; the 403 seen on 2026-12-23 was only the GitHub MCP connector's write path, so pull-request comments wait for that connector, not the review itself.
3. **Q3 Tick timeout:** default 12 minutes (was 20; revised 2026-12-27 from spike S1, where successful agent ticks took 79-93 s), configurable (`tick_timeout_minutes` monitor job parameter); raised if spikes S1 and S7 show longer ticks (for example a design spike's comparison).

None open.
