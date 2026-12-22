# Plan: a repair re-runs failed and blocked sessions (backlog item 7, P1)

**Date:** 2026-12-20
**Status:** Approved 2026-12-20 (owner accepted the recommendation for Q1-Q4). Spikes S0 and S1 run 2026-12-20: **S0 passes, S1 fails for Option A as designed**. Follow-up spikes the same day: **A2 passes, S1c rules out B2, S2 passes with real Genie Code tasks** (see "Spike results"). Q5 accepted 2026-12-20: A2. Phase 1 done 2026-12-20 on `mg-genie-build-waves-failing-iterations` (from the ledger branch; session summary `docs/sessions/2026-12-20_failing-iterations-phase-1.md`). Phases 2-7 done 2026-12-22 on `mg-genie-build-waves-level5-prereqs` (see Work breakdown).
**Backlog:** item 7 in `docs/plans/2026-11-15_framework-backlog.md` (confirmed adopt); P1 in `docs/plans/2026-12-13_build-efficiency-proposals.md` (confirmed adopt). Builds on `docs/plans/2026-11-15_failing-session-iterations-design.md` (Options A and B).
**Unblocks:** item 13 (repair guide row back to a plain repair), item 14 (keep-the-run path becomes a plain repair), item 21 (`prior_status` input), and item 32's first prerequisite.

## Goal

After a fix, a plain repair re-runs exactly the sessions that need it and nothing else:

* a session that ended `fail`, `error` or `blocked` re-runs on a repair from `w<w>_sessions` (or from `w<w>_sync` when the fix was pushed);
* sessions that passed are not re-run;
* people and monitors no longer choose between "repair" and "fresh run" for a session fix. A fresh run is only needed when the job was re-patched (setup) and Jobs refuses the repair.

Done when, on a scratch instance, a wave with one passing and one blocked session is fixed and repaired once, the blocked session runs again in the same build run, the passing one does not, and the wave passes.

## Why it does not work today

Each wave's `w<w>_sessions` is a `for_each` whose nested task is the Genie Code session runner. A Genie Code task ends SUCCESS when the agent finishes, whatever status it wrote, and a repair keeps iterations that ended SUCCESS. A Genie Code task cannot fail itself, and a `for_each` runs one nested task per iteration (no second task, no nested `for_each`) (design note, "Constraint"). Jobs also cannot repair individual iterations of a `for_each` ([Troubleshoot and repair job failures](https://docs.databricks.com/aws/en/jobs/repair-job-failures/)): a repair re-runs the `for_each` task, which keeps its successful iterations.

## Design

### D1. Option A: each iteration runs a small session job

As in the design note: the `for_each` nested task becomes a **Run Job** task that starts a per-instance **session job** with two tasks:

```
session job (job parameters: session_id, wave, parent_run_id, continuation, branch, build_root, manifest_path, <rendered prompt inputs>)
  session        Genie Code task: the session runner, same configuration and prompt as today
  status_check   notebook, run_if ALL_DONE: reads <status_dir>/<parent_run_id>/<session_id>.json and
                 raises when the iteration should fail (D2)
```

A failing `status_check` fails the child run, so the iteration fails, `w<w>_sessions` fails, and a repair of the build run re-runs that `for_each` task: its failed iterations start new child runs (with the pulled fix), its successful ones are kept. The integrator, continuation passes and gate already use `run_if: ALL_DONE`, so a failed sessions task still lets the wave report why it failed.

Option B (continuation pass retries failed sessions) is rejected as the main path: it only works when the continuation task was Excluded in the original attempt, and it uses up continuation passes (design note caveats).

### D2. Which statuses fail the iteration

