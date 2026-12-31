# Session summary: prior status seed, backlog item 21 (2026-12-23)

**Branch:** `mg-genie-build-waves-level5-prereqs`.
**Tests:** 406 passed (`python -m pytest -q` in a copy of the framework folder; 19 new in `tests/test_prior_seed.py`).

## Problem

A skip-passed fresh run (`skip_passed_from_run=<run_id>`, item 7 phase 6) reused only `pass` status files. A session that ended `blocked`, `fail`, `error` or `in_progress` in the earlier run started again from scratch: its `progress.done` was lost, so a one-time side effect (publish, deploy, register) could be repeated. Item 21's `prior_status` input was the last open level 5 prerequisite in the backlog list.

## Decision

Owner chose a seed file over a new runner parameter, for all four non-pass statuses. A runner parameter would change `RUNNER_PARAMS`, the runner prompt setup builds, both session jobs, inline tasks and continuation inputs (redeploy and setup on every instance), and would not reach `status_check` re-runs or continuation passes without more plumbing. The seed file sits next to the run's status file, so every re-run path sees it.

## Changes

* `src/notebooks/session_status.py`: `PRIOR_SEED_STATUSES`, `PRIOR_SEED_SUFFIX`, `prior_seed_path`, `prior_seed_decision` (skip when not set, this run, continuation pass, status file or seed already in this run, unreadable source, or status not in the four), `prior_seed` (source plus `prior_from`: `run_id`, `status`, `original_run_id` across chains, `for_run_id`, `copied_at`; `run_id` stays the earlier run's).
* `src/notebooks/session_reuse_check.ipynb`: when the session is not reused, writes `status_dir/<run_id>/<session_id>.prior.json`, logs `prior_seed` and `seeded`, sets task value `prior_seed` (path or empty). Still never raises. Works in every workflow mode.
* `src/skills/genie-build-session-runner/SKILL.md`: step 1 "Prior status seed": read it before step 4; never edit or copy its `status`, `run_id` or `checks`; re-check each `progress.done` step against its target before skipping it; start from the recorded cause; keep inherited files on the branch head in top-level `files_changed`; converge `max_attempts` counts this run only; copy `prior_from` into the provisional status file.
* Docs: `docs/prompts/repair-failed-wave.md` (seed paragraph after skip-passed), backlog item 21 row and section, item 32 prerequisites and state, level 5 prerequisites plan row 3, `docs/sessions/INDEX.md`.

## Validation

* Unit tests: every non-pass status seeds; nine no-seed cases; seed path name; `prior_from` content and chains; the build ledger (`read_status_root`) and `prior_run_files` ignore the seed while the earlier `<session_id>.json` still counts as inherited.
* The edited notebook cell run in a temp folder with a stub `dbutils`: a `blocked` prior wrote the seed (earlier `run_id`, `prior_from.status` blocked) and no status file; a second call kept the seed; a non-reusable `pass` prior wrote no seed.
* Not run live: a real skip-passed fresh run with a seeded session (the runner side is instructions only). The runner skill reaches sessions after setup republishes it.

## Files modified

`src/notebooks/session_status.py`, `src/notebooks/session_reuse_check.ipynb`, `src/skills/genie-build-session-runner/SKILL.md`, `tests/test_prior_seed.py` (new), `docs/prompts/repair-failed-wave.md`, `docs/plans/2026-11-15_framework-backlog.md`, `docs/plans/2026-12-20_level5-prerequisites-plan.md`, `docs/sessions/INDEX.md`, this file.
