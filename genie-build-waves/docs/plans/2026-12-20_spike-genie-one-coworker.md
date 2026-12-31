# Spike: genie-build-waves as a Genie One co-worker (backlog item 35)

Status: **SPIKE, done 2026-12-20; retested the same day (section "Retest") after `system.ai.sandbox` was enabled for Genie One.** Branch `mg-genie-build-waves-genie-one`. Raw evidence in the scratch project `/Users/matthew.giglia@databricks.com/scratch/spike-genie-one-sandbox` (`out/01_sandbox_probe.md`, `out/02_genie_one_probe.md`, `out/03_genie_one_sandbox_retest.md`, `out/04_genie_one_e2e.md`). An end-to-end test on a scratch instance (section "End-to-end test") deployed and ran a one-session build from Genie One; nothing touched a real build (build 2 is pending). Every sandbox and probe conversation was deleted.

## Question

Can a business user plan, set up and run a genie-build-waves build entirely from Genie One (no workspace UI), with the `system.ai.sandbox` MCP service as the place where CLI work runs? `system.ai.lakehouse` is out of scope: its `tools/list` is empty and calls return "MCP server 'lakehouse' is not enabled".

## Method

1. **Sandbox MCP probe** (caller = owner, MCP Streamable HTTP at `/ai-gateway/mcp-services/system.ai.sandbox`): tools `create_sandbox`, `run_code` (python or sh, reusable `sandbox_id`, optional `context_id`), `delete_sandbox`. Ran identity, filesystem, network, bundle and job-read probes in (a) a sandbox from MCP `create_sandbox` and (b) a sandbox from `POST /api/2.0/sandboxes` with `spec.identity.databricks_access_token_included = true`, driven by MCP `run_code` with its id.
2. **Genie One API probe** (`POST /api/2.0/genie/one/responses`, SSE): four read-only questions (skills, tools and connectors; build-waves skills; code execution; dry-run `waves.json` for a toy project), then two read-only `run_code` checks (Bash CLI, Python SDK). Three conversations, all deleted (DELETE 200, GET 404).

## Findings

