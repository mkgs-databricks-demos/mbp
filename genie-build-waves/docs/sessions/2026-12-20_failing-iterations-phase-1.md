# 2026-12-20 Failing iterations: spikes and phase 1 (backlog item 7, P1)

**Plan:** `docs/plans/2026-12-20_failing-iterations-plan.md`.
**Branch:** `mg-genie-build-waves-failing-iterations`, from `mg-genie-build-waves-build-ledger` (separate Git folder `/Users/matthew.giglia@databricks.com/mbp-framework`). The plan itself and its spike results were committed on the ledger branch. The `mbp` Git folder that running builds read was not touched.

## Problem

A Genie Code session that ends `fail`, `error` or `blocked` still ends its `for_each` iteration SUCCESS, and a repair keeps SUCCESS iterations, so after a fix a repair re-runs nothing and owners and monitors need a fresh run.

## What the spikes showed (throwaway jobs, serverless)

* A Run Job task works as a `for_each` nested task, and a repair re-runs only the failed iterations (S0, S1).
* But a repair **repairs the child run in place** and re-runs only the child's failed task, never the Genie Code task upstream of it (S1b), so the design note's Option A cannot work as written.
* A `for_each` repair must resolve to the same number of iterations as the original run (`CLIENT_ERROR`), which rules out a retry list that grows on repair (S1c, option B2).
* A2 works: the child's check task finds out from its own run's `repair_history` that it is in a repair and re-runs the session through a one-task session-only job before checking (A2 with stand-ins; S2 with real Genie Code tasks). A re-run is a new conversation.
* Serverless retries a failed notebook task once about 60 s later even with `max_retries: 0`; that retry is not in any `REPAIR` entry, so the check only re-checks.

Owner decisions: Q1 every `blocked` fails the iteration; Q2 stop if a spike fails (it did, so A2 and B2 were spiked); Q3 build the skip-passed fresh-run mode later (phase 6); Q4 phases 2-5 after the current consumer build; Q5 A2.

## Changes (phase 1)

* `src/notebooks/session_status.py`: `ITERATION_FAIL_STATUSES` (`fail`, `error`, `blocked`), `iteration_verdict(status, problem)` (D2: missing, unreadable and non-final statuses do not fail; `blocked` reasons name `blocked_on` and `blocking`), `in_repair_attempt(repair_history, task_run_id)` (dicts or SDK objects) and `driver_action` (`rerun_session` / `check_only`).
* `src/notebooks/session_status_check.ipynb` (new): the session job's driver. Reads the manifest's `status_dir`; in a repair re-runs the session with `jobs_api.run_now` on the session-only job (runner parameter names, `authorizations` passed verbatim), waits up to `rerun_timeout_minutes`, records the re-run's run id and conversation id; then applies `iteration_verdict`, sets task value `session_check`, and raises when the iteration should fail. Not wired into the build job yet.
* `tests/test_session_driver.py` (new, 22 tests): every status, every `blocked` cause, missing / unreadable files, the rule matching `FINAL_STATUSES` minus `pass`, repair detection on a `repair_history` recorded in spike S2 (original, automatic retry, repair, string ids, SDK objects, empty and malformed history), and a check that the notebook uses the shared helpers.

## Checks

* Full framework suite on a clean copy: **281 passed** (259 + 22).
* The committed driver notebook ran in the scratch child job with real Genie Code sessions (parent run 649888324655460): `s3a` passed with `check_only`; `s3e` wrote `fail`, its check failed the iteration, the automatic retry only re-checked; after the fix flag, repair 678874439659385 re-ran only `s3e`'s iteration, the driver chose `rerun_session`, the session-only job's Genie Code session (run 41723614230636, new conversation 159535215547339, 91.5 s) wrote `pass`, the driver passed and the parent run ended SUCCESS. `s3a` was not re-run.

## Decisions

* The rule lives in `session_status.py` next to `FINAL_STATUSES`, so the gate, find-incomplete and driver cannot disagree.
* A failed repair attempt that the platform retries automatically only re-checks, so one repair never starts two sessions.
* The driver needs `session_run_id` (`{{job.run_id}}`) and `task_run_id` (`{{task.run_id}}`) as task parameters; without them it only checks (interactive runs).

## Still open

Phases 2-5 (session and session-only job resources, setup, task graph, gate and find-incomplete reading through child runs, skill and doc updates) after the current consumer build; phase 6 (skip-passed fresh runs); phase 7 end-to-end with the real runner (service principal run-as, MCP, UC Skill, step limit, long sessions). The scratch spike jobs, notebooks, flag files and the scratch Genie Code automation `spike-failing-iterations:s2-session` remain in `/Users/matthew.giglia@databricks.com/scratch/spike-failing-iterations/` for phase 7.

## Files modified

* `src/notebooks/session_status.py`
* `src/notebooks/session_status_check.ipynb` (new)
* `tests/test_session_driver.py` (new)
* `docs/plans/2026-12-20_failing-iterations-plan.md`, `docs/plans/2026-11-15_framework-backlog.md` (status)
* `docs/sessions/2026-12-20_failing-iterations-phase-1.md` (this file), `docs/sessions/INDEX.md`
