# L400 — Level 5 monitor operations runbook

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.1 (draft)
**Date:** 2026-12-24
**Parent:** [L100](L100_level5-monitor.md) sections 11-13; L200-01 to L200-07; L300-01 to L300-05
**Status:** Draft, written before the build; commands are the designed interfaces (`monitor_ctl.py`, `monitor_act.py`) and are checked when they exist.
**Audience:** the developer who owns a build instance (decision A4: the monitor runs as that developer).

## 1. Before the first monitored build

| Check | How | Expected |
|---|---|---|
| Framework version | `git log -1` in the framework Git folder | includes the monitor job, C14 and the tick skill |
| Item 43 shipped | `grep -n "run_as" resources/build_waves_session*.job.yml` | both session jobs take `${var.run_as}` |
| Bundle valid | `databricks bundle validate --strict -t dev` (web terminal or builder sandbox) | OK |
| Deployed and set up | deploy, then run setup with `run_smoke=true` | smoke passes; setup output lists the `monitor` automation and `monitor_job_id` wired into gate, verdict and the first sync task |
| Automation headroom | setup output `AUTOMATION_QUOTA` line | at least 10 free (5 per instance plus spike instances) |
| Policy | setup output "effective policy" | every kind `shadow` unless you switched it; `level5_mode` as intended |
| Channels | `monitor_policy` / monitor job parameters | `escalation_channel` and `owner_slack_user_id` set if you want Slack |
| Git folder status dir ignored | setup's gitignore check | OK |

## 2. Start, watch, stop

```bash
# start at level 4 with level 5 in shadow, optional daily digest at 08:00
python scripts/monitor_ctl.py start --level 4 --max-repairs 3 --level5-mode shadow --digest 08:00
python scripts/monitor_ctl.py status     # heartbeat, level, repairs used, open escalations, eligible kinds
python scripts/monitor_ctl.py stop       # pause schedule, level 0
python scripts/monitor_ctl.py stop --archive   # also move <status_dir>/monitor/ aside
```

* **Heartbeat:** `<build_root>/<status_dir>/monitor/last_check.json` changes on every tick (push or hourly). Older than 70 minutes while the monitor is started means ticks are not running (section 6, "No ticks").
* **Journal:** `<status_dir>/monitor/journal.json`; actions, escalations and spikes in order. Never edit it by hand; use `monitor_ctl` or C14 actions.
* **Genie One thread:** "genie-build-waves monitor: <instance> build <build>" in your Genie One chat list; every post starts with `[gbw-monitor tick ...]`.
* **MLflow experiment:** `/Users/<you>/genie-build-waves/<instance>/level5` for evaluation runs.

## 3. Answering an escalation

1. Read the escalation in the Genie One thread (or Slack, the repo file `docs/monitor/escalations/<run_id>-<n>.md`, or the failure email).
2. Answer with the option number and, when it matters, your reason, for example `2 - the fix touched wave 3's model, so restart there`. Your words are quoted in the record (`monitor_may_record_decisions`, on by default).
3. Where you can answer:
   * **Genie One thread:** wakes the monitor at the next push or within the hour.
   * **Slack thread:** read per spike S3b's outcome (answer-check mode within the hour, or directly).
   * **Repo file:** edit the `Answer:` line and push to the build branch.
4. The monitor confirms in one line on every channel and acts at most one step per tick.
5. An answer can choose among the options; it cannot raise the level, widen a kind's limits or override the never list (base guardrail 10).

## 4. Level 5 operations

| Task | How |
|---|---|
| See which kinds are eligible | `monitor_ctl status` or `<plans_dir>/level5_eligibility.md`; setup prints it too |
| Switch a kind live | edit `authorization_policy.monitor_policy.kinds.<kind>.mode` to `live` in `waves.json`, commit and push, re-run setup (prints the effective policy) |
| Switch everything to shadow at once | set `level5_mode: "shadow"`, commit, re-run setup |
| Veto a level 5 decision | answer the decision post with `veto` and the action you want; the monitor records a label row, applies the `undo` from the decision entry when you choose it, and the kind is flagged `review` |
| Move a kind back to shadow | set its `mode` to `shadow` (recommended when the report shows `review: true`) |
| Label shadow decisions | answering the escalation labels it; to label old ones in bulk, use `monitor_ctl label <escalation_id> <option>` |
| Give the judge feedback | MLflow UI on the evaluation traces, feedback name `evidence_judge`, value `pass`/`fail`; after 10 or more, `monitor_ctl align-judge` registers an aligned judge version |
| Import Devin's bakehouse3 rows | `python scripts/import_devin_shadow.py <file>` once, then `monitor_ctl eval` |

Never: let the monitor edit `monitor_policy`; switch irreversible kinds or `default_after_hours` live on a record alone.