| Finding | Evidence |
| --- | --- |
| A sandbox from MCP `create_sandbox` has **no Databricks credential**: `/run/lakebox/databrickscfg` is a placeholder ("populated when credentials are provisioned"), still empty after 45 s; `/Workspace` = "Operation not permitted", `/Volumes` = "Required key not available"; not visible to `GET /api/2.0/sandboxes/<id>` (404). The image does include CLI 1.31.0, Python 3.12, uv, git and node, and egress is open (pypi, github 200) | 01, section A |
| A sandbox from the **Sandbox REST API with a token**, driven by MCP `run_code`, has the full loop as the owner: CLI `current-user me` = owner, `/Workspace` read, write and delete, `bundle validate --strict --target dev` OK, `jobs get` and `jobs list-runs` OK, framework tests 334 passed | 01, section B |
| Python state persists across `run_code` calls with the same `sandbox_id`; `delete_sandbox` works and later calls fail with "not found" | 01, section A |
| Genie One's own code execution (built-in `code_execution` skill, `run_code`, not MCP) runs on serverless notebook compute as the user (`auth_type: runtime`). It can read `/Workspace`. The CLI refuses ("only supported for interactive use from the web terminal"), and the SDK's token **lacks the `jobs` scope** (`PermissionDenied ... required scopes: jobs`) | 02, follow-up probes |
| Genie One's loadable connectors list custom UC MCP services (including `dev_matthew_giglia_build_waves.devin`) and system.ai Atlassian, GitHub, Gmail, Google Calendar, Google Drive, Microsoft 365 and Slack. At first probe **`system.ai.sandbox` and `system.ai.dbsql` were not listed**; `system.ai.sandbox` was enabled later the same day (see Retest) | 02, turn 1; 03 |
| **Retest: Genie One drives a REST-created sandbox with a token.** Genie One loaded `system.ai.sandbox` and called `mcp__system_ai_sandbox__run_code` with the REST sandbox's id: CLI `current-user me` = owner, `ls` of the framework bundle under `/Workspace` OK, `jobs list-runs` on the build job OK. The sandbox's own command log (`GET /api/2.0/sandbox-exec/sandboxes/<id>/commands`) shows that command with exit code 0 | 03, test 1 |
| **Retest: a sandbox Genie One creates itself has no credential.** Genie One's `create_sandbox` -> `run_code` -> `delete_sandbox` all succeeded, but `current-user me` failed ("`/run/lakebox/databrickscfg` has no DEFAULT profile configured"; the file is 61 bytes), no `DATABRICKS_HOST` is set, and `/Workspace` = "Operation not permitted". Same as the MCP-created sandbox in 01, section A | 03, test 2 |
| Of the framework skills, Genie One can use `genie-build-session-runner` (workspace copy). The UC copies of monitor and integrator exist but are off (item 34's Disabled toggle). **`genie-build-planner` is not installed** (it is in `src/skills/` but not in `.assistant/skills` or published), so Genie One improvised a plausible two-wave `waves.json` from the runner skill and said itself it could not confirm the schema | 02, turns 2 and 4 |
| Genie One said its code execution writes to a per-conversation `outputs/` folder and that "other workspace locations are read-only unless you give me write access". This comes from its skill text and was **not tested** | 02, turn 3 |

## Per-stage verdict

| Stage | Genie One on its own (own code execution or own `create_sandbox`) | Genie One + a REST-created sandbox with a token (MCP `run_code` by id) | Notes |
| --- | --- | --- | --- |
| Plan and design (talk through the project, decompose into waves) | **Workaround**: works conversationally; needs `genie-build-planner` installed (workspace skill or published and enabled) to be authoritative | n/a | Planner reads README, `docs/manifest-schema.md` and the examples from the bundle path; Genie One can read `/Workspace` |
| Write plan files and `waves.json` | **Workaround** (untested): Genie One's `outputs/` folder or granted write access | **Works** (verified write, read and delete under `/Workspace`) | |
| Setup and deploy (`deploy_instance.py`, `bundle deploy`, setup job) | **Blocked**: no CLI, no `jobs` scope, and its own sandbox has no credential | **Works up to validate** from Genie Code (`bundle validate --strict` OK); **Works from Genie One** on a scratch instance (end-to-end test): validate, `deploy_instance.py`, setup with smoke | Setup creates the automations as its `run_as` identity, and the build must run as that owner (item 34) |
| Execute sessions | **By design not in Genie One**: sessions are Genie Code job tasks (`genie_code` task type, auto-approve, `readSkillFile`, `runGit`) | same | Genie One only starts the build |
| Start the build job, read status, repair | **Blocked** from code (no `jobs` scope); no connector offers Jobs actions | **Works** from Genie One: `jobs run-now` (setup, build) and status reads (end-to-end test); repair untested | A read-only status brief might work via Genie One SQL over `system.lakeflow` job tables (not tested) |
| Monitor on a schedule | **Workaround**: Genie One scheduled tasks (post results to a chat thread and email; per the docs, shared skills work in them) could call the same tools once they exist (not tested) | n/a | The genie-build-monitor skill is Genie Code-only today (`runGit`, repair) |

In short, the blocker is not the sandbox but **getting a credentialed one to Genie One**. Since the retest, Genie One can load `system.ai.sandbox` and run the CLI as the owner in a REST-created sandbox. What remains is that a sandbox Genie One creates itself has no credential, so something outside Genie One must create the sandbox (REST, with `spec.identity.databricks_access_token_included`) and give Genie One its id. Genie One's own code execution still cannot call the Jobs API (no `jobs` scope; calling the Sandbox API from it was not tried).

## Retest (2026-12-20, after `system.ai.sandbox` was enabled for Genie One)

Caller = owner, through `POST /api/2.0/genie/one/responses` (body `{"input": "..."}`); read-only commands only. Evidence: `out/03_genie_one_sandbox_retest.md`.

1. **REST-created sandbox, driven by Genie One.** Created `gbw-spike-g1-rest2` with `POST /api/2.0/sandboxes` (`databricks_access_token_included = true`, `persistence_enabled = false`; running in about 2 s). Genie One loaded `system.ai.sandbox` and ran one Bash command through `mcp__system_ai_sandbox__run_code` with `sandbox_id = gbw-spike-g1-rest2`: `whoami` = sandbox-agent, CLI v1.31.0, `current-user me` = matthew.giglia@databricks.com, framework bundle listing OK, `jobs list-runs --job-id 419885870201924 --limit 1` returned the latest run. Confirmed outside Genie One by the sandbox's command log (same command, exit 0). The log also shows the sandbox configured its token at startup (`ug configure --profiles DEFAULT ... --use-pat`).
2. **Sandbox created by Genie One.** Genie One called `create_sandbox` (`mas-sbx-de6f868699954135986aec60`), `run_code` and `delete_sandbox` (`deleted: true`). In it, `current-user me` failed with "no DEFAULT profile configured", `/run/lakebox/databrickscfg` is 61 bytes, only `DATABRICKS_CONFIG_FILE` and `DATABRICKS_CONFIG_PROFILE` are set, and `/Workspace` is blocked. The Sandbox API returns 404 for that id (MCP sandboxes are not visible to it), so the deletion is confirmed only by the MCP result.

Cleanup: the REST sandbox was deleted (GET 404) and all three retest conversations were deleted (DELETE 200, GET 404). A sandbox from an earlier Genie One UI test (outside this spike) returned no id and could not be deleted from here.

## End-to-end test (2026-12-20, scratch instance, option B)

Evidence: `out/04_genie_one_e2e.md`. Something outside Genie One created a REST sandbox with the owner's token (`gbw-g1-e2e`); Genie One's own code execution cannot (`POST /api/2.0/sandboxes` -> PermissionDenied). Then, one command per Genie One turn, all through `system.ai.sandbox` `run_code` with that id:

1. Sparse clone of this branch; `bundle validate --strict`; `deploy_instance.py --check-only`; `deploy_instance.py` (instance `-g1-e2e`: 3 new jobs, creator and `run_as` = owner, post-deploy checks passed).
2. A real `git push` of a throwaway branch with the owner's Git credential: the sandbox has the Databricks Git credential helper preconfigured (GitHub OAuth); with the helper disabled the push fails.
3. `jobs run-now` setup with `run_smoke=true`: SUCCESS in 97 s, skills published, 4 automations owned by the owner, smoke 2/2 iterations.
4. `jobs run-now` build: `BUILD_PASSED`; the session wrote `out/hello.md` as the owner and loaded its skill through MCP. Genie One's `jobs get-run` read matched.

Lessons for a Genie One skill: one command per turn (a long multi-step prompt failed after 318 s with no tool call); CLI 1.31.0 `jobs run-now` takes parameters only as `--json` with `job_id` inside it; quote variable values (a project name with spaces broke an unquoted `$(...)`); MCP `run_code` commands do not appear in the sandbox's REST command log, so check effects.

Left for the owner: the throwaway remote branch `mg-genie-sbx-e2e-push-test` (deleting it needs the owner's confirmation), the 3 scratch jobs, 4 automations, the schema `hls_fde_dev.scratch_gbw_g1e2e` and the bundle folder.

## Options

* **A. Genie One + ephemeral MCP sandbox per task.** Still blocked after the retest: `system.ai.sandbox` now loads in Genie One, but sandboxes from `create_sandbox` have no credential. Needs an `identity` or `api_scopes` input on `create_sandbox`, like the REST spec.
* **B. Persistent credentialed sandbox per builder.** A setup step (Genie Code or CLI) creates `sandboxes/gbw-<user>` with `databricks_access_token_included` and `persistence_enabled`, clones the bundle and sets a Git credential; Genie One drives it by id through `system.ai.sandbox` `run_code`. Proven from Genie Code (01, section B) and **from Genie One** for reads (Retest, test 1). Missing: a supported way to create the sandbox for a builder (a setup step, a small app, or a function), and the planner's Genie One instructions for using it. Untested: bundle validate and deploy and `jobs run-now` from Genie One, whether another user can drive a sandbox by id, token lifetime, the 24 h runtime limit, and stop/start.
* **C. Custom UC MCP service on Databricks Apps (`gbw-mcp`).** A few narrow tools: `plan_lint` (manifest checker), `write_project_file`, `bundle_validate` and `deploy_instance`, `run_setup`, `start_build`, `build_status`, `repair_build`, each calling the CLI or SDK under the user's identity (on-behalf-of) or a declared service principal. Works within today's limits (custom UC MCP services are loadable, as the `devin` service shows) and Unity Gateway governs it (EXECUTE grant, audit). More to build and own.

## Identity and permissions

* Everything ran as the owner. Genie One code execution adds no permissions and has a downscoped token; a REST-created sandbox carries a PAT-type token (`auth_type = pat`) with the caller's rights, so it is as powerful as the user. Treat it as a credential: ephemeral, deleted after use.
* A build job runs as the automation owner (item 34), so a Genie One user who deploys their own instance also owns its automations. A shared instance needs the owner to deploy it.
* Genie One users need CAN USE on a SQL warehouse; consumer-only users cannot use code execution, and account-only users' MCP connectors cannot write (docs, not tested).

## Packaging

* Install `genie-build-planner` (and later monitor) for Genie One users: a workspace skill under `.assistant/skills`, or published and enabled (item 34: API-published skills start Disabled). Add a short Genie One section to the planner: no CLI in chat; hand deploy and run to the tool from option B or C.
* Ship option C's MCP service as a bundle resource of genie-build-waves so `deploy_instance.py` can deploy it with the instance.

## Product asks

1. ~~`system.ai.sandbox` available as a Genie One connector~~ (done; enabled 2026-12-20). `system.ai.dbsql` not rechecked.
2. MCP `create_sandbox` able to provision a workspace credential (same as REST `spec.identity`), and MCP sandboxes visible to the Sandbox API.
3. Genie One code execution: a way to grant API scopes (`jobs`) or use the CLI, within the user's own permissions.
4. An API to enable a published UC skill for a user (item 34).

## Recommendation

Session execution stays in Genie Code. After the retest, option B is the shortest path for setup and job control from Genie One. Next steps, as follow-up backlog items:

1. **Now, small:** make `genie-build-planner` installable for Genie One and add a Genie One note to it (planning and writing plan files from chat; use a builder sandbox for CLI work).
2. **Next:** option B end to end: a way to create a builder's sandbox with a token, then from Genie One run `bundle validate`, deploy on a scratch instance, and `jobs run-now` on the smoke job. Settle token lifetime and who may drive a sandbox.
3. **Fallback:** option C (custom MCP) if option B's sandbox lifecycle or identity model does not hold up.
4. **Watch:** product ask 2. Once `create_sandbox` can provision a credential, option A needs no setup step.
