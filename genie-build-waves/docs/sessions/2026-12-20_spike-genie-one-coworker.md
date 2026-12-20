# Session: spike, genie-build-waves as a Genie One co-worker (item 35), 2026-12-20

Branch `mg-genie-build-waves-genie-one` (from `mg-genie-build-waves-setup-checks`). Docs only; no code or test changes.

## What was done

* Scratch project `/Users/matthew.giglia@databricks.com/scratch/spike-genie-one-sandbox` (plans for probes 01 and 02, evidence in `out/`).
* **Probe 01, sandbox MCP** (`system.ai.sandbox`: `create_sandbox`, `run_code`, `delete_sandbox`). A sandbox from MCP `create_sandbox` has CLI 1.31.0, Python, uv, git and open egress, but no credential (placeholder `databrickscfg`), and `/Workspace` and `/Volumes` are blocked. A sandbox from `POST /api/2.0/sandboxes` with `spec.identity.databricks_access_token_included`, driven by MCP `run_code` with its id, ran as the owner: workspace read, write and delete; `bundle validate --strict --target dev` OK; `jobs get` and `list-runs` OK; 334 tests pass.
* **Probe 02, Genie One API** (`/api/2.0/genie/one/responses`): four read-only turns and two read-only `run_code` checks. Only `genie-build-session-runner` is usable; the monitor and integrator UC copies are off; `genie-build-planner` is not installed. `system.ai.sandbox` is not a loadable connector. The built-in `run_code` runs on serverless notebook compute as the user: the CLI refuses (web terminal only) and the SDK token lacks the `jobs` scope.
* Report [2026-12-20_spike-genie-one-coworker.md](../plans/2026-12-20_spike-genie-one-coworker.md) (per-stage verdicts, options A/B/C, product asks, recommendation) and backlog item 35 with follow-ups 35a-35c (owner to confirm).

## Cleanup

Both sandboxes were deleted (MCP `delete_sandbox`, REST `DELETE`; later lookups returned not found). All three Genie One probe conversations were deleted (DELETE 200, GET 404). Nothing was deployed or started; the `mbp` Git folder was not touched.

## Next

Owner chooses among 35a (planner for Genie One), 35b (custom MCP prototype) and 35c (watch the product asks).