## 5. Spikes and the builder sandbox

* **Builder sandbox** `gbw-monitor-<you>` (persistent, one per owner, D21) is created on the first spike in the **build workspace** with the Sandbox SDK and the CLI authenticated as you. Inspect: `monitor_ctl sandbox status`; it stops when idle and restarts on use.
* **Running spikes:** `monitor_ctl status` lists `spikes[]` with state and timeout.
* **Cleanup:** automatic after comparison or timeout; orphans older than 2 h are removed each tick. Manual: `monitor_ctl spike-cleanup <spike_id>` deletes its sandboxes or destroys its spike instance (only instances with `-spike-` created by the monitor, D19).
* **Spike branches** `spike/<run>/<n>` are deleted when the build ends; keep one with `monitor_ctl spike-keep <id>`.

## 6. Incidents

| Symptom | Check | Action |
|---|---|---|
| No ticks (heartbeat stale) | monitor job runs list; schedule paused?; `level` default 0? | `monitor_ctl start` again; if runs fail, see their error |
| Gate shows `monitor_push: error` | the error text in the gate or sync file | 403: grant (later SP setups) or re-run setup; 404: re-run setup after a redeploy |
| `tick_check` fails `TICK_TARGET_MISMATCH` | job parameters vs journal `monitor` block | wrong instance or `build_root`; fix parameters with `monitor_ctl start` |
| Tick report `ESCALATION:` email | the escalation | answer it (section 3) |
| Monitor task blocked by the classifier | tick chat (open the run's Genie Code chat) | the action was not named in the prompt; check authorizations rendering, re-run setup; answer the escalation meanwhile |
| `AUTOMATION_QUOTA` in setup | quota line | delete leaked automations (item 39 orphans), or remove old instances |
| Genie One posts missing | heartbeat `notes` (404 preview off, 409 busy, 429) | enable the Genie One API preview; 409 and 429 clear on their own |
| Slack posts fail | first-tick start checks `routes.slack` | reconnect the Slack connector in Genie Code Customizations; escalations still reach Genie One and email |
| `pending_commits` not clearing | an active run never leaves a gap | they commit after the run; if urgent, stop the run or commit by hand with the trailers |
| Journal unreadable | `last_check.json` notes; the file | `monitor_ctl recover` rebuilds the cursor from the ledger and Git (section 8); the monitor escalates until then |
| Budget exhausted | `monitor_ctl status` | the monitor escalates; raise `max_repairs` with `monitor_ctl start --max-repairs N` if you agree |
| Wrong level 5 decision | the decision post and entry | veto (section 4); the entry's `undo` tells how to reverse |
| Spike instance stuck | `spikes[]` past `timeout_at` | `monitor_ctl spike-cleanup <id>` |
| Blackout window | heartbeat reason `blackout` | nothing to do; ticks resume after the window |

## 7. Cost governance

| Cost | Driver | Control |
|---|---|---|
| Genie Code usage | agent ticks (only on change), spike sessions | push model; `tick_check` de-duplication; Genie budgets |
| Genie One chat | one post per tick at most, the digest | combine posts; `slack_reports: false` for quieter Slack |
| Serverless notebooks | `tick_check`, `tick_report`, `tick_eval`, push calls | seconds per tick |
| Sandbox time | builder sandbox, probes | idle stop; orphan cleanup |
| Spike instances | deploy, setup, sessions | `spike_budget` 3, `max_parallel_spikes` 3, timeout 120 min |
| Judge calls | evaluation runs | cached by row and judge version |

## 8. Recovery

* **Journal lost or corrupt:** `monitor_ctl recover` rebuilds `monitor`, `cursor`, `budget_used` (from the ledger), open escalations (from repo escalation files without an answer) and spikes (from instance names); level 5 history stays in `owner_decisions.json` and the labelled set (Git).
* **Instance redeployed:** re-run setup (always after a deploy); the monitor job keeps its parameters; `monitor_ctl status` to confirm.
* **Framework upgraded mid-build:** finish or stop the build first; re-run setup; start the monitor again (start checks re-run when the skill copy changes).

## 9. Change management

* Framework changes: tests (`pytest`), `bundle validate --strict`, smoke, then a scratch build with the monitor at level 4 before any consumer instance.
* Policy changes are manifest changes: commit, push, re-run setup, check the printed policy.
* Judge changes: a new judge version re-computes eligibility; review the report before flipping kinds.

## 10. Checklists

**Before switching the first kind live:** eligibility report shows it eligible (project scope, or trained in general); its `per_build` limit reviewed; irreversible handling understood; you will watch the first live decisions.

**After each build:** final verdict and code review posted; open escalations closed; spikes cleaned; `monitor_ctl stop --archive`; `monitor_ctl eval` and read the report; lessons in the Git journal routed (`to: "framework"` requests).
