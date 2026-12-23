# Session summary: protected resources, blackout windows and monitor Git folder read (2026-12-22)

**Plan:** `docs/plans/2026-12-22_protected-resources-and-monitor-read-plan.md` (backlog P6 and item 33; prerequisites of level 5, item 32).
**Branch:** `mg-genie-build-waves-level5-prereqs` (commits 1ad51e4 phases 1-6, 19e7c8c phase 7, then phase 8 docs).
**Tests:** 380 passed (`python -m pytest -q` in a copy of the framework folder).

## Problems

* **Item 33.** Setup granted the monitor principal the build job and the monitor skill but nothing on the Git folder holding `build_root`. The monitor could not read the manifest or status files, and the failure was quiet (`get-status` passes, `export` says the path does not exist).
* **P6.** No way to tell sessions and the monitor which resources must never be changed, or when a build must not run (release freezes, demos).

## Changes

* **Item 33 (phases 1-2).** `monitor_grants.py` finds the Git folder above `build_root`, keeps any read-or-higher level the principal holds (direct, group or inherited) and otherwise PATCHes `CAN_READ`. Setup reports `monitor_grants.git_folder` (`granted` / `already_held` / `failed` + command). The monitor skill's section 0 step 10 exports the manifest as the monitor before acting and escalates on failure.
* **P6 validation and prompts (phases 3-4).** `protection.py` validates `protected_resources`, `blackout_windows` and `blackout_margin_minutes`. Setup refuses approvals naming a protected resource, warns on overlaps with runnable waves, and drops monitor grants on protected targets. Every session prompt lists the protected resources; the runner stops `blocked` with an owner request instead of changing one.
* **P6 gate (phase 5).** The wave gate fails a wave whose session reports changing a protected resource; the gate result has `protected_resources`, the ledger `protected_hits`.
* **P6 blackout (phase 6).** Inside a window or its margin, `w<w>_sync` pulls nothing and fails the wave with `BLACKOUT: <reason> until <time> (<tz>)`; the event is kept in `wave_<w>_blackouts.json`; `build_verdict` marks `blackout: true`, `rerun_by: repair`; the repair after it is `budget.blackout_repairs`, not in `budget.total`. Monitor guardrail 11: start nothing during a window.
* **Phase 7 fix.** The setup notebook reused the name `monitor_grants` for the grants file and clobbered the summary value; renamed to `monitor_grants_file`, with `tests/test_setup_summary_names.py`.
* **Phase 8 (docs).** README section "Protected resources and blackout windows", repair-table `BLACKOUT` row, guardrail bullet, one sentence on additive grants; backlog rows 33 and P1-P8, item 32 prerequisites and decision state. New `automation_quota.py`: setup creates automations with a 30 s retry client and stops with `AUTOMATION_QUOTA: ...` (how to free automations) instead of waiting 5 minutes for a bare `TimeoutError` at the Genie automation limit (200, hit in phase 7). Tests in `tests/test_automation_quota.py`.

## Validation

* Phase 7 scratch instance `-p6-e2e` with a non-admin scratch SPN as monitor: a `run_as` probe could not export the manifest before setup and could after; a second setup reported `already_held`. A run started inside a window failed at `w1_sync` with `BLACKOUT`; a repair from `w1_sync` after the window passed; the ledger showed `blackout_repairs: 1`. A session told to change a protected table stopped `blocked` with an owner request.
* The automation quota path is covered by unit tests only (an exception chain shaped like the SDK's `TimeoutError` from a 429); the platform's exact error wording is not pinned, so the matcher looks for "automation" plus a limit word.

## Decisions

* Owner accepted Q1-Q6 in the plan: setup grants the Git folder read itself; a protected hit fails the gate; blackout fails fast at the sync and is repaired after; blackout repairs do not count against `max_repairs`; all eight resource types kept; scratch instance deleted after the test.
* Protection is by instruction and report, not permissions.

## Findings left open

* **Moving a window early.** `sync_branch` reads the window from the `build_root` folder's manifest before it pulls, so an edit pushed from another clone is not seen while the old window blocks. Documented (README, manifest schema): edit and push from the build Git folder. Not changed in code.
* **`bundle validate --strict` with an empty `monitor_principal`.** Databricks CLI v1.33.0 warns "permission without a principal is ignored" for the four job permission entries, so `--strict` fails; it passes with `monitor_principal` set, and a plain validate or deploy still ignores the entry. Already true at 19e7c8c (validated an export of that commit); earlier CLI versions dropped the entry without a warning. **Fixed (same day):** the four job YAML `permissions` blocks are gone; setup grants the monitor `monitor_job_level` on the build and setup jobs and `CAN_VIEW` on the session jobs with a Permissions API PATCH (`monitor_job_plan`, `job_level_held`, `job_grant_body`, `job_grant_command`; result `monitor_grants.jobs`). Setup gets `monitor_job_level` as a new parameter. Decision (user): additive like the UC and Git folder grants, so clearing `monitor_principal` no longer revokes the job grant. A complex variable was rejected: `--var` cannot set it. `bundle validate --strict` now passes with and without `monitor_principal`; 387 tests pass; `job_level_held` checked read-only against the bakehouse3 build job ACL. Live check (same day): scratch instance `-mon-e2e` deployed at 2e77ded from Git folder `scratch/mon-e2e-build` (manifest copy of `examples/waves.json` in `scratch/mon-e2e/`), monitor `72bab3e9-303d-4443-b43e-9eaab474d8bb` (mkgs-devin, non-admin) at `CAN_MANAGE_RUN`. Before setup the job ACLs had only the owner and `admins`. Setup run 922027396628900 SUCCESS: `monitor_grants.jobs` granted `CAN_MANAGE_RUN` on build and setup and `CAN_VIEW` on both session jobs, and `permissions get` showed the same entries (none on smoke); Git folder `CAN_READ` granted. Second setup run 783827096484719: all four jobs, the Git folder and the UC grants `already_held`. Still not tested: whether a redeploy of an instance deployed before this change removes its old bundle-declared monitor entry.
* Account-level scratch SPN `42d764aa-dc1b-472a-9417-bd0d997d4bb3` still exists; an account admin must delete it.
* Level 5 (item 32) still needs: item 21's `prior_status` input, the branch chain merged to `main`, consumer instances redeployed (bakehouse3 first), and one level 4 shadow build.

## Files modified

* `src/notebooks/monitor_grants.py`, `protection.py`, `authorizations.py`, `sync_branch.ipynb`, `wave_gate_check.ipynb`, `build_verdict.ipynb`, `gate_helpers.py`, `waves_manifest.py`, `build_ledger.py`, `setup_build_waves_job.ipynb`, new `automation_quota.py`
* `src/skills/genie-build-monitor/SKILL.md`, runner and integrator skills
* `README.md`, `docs/manifest-schema.md`, `docs/prompts/repair-failed-wave.md`, `docs/plans/2026-11-03_devin-monitor-requirements.md`, `docs/plans/2026-11-15_framework-backlog.md`, the plan, this summary, `docs/sessions/INDEX.md`
* Tests: `test_monitor_grants.py`, `test_protection.py`, `test_setup_summary_names.py`, `test_automation_quota.py`, `test_monitor_job_grants.py`
* Strict validate fix: `resources/build_waves.job.yml`, `build_waves_session.job.yml`, `build_waves_session_only.job.yml`, `setup_build_waves.job.yml`, `databricks.yml`, `scripts/deploy_instance.py`, `scripts/setup_helper.ipynb`