| Final status | Iteration | Why |
|---|---|---|
| `pass` | SUCCESS | kept on repair |
| `fail`, `error` | FAILED | the fix is in code, plan or manifest; a repair re-runs it |
| `blocked` (any `blocked_on`) | FAILED | item 7 evidence (2026-12-19): blocked sessions are cleared by a fix outside the session (an unowned file, a library release, an owner step). Once a person or the monitor has cleared the cause, re-running is what they want; until then nobody repairs |
| missing, unreadable, `in_progress` | SUCCESS | the continuation pass handles it in the same run (today's behaviour) |

This widens the design note (which kept every `blocked` SUCCESS) and P1 (which failed only `unowned_path`); decision Q1. The runner's status file still gets P1's `blocked_on` (`manual_prereq`, `unowned_path` with `paths`, `request`, `external_fix`), for reports and for the ledger, not for this rule.

### D3. Continuation passes

`w<w>_continue[k]` uses the same Run Job nested task with `continuation=k`, so a session that stopped early and then ended `fail` in its continuation is also repairable. `find_incomplete_sessions` is unchanged: it still lists sessions with no final status.

### D4. What moves one level down

* **Conversation links:** the gate result records `conversation_id` and `iteration_run_id` per session (seen in real gate results). With Option A the Genie Code task runs inside the child run, so the gate (and `find_incomplete_sessions`, which reads the sessions task's inputs) must read the child run's `session` task to get them.
* **Authorizations:** today `find_incomplete_sessions` copies rendered authorizations from `w<w>_sessions`'s `for_each` inputs. They become job parameters of the session job run, still rendered by setup only.
* **Monitor:** task outputs and conversation ids are one hop further (build run iteration, then child run).

### D5. Interim and fallback: skip passed sessions in a fresh run (P1)

When Jobs refuses a repair (the job was re-patched by setup), a fresh run is still needed. Add the P1 interim mode for that case: a job parameter `skip_passed_from_run=<run_id>`; the session job's `status_check` (or a pre-check task in the session job) copies a `pass` status file from that run, with `reused_from`, when its commit is on the branch head and skips the Genie Code task. This is also the `prior_status` input item 21 needs. Decision Q3.

### D6. Ledger and budget

Child runs belong to the session job, not the build job, so the build ledger's budget (fresh runs + repairs of build runs) is unchanged. The ledger reads conversation ids from gate results, not child runs, so it needs no change.

## Spikes before building (scratch instance, read-only on real builds)

| # | Question | Pass when |
|---|---|---|
| S0 | Is a Run Job task accepted as the nested task of a `for_each`, with `job_parameters` from `{{input.*}}`? | `jobs reset` accepts the graph and one iteration starts a child run with the right parameters |
| S1 | Does repairing the `for_each` task re-run only its failed iterations? | 2 iterations (one child run fails, one succeeds), repair from the `for_each`: one new child run, the successful iteration kept |
| S2 | Does a Genie Code task inside a child job behave like today (run-as identity, Genie Code configuration, retries, MCP connections, step limit)? | one real runner session in the child job writes the same status file it writes today |
| S3 | Start-up cost per child run | measured; acceptable if well under a minute per session |
| S4 | `{{job.run_id}}` inside the child is the child's id | confirmed; `parent_run_id` is passed explicitly |
| S5 | Does a child-job failure show the session id in the build run's UI and in `get_run` output? | the monitor can name the failed session from the build run alone |

If S0 or S1 fails, stop and come back with Option B plus D5, or keep today's fresh-run rule.

## Spike results (2026-12-20)

Throwaway jobs: parent `[scratch] spike-failing-iterations parent` (623236625503478: `w_sessions` for_each of a Run Job nested task with 2 inputs, `w_integrate` `run_if: ALL_DONE`) and child `[scratch] spike-failing-iterations child` (271609560370308). Child notebooks in `/Users/matthew.giglia@databricks.com/scratch/spike-failing-iterations/`: `status_check` fails for a session with `should_fail=true` until a flag file `fixed_<session_id>` exists (stands in for "the fix was pushed"); `session` stands in for the Genie Code task and always ends SUCCESS. Serverless compute.

| Spike | Run | Result |
|---|---|---|
| S0 | 972179049266862 | **Pass.** `jobs create` accepted a Run Job nested task with `job_parameters` from `{{input.*}}` and `{{job.run_id}}`; each iteration started a child run with the right `session_id`, `should_fail` and `parent_run_id`. The failing child failed its iteration and `w_sessions` (FAILED); `w_integrate` (ALL_DONE) still ran; the run ended `SUCCESS_WITH_FAILURES` (so `build_verdict` must keep deciding the run result) |
| S1 (child = status_check only) | same run, repair 260898884088042 | for_each part **passes**: the repair re-ran only the failed iteration (new iteration, attempt 1); the passing iteration was kept. But the repair did **not** start a new child run: it **repaired the existing child run in place** (child repair 302847759625642), re-running only the child's failed task |
| S1b (child = session, then status_check) | 1064305811358610, repair 20903013183733 | **Fails for Option A.** After the fix flag, the repair re-ran the failed iteration, which repaired its child run; the child repair re-ran only `status_check` (attempt 2, now SUCCESS). The `session` task (stand-in for Genie Code, attempt 0 SUCCESS) **was not re-run**. With a real session the fix would never be applied, yet the wave would pass on the old status file if status_check only reads it |
| Side finding | both runs | A failed `status_check` was retried once about 60 s later with no retry policy, and again with `max_retries: 0` set (attempt 1 in both runs, serverless). Any failing check must be safe to run twice; a design that re-runs the session from a failing task must tell this automatic retry apart from a repair (a repair's task run ids are listed in the run's `repair_history` entry) |

Conclusion: a failing task in a child job only re-runs itself on repair, never the Genie Code task upstream of it. Option A needs a change before it can work. Candidates for the owner (Q5):

* **A2, driver notebook re-runs the session.** The child's `status_check` becomes a driver: on a repair attempt (its task run id is in a `REPAIR` entry of the child's `repair_history`), it starts a one-task Genie Code session job with `run_now`, waits, then checks the status file; on the original attempt and on the automatic retry it only checks. Keeps the child-job layout; adds a third job per instance and a waiting notebook during re-runs only.
* **A3, no child job: the for_each nested task is the driver notebook.** It always starts the Genie Code session job and waits, then checks. Simplest graph (every repair of a failed iteration re-runs the session), but a serverless notebook waits for the whole session (hours for converge sessions), every time.
* **B2, continuation-pass retry with repair detection.** `find_incomplete_sessions` lists `fail`, `error` and `blocked` sessions when it runs inside a repair (detected from `repair_history`), and a retry mode in the runner restarts them. Only robust if a repaired `for_each` re-runs all iterations when its inputs changed; that needs one more spike (S1c) before choosing it.
* **Keep today's rule** (fresh run with `only`) and build only D5 (skip-passed fresh-run mode), which already removes most of the wasted time.

### Follow-up spikes: A2 and S1c (2026-12-20)

Extra throwaway assets: session-only job `[scratch] spike-failing-iterations session-only` (793145987563031, one task `a2_session`); S1c job `[scratch] spike-failing-iterations s1c` (1038307725269540); notebooks `a2_session`, `a2_driver`, `s1c_find` in the same scratch folder. `a2_session` stands in for Genie Code: always SUCCESS, writes `status/<parent_run_id>/<session_id>.json` (`fail` until the fix flag exists) and counts its own runs.

| Spike | Run | Result |
|---|---|---|
| A2 (child = `session`, then `status_check` driver; driver gets `{{job.run_id}}` and `{{task.run_id}}`) | parent 407443842394825, repair 745232297765671 | **Pass.** Original: session `a` pass, session `d` wrote `fail`, the driver failed `d`'s child run and iteration (`in_repair: false`). The serverless automatic retry (attempt 1, about 60 s later) was told apart correctly: its task run id was not in any `REPAIR` entry, so it only re-checked (`in_repair: false`). After the fix flag, the repair re-ran only `d`'s iteration; the child repair re-ran only the driver (attempt 2), whose task run id was listed in the child's new `REPAIR` entry (`in_repair: true`), so it started the session-only job (run 902488747061940, SUCCESS, 13 s including wait), read `pass` and succeeded. Status files: `a` ran once, `d` ran twice. Parent run ended SUCCESS |
| S1c (B2 shape: `w_find` sets task value `retry`; `w_retry` for_each over it) | 928839915481894, repair 103735950386290 | **B2 ruled out as designed.** Original `retry` = 1 item, `w_retry` ran 1 iteration. After the repair flag, the repaired `w_find` set 2 items and the dependent `w_retry` **failed at once** with `Inputs of a For each task repair must resolve to the same total iterations as the original run. Original run: 1 iterations; Repair run: 2 iterations` (CLIENT_ERROR). A repair cannot change how many iterations a `for_each` has, so a retry list that grows on repair is impossible. Not tested: a `for_each` that was Excluded in the original attempt (the real B2 shape), and same count with different contents |

What A2 means for the design:

* The child-job layout from D1 stays; only `status_check` changes: in a repair it starts a one-task **Genie Code session job** (`run_now`, then wait) before checking. So each instance has three jobs: build, session (child: placeholder `session` + driver), session-only (the Genie Code runner). Setup resets all three with the same Genie Code configuration.
* The driver needs `CAN_MANAGE_RUN` on the session-only job for its run-as identity, and reads `repair_history` of its own child run (`CAN_VIEW`).
* The driver's notebook waits while a repair re-runs a session (minutes to hours for converge sessions). Only repairs pay this; original runs keep today's cost. Set the driver's timeout above the session timeout.
* Status checks must stay idempotent: the serverless automatic retry re-runs a failed driver once, about 60 s later.
* The session's conversation id in a repair lives in the session-only job's run, which the driver records (`session_rerun.run_id`), so the gate and monitor follow that link instead of the child's `session` task (D4).

### S2: real Genie Code tasks (2026-12-20)

A scratch Genie Code automation `spike-failing-iterations:s2-session` (`genie_code/tree/159535215547297/scheduled_insights/6ffd8169c5cb4472a0d904a5c53546b7`; separate from the build, smoke and capability automations) whose prompt may only write one status file: check the fix flag, write `status/<parent_run_id>/<session_id>.json` (`writer: genie_code`, the `nonce` parameter, `fixed_flag_seen`), reply one line. It replaced the stand-in in both the child job's `session` task and the session-only job (`genie_task.parameters` from `{{job.parameters.*}}`, `max_retries: 0`).

| Step | Run | Result |
|---|---|---|
| Original | parent 1019879852432938 | **Pass.** Both iterations started child runs whose Genie Code task ran (about 58 s each), resolved every parameter (the nonce from the parent's `for_each` input reached the prompt: `n7c41a`, `n7c41e`), wrote the status file in the workspace and returned `genie_task_output.conversation_id` (159535215547298, 159535215547299). `s2e` wrote `fail`; its driver failed the child run and iteration; the serverless automatic retry only re-checked. Child runs ran as the owner (`creator_user_name`), like today's build tasks |
| Repair after the fix flag | repair 319423386381248 | **Pass.** Only `s2e`'s iteration re-ran; its child repair re-ran only the driver, which found itself in the new `REPAIR` entry and started the session-only job (run 556980100092878, trigger `ONE_TIME`, Genie Code task 59 s, new conversation 159535215547304). That session saw the flag and wrote `pass` with the session-only job's own nonce (`rerun-via-session-only-job`), which proves the re-run, not the original, wrote the file. The driver read `pass`; the parent run ended SUCCESS. `s2a` was not re-run (one conversation, original nonce) |

Not covered by S2 (check in the phase 7 scratch end-to-end with the real runner): a run-as service principal instead of the owner, MCP connections and UC Skill loading inside the child and session-only jobs, the step limit and continuation passes, and long sessions near the driver's timeout. A repair starts a **new** conversation (it does not resume the original one), so the runner's retry path must rely on the status file and summary, as continuation passes already do.

## Work breakdown

| Phase | Change | Files | Checks |
|---|---|---|---|
| 0 | Spikes S0-S5 with a throwaway job and a scratch instance | none committed (results into this plan) | table above |
| 1 | D2 rule (`iteration_verdict`) and A2 repair detection (`in_repair_attempt`, `driver_action`) in `session_status.py`; the `session_status_check` driver notebook (check, and in a repair re-run the session through the session-only job first) | `src/notebooks/session_status.py`, `src/notebooks/session_status_check.ipynb` (new) | unit tests for every status, missing/unreadable files, original / automatic retry / repair attempts; driver run against the spike jobs |
| 2 (done 2026-12-22 on `mg-genie-build-waves-level5-prereqs`: `resources/build_waves_session.job.yml` (placeholder `session` + `status_check`, run_if ALL_DONE, `session_job_id` from the bundle) and `resources/build_waves_session_only.job.yml`; both `max_concurrent_runs: 20`, queue on, monitor `CAN_VIEW`; setup job gets `session_job_id`, `session_only_job_id`, `session_check_notebook_path`. `bundle validate --strict` OK; not deployed) | Session job resource and its permissions (monitor `CAN_VIEW`), placeholder task like the build job; `max_concurrent_runs` at least the largest wave's concurrency | `resources/*.yml`, `databricks.yml` variables | `bundle validate --strict` |
| 3 (done 2026-12-22 on `mg-genie-build-waves-level5-prereqs`, code and tests only: `waves_manifest` `make_session_run_task`, `session_job_tasks`, `session_only_job_tasks`, `session_job_parameters`, `session_job_max_concurrent_runs`; `generate_wave_tasks(session_job_id=...)`; setup resets both session jobs first; `jobs_api` raises `max_concurrent_runs` only. 305 tests, `bundle validate --strict` OK. Phase 4 shipped the child-run reads; run setup on a consumer instance only after phase 7's scratch end-to-end passes) | Setup resets the session job; task graph uses Run Job nested tasks for sessions and continuation passes, with `parent_run_id` and rendered authorizations as job parameters | `setup_build_waves_job.ipynb`, `waves_manifest.py`, `authorizations.py` | `test_waves_manifest.py` (graph shape), `test_authorizations.py` (parameters, never from files) |
| 4 (done 2026-12-22 on `mg-genie-build-waves-level5-prereqs`: `session_status.iteration_session` follows an iteration's `run_job_output.run_id` to the session job run, reads its `session` task's `genie_task_output`, and prefers the latest `status_check` attempt that recorded `session_rerun` (exit value, or the JSON after ` \| ` in a failed check's error); the gate uses it and records `child_run_id` and `session_run_id` per session. Inline-runner iterations read as before. `find_incomplete_sessions` needs no change: it copies authorizations from the build job's `w<w>_sessions` inputs, which still carry the setup-rendered text. `tests/test_child_run.py` uses payloads recorded from spike S2; 317 tests, `bundle validate --strict` OK) | Gate and `find_incomplete_sessions` read conversation ids and authorizations through the child run | `wave_gate_check.ipynb`, `find_incomplete_sessions.ipynb`, `jobs_api.py` | unit tests with recorded `get_run` payloads |
| 5 (done 2026-12-22 on `mg-genie-build-waves-level5-prereqs`: runner status file gets `blocked_on` (`manual_prereq`, `unowned_path` + `blocked_paths`, `request`, `external_fix`); `gate_helpers.uses_session_jobs` and `build_verdict(session_jobs=...)` set `rerun_by` `repair` (blocked / fail / error, repair from `w<w>_sync` or `w<w>_sessions`) or `fresh_run` (inline instances); monitor sections 4, 5, 6, 8, repair guide and README now say a plain repair re-runs failed and blocked sessions, fresh run only when refused or `rerun_by: fresh_run`; keep-the-run path removed. Grep: only the inline `fresh_run` branch of `gate_helpers.py` still says a repair would not re-run them. 319 tests, `bundle validate --strict` OK. Still unverified live: that a repair rooted at `w<w>_sync` keeps passed iterations (phase 7)) | Runner `blocked_on`; monitor skill sections 4, 5, 8 (repair re-runs failed and blocked sessions; fresh run only when the repair is refused); repair guide and README rows back to a plain repair (item 13), item 14's keep-the-run path removed | runner, monitor skills; `docs/prompts/repair-failed-wave.md`, `README.md`, `docs/manifest-schema.md` | grep that no doc still says a repair keeps blocked sessions |
| 6 (done 2026-12-22 on `mg-genie-build-waves-level5-prereqs`: build, session and session-only jobs get parameter `skip_passed_from_run` (default empty; `waves_manifest.BUILD_JOB_PARAMS`, `build_job_parameters`, forwarded to each session job by `make_session_run_task`). Session job graph is now `reuse_check` (notebook `session_reuse_check`, never raises, task value `reused`) -> `reused` (If/else) -> `session` on outcome false; `status_check` depends on `reuse_check` and `session`, run_if ALL_DONE, so it still runs when `session` is Excluded. `session_status.reuse_decision` reuses only a `pass` source status, not a continuation, no status file in this run yet, every listed file committed on head and clean (`reuse_git_facts`), and no plan-file commit after the source status file; `reused_status` adds `reused_from` {run_id, original_run_id, head, copied_at}; `iteration_session` marks reused iterations (no conversation, no warning). 340 tests (incl. a real-repo commit-on-head test), `bundle validate --strict` OK. Scratch run on `-fi-e2e` (setup 638968939842974): fresh run 1143138491362 with `skip_passed_from_run=941454573938971` after a plan-02 change: 01 reused (child 170263880066488, `session` EXCLUDED, status copied with `reused_from`), 02 re-ran (`plan file changed`, child 538828478495203, new conversation 2179172987187262); gate recorded 01 with no conversation; verdict `BUILD_PASSED`, `PARAMETER_OVERRIDE: skip_passed_from_run` noted; run SUCCESS) | D5 skip-passed fresh-run mode (if Q3 = yes) | session job pre-check, `session_status.py` | tests: commit on head vs not, reused status has `reused_from` |
| 7 (done 2026-12-22, **goal test passed**: instance `-fi-e2e` deployed from this branch (build 1115163088486862, session 876268169350512, session-only 240557211220296, smoke 25479384651028, setup 935241807206103; setup run 783133428387497 SUCCESS). Project `fi-e2e/` on branch `mg-genie-sbx-fi-e2e` (Git folder `scratch/fi-e2e-build`), git mode, one wave: 01 always passes, 02 `blocked` (`external_fix`) while `out/force_fail.txt` is on. Run 941454573938971: iteration 811809130008440 (01) SUCCESS, 615259315276742 (02) FAILED; integrator committed 29faa81; verdict `rerun_by: repair`, advice repair from `w1_sync`. Fix 5b29b24 pushed from a second clone (`scratch/fi-e2e-fix`). One repair (71674367204956) from `w1_sync`: `SYNC_PULLED` 29faa81 -> 5b29b24; `w1_sessions` attempt 1 kept 01's iteration (attempt 0, same conversation 2179172987187009, `out/a.md` unchanged) and re-ran only 02 (iteration 1053165427123332, new conversation 2179172987187165 via the session-only job run 1110864608834511, status `pass`); integrator 519677c; gate recorded both sessions' child and session run ids; verdict `BUILD_PASSED`, budget 1 repair; run SUCCESS. Smoke run 708009563025647 SUCCESS; framework suite 319 passed. Notes: `deploy_instance.py` works from an `sh` cell, not a Python subprocess (CLI refuses, SDK runtime auth fails); deleting a tracked file with `git rm` is refused by the Genie Code safety check, so the fix edited the switch instead) | Scratch end-to-end (goal test above), then the framework suite and a smoke run | | goal test; suite on a clean copy; smoke job |

## Decisions for the owner

Accepted 2026-12-20: Q1 A (every `blocked` fails the iteration), Q2 A (stop and decide if S0 or S1 fails), Q3 yes (phase 6), Q4 spikes and phase 1 now, phases 2-5 after the current consumer build, Q5 A2 (driver re-runs the session through a session-only job on repair).

| # | Question | Options | Recommendation |
|---|---|---|---|
| Q1 | Which `blocked` causes fail the iteration? | A: every `blocked` (D2). B: only `unowned_path` and `external_fix` (P1), keep `manual_prereq` and `request` SUCCESS | **A**: nobody repairs before the cause is cleared, and after that a re-run is wanted |
| Q2 | Option A only, or B as a fallback? | A; A then B if S0/S1 fail | **A**, and stop to decide if a spike fails |
| Q3 | Build the skip-passed fresh-run mode (D5)? | Yes / later | **Yes** (phase 6): setup re-patches force fresh runs (it happened in a consumer build) and item 21 needs the same input |
| Q4 | When to build | before or after the current consumer build finishes | **After** (phases 2-5 change the job graph and notebooks running builds read); phase 0 spikes and phase 1 can start now in the framework Git folder |
| Q5 | (after S1b) How to re-run the Genie Code task on repair | A2, A3, B2, or keep today's rule plus D5 | **A2** (passes its spike; B2 is ruled out by S1c; A3 waits for every session, not only repairs). S2 passed (real Genie Code tasks in the child and session-only jobs, re-run by the driver on repair); the remaining checks move to the phase 7 end-to-end |

## Where to build it

The framework Git folder `/Users/matthew.giglia@databricks.com/mbp-framework` (sparse `genie-build-waves/`) on its own branch, for example `mg-genie-build-waves-failing-iterations`, from the same base as the ledger branch. Spikes use a throwaway job and a scratch instance (`instance_suffix=-iterations-test`) deployed from that folder, never a running build's instance.

## Out of scope

* The build ledger (its own plan); it needs no change for this.
* Item 10 (owner decisions in Git) and item 11 (machine-checked preconditions): a `manual_prereq` block is still cleared by a person.
