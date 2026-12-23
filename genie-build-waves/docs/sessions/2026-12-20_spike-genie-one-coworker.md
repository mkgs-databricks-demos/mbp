# Session: spike, genie-build-waves as a Genie One co-worker (item 35), 2026-12-20

Branch `mg-genie-build-waves-genie-one` (from `mg-genie-build-waves-setup-checks`). Docs only; no code or test changes.

## What was done

* Scratch project `/Users/matthew.giglia@databricks.com/scratch/spike-genie-one-sandbox` (plans for probes 01 and 02, evidence in `out/`).
* **Probe 01, sandbox MCP** (`system.ai.sandbox`: `create_sandbox`, `run_code`, `delete_sandbox`). A sandbox from MCP `create_sandbox` has CLI 1.31.0, Python, uv, git and open egress, but no credential (placeholder `databrickscfg`), and `/Workspace` and `/Volumes` are blocked. A sandbox from `POST /api/2.0/sandboxes` with `spec.identity.databricks_access_token_included`, driven by MCP `run_code` with its id, ran as the owner: workspace read, write and delete; `bundle validate --strict --target dev` OK; `jobs get` and `list-runs` OK; 334 tests pass.
* **Probe 02, Genie One API** (`/api/2.0/genie/one/responses`): four read-only turns and two read-only `run_code` checks. Only `genie-build-session-runner` is usable; the monitor and integrator UC copies are off; `genie-build-planner` is not installed. `system.ai.sandbox` was not a loadable connector at first probe (see Retest below). The built-in `run_code` runs on serverless notebook compute as the user: the CLI refuses (web terminal only) and the SDK token lacks the `jobs` scope.
* Report [2026-12-20_spike-genie-one-coworker.md](../plans/2026-12-20_spike-genie-one-coworker.md) (per-stage verdicts, options A/B/C, product asks, recommendation) and backlog item 35 with follow-ups 35a-35c (owner to confirm).

* **Retest** (after the owner enabled `system.ai.sandbox` for Genie One): Genie One loaded it and, through `run_code` with a REST-created sandbox's id, ran the CLI as the owner (`current-user me`, bundle listing, `jobs list-runs`), confirmed by the sandbox's command log (exit 0). A sandbox from Genie One's own `create_sandbox` still has no credential (`current-user me` fails with no DEFAULT profile; `/Workspace` blocked). Report, backlog item 35 and follow-up 35b (option B end to end) updated. Evidence `out/03_genie_one_sandbox_retest.md`.

* **End-to-end test** (35b on a scratch instance, project `scratch/spike-genie-one-e2e`, suffix `-g1-e2e`): REST sandbox `gbw-g1-e2e` bootstrapped outside Genie One (Genie One's own code execution gets PermissionDenied on the Sandbox API). Genie One, one command per turn through `run_code`, cloned this branch, ran `bundle validate --strict`, `deploy_instance.py` (check-only, then deploy: jobs 332028332422295, 446671698239829, 49275596395477), a real `git push` of a throwaway branch (preconfigured Git credential helper), setup with smoke (SUCCESS, smoke 2/2) and the build (`BUILD_PASSED`, `out/hello.md` written as the owner). Each result checked with my own Jobs API, workspace and GitHub reads. Evidence `out/04_genie_one_e2e.md`.

## Cleanup

All four sandboxes were deleted (MCP `delete_sandbox`, REST `DELETE`; REST ones return 404 afterwards, MCP ones rely on the MCP result). All six Genie One probe and retest conversations were deleted (DELETE 200, GET 404). Nothing was deployed or started in the probes and retest; the `mbp` Git folder was not touched. The end-to-end test's sandbox and 11 conversations were deleted. Left for the owner: remote branch `mg-genie-sbx-e2e-push-test` (deleting it needs explicit confirmation), the 3 `-g1-e2e` jobs, 4 automations, schema `hls_fde_dev.scratch_gbw_g1e2e`, and the bundle folder.

## Next

Candidate item 36: a Genie One front-door skill plus a sandbox bootstrap script. Owner chooses among 35a (planner for Genie One), 35b (option B end to end: builder sandbox, then validate, deploy and run-now from Genie One; option C as fallback) and 35c (watch the product asks).
