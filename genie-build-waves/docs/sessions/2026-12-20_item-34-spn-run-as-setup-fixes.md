# 2026-12-20 Item 34 fix, service principal builds, run_as variable, setup fixes

**Branch:** `mg-genie-build-waves-setup-checks` (Git folder `/Users/matthew.giglia@databricks.com/mbp-framework`), commits `09c799b`..`225c824`. The `mbp` folder was not touched (it stays on `mg-genie-ontology-build-2-plan`; build 2 and the bakehouse2 child read the framework from it).

## Problems and root causes

* **Item 34: published UC skills that Genie Code cannot load.** API-published skills start Disabled in Customizations > Skills, and Genie Code's skill loading (interactive and in a job task) finds only enabled ones. No enable API exists. A session can still read a disabled skill through the Skills MCP server (`load_skill`) or the Files API copy under `/Skills/...`.
* **Service principal builds.** A Genie Code task starts only when the job's `run_as` identity has Can run on its automation, and automations cannot be shared. A service principal works when it owns the automations, which happens when setup runs as that principal.
* **No `run_as` bundle variable.** The three jobs had to be set by hand after each deploy. An empty-string variable resolves to `run_as: {}`, which the Jobs API rejects and which also cancels a target's `run_as`. `--var` cannot set complex variables.
* **Smoke `iteration_count` always 0.** Setup read `for_each_task.completed_iterations` as a list; the Jobs API has no such field (the run's for_each task has `concurrency`, `inputs`, `stats`, `task`).
* **Setup summary `monitor_grants` null.** The "Generate task graph" cell reused the name `monitor_grants` for the monitor grants file, replacing the UC grant results of the monitor access cell.

## Changes

* `skill_prompt.py` (new) and setup's thin prompt: load the published skill through Skills MCP `load_skill`, then the Files API copy, then the workspace copy; runner status files record `skill_source`.
* `databricks.yml`: complex variable `run_as` (default `user_name: ${workspace.current_user.userName}`); `prod` sets it in its target variables. `resources/*.job.yml`: setup, build and smoke use `run_as: ${var.run_as}`.
* `scripts/deploy_instance.py`: object values in the vars file go to `.databricks/bundle/<target>/variable-overrides.json` (written after the cache is moved aside, so it is moved aside with it); `run_as_problems` stops a deploy unless `run_as` names exactly one identity.
* `jobs_api.for_each_iteration_stats` reads `stats.task_run_stats`; the setup summary reports `iteration_count`, `iterations_succeeded`, `iterations_failed`.
* Setup task graph cell: grants file in `monitor_grants_file`.
* README design notes ("Build jobs run as the automation owner", "Skills load through the Skills MCP server"); backlog item 34.
* Tests: `tests/test_skill_prompt.py`, `tests/test_deploy_run_as.py` (7), a regression test in `tests/test_setup_checks.py`. 334 pass.

## Checks

* Real runner session loading the skill through MCP passed (run 486829603848010, `skill_source` mcp).
* Scratch instance running as `hls_fde_admin`: setup 1101858834345861, smoke 581639651747373 and build 1039653902770992 (BUILD_PASSED) all passed; published runner SKILL.md identical to the branch file.
* `bundle validate --strict`: dev default and prod resolve `run_as` to the user on all three jobs.
* `iteration_count`: helper gives 2/2 on the real smoke run (old code 0); setup re-run 914560126515435 summary shows `iteration_count` 2, `iterations_succeeded` 2.
* `monitor_grants`: regression test fails with the old line put back; setup re-run 847775437389643 summary shows the grant results dict, not null.
* Not checked: a deploy that reads `run_as` from `variable-overrides.json` (the CLI cannot run on serverless); setup on a real instance with `monitor_principal` set.

## Decisions

* Owner: assume Genie Code automations cannot be shared; build jobs run as the automation owner.
* `run_as` is a complex variable, not a service principal string (empty string is rejected by the Jobs API).

## Cleanup

* Done: schema `hls_fde_dev.scratch_gbw_spn` dropped; user-owned automations `3acd754c...` (spike-skill-mcp) and `6ffd8169...` (failing-iterations S2) deleted.
* Left for the owner: the safety guardrails refuse job deletes, so delete scratch jobs 831251903845123, 380289582519774, 45558022471052, 1038307725269540, 623236625503478, 271609560370308, 793145987563031 from the Jobs UI. Automations owned by `hls_fde_admin` (`03336c21...`, `3f0326b6...`, `27e91a04...`, `b1bf04bd...`, `b9d0934b...`) and its conversation can only be deleted as that principal; with their jobs gone they never run. Scratch folders `scratch/spike-skill-mcp` and `scratch/spike-failing-iterations` kept.

## Open

* Item 34: setup re-run on a real instance (republishes skills and patches the prompt; do it only between builds); a deploy with `run_as` in the vars file; final decision still "Adopt (proposed)".
* Item 7 / P1 phases 2-7 and ledger phases 2, 3, 5, 6 wait for build 2.
* Row-29 Co-authored-by fix in `docs/sessions/2026-12-19_backlog-batch-a.md` is still uncommitted in the `mbp` folder.

## Files modified

* `databricks.yml`, `resources/build_waves.job.yml`, `resources/build_waves_smoke.job.yml`, `resources/setup_build_waves.job.yml`
* `scripts/deploy_instance.py`, `src/notebooks/jobs_api.py`, `src/notebooks/skill_prompt.py` (new), `src/notebooks/setup_build_waves_job.ipynb`
* `tests/test_deploy_run_as.py` (new), `tests/test_skill_prompt.py` (new), `tests/test_setup_checks.py`
* `README.md`, `docs/plans/2026-11-15_framework-backlog.md`, `docs/sessions/2026-12-20_setup-checks-items-33-34.md`, this file, `docs/sessions/INDEX.md`
