# Spike: genie-build-waves as a Genie One co-worker (backlog item 35)

Status: **SPIKE, done 2026-12-20.** Branch `mg-genie-build-waves-genie-one`. Raw evidence in the scratch project `/Users/matthew.giglia@databricks.com/scratch/spike-genie-one-sandbox` (`out/01_sandbox_probe.md`, `out/02_genie_one_probe.md`). Nothing was deployed or run against a real build (build 2 is pending); every sandbox and probe conversation was deleted.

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
| Genie One's loadable connectors list custom UC MCP services (including `dev_matthew_giglia_build_waves.devin`) and system.ai Atlassian, GitHub, Gmail, Google Calendar, Google Drive, Microsoft 365 and Slack. **`system.ai.sandbox` and `system.ai.dbsql` are not listed** | 02, turn 1 |
| Of the framework skills, Genie One can use `genie-build-session-runner` (workspace copy). The UC copies of monitor and integrator exist but are off (item 34's Disabled toggle). **`genie-build-planner` is not installed** (it is in `src/skills/` but not in `.assistant/skills` or published), so Genie One improvised a plausible two-wave `waves.json` from the runner skill and said itself it could not confirm the schema | 02, turns 2 and 4 |
| Genie One said its code execution writes to a per-conversation `outputs/` folder and that "other workspace locations are read-only unless you give me write access". This comes from its skill text and was **not tested** | 02, turn 3 |

## Per-stage verdict

| Stage | In Genie One today | With a credentialed sandbox (REST create + MCP `run_code`) | Notes |
| --- | --- | --- | --- |
| Plan and design (talk through the project, decompose into waves) | **Workaround**: works conversationally; needs `genie-build-planner` installed (workspace skill or published and enabled) to be authoritative | n/a | Planner reads README, `docs/manifest-schema.md` and the examples from the bundle path; Genie One can read `/Workspace` |
| Write plan files and `waves.json` | **Workaround** (untested): Genie One's `outputs/` folder or granted write access | **Works** (verified write, read and delete under `/Workspace`) | |
| Setup and deploy (`deploy_instance.py`, `bundle deploy`, setup job) | **Blocked**: no CLI, no `jobs` scope | **Works up to validate** (`bundle validate --strict` OK); deploy and `jobs run-now` use the same CLI auth but were not run (build 2 pending) | Setup creates the automations as its `run_as` identity, and the build must run as that owner (item 34) |
| Execute sessions | **By design not in Genie One**: sessions are Genie Code job tasks (`genie_code` task type, auto-approve, `readSkillFile`, `runGit`) | same | Genie One only starts the build |
| Start the build job, read status, repair | **Blocked** from code (no `jobs` scope); no connector offers Jobs actions | **Works** for reads (`jobs get`, `list-runs`); run-now and repair untested | A read-only status brief might work via Genie One SQL over `system.lakeflow` job tables (not tested) |
| Monitor on a schedule | **Workaround**: Genie One scheduled tasks (post results to a chat thread and email; per the docs, shared skills work in them) could call the same tools once they exist (not tested) | n/a | The genie-build-monitor skill is Genie Code-only today (`runGit`, repair) |

In short, the blocker is not the sandbox but **how Genie One reaches a credentialed one**: the MCP-created sandbox has no credential, a REST-created one does, and Genie One cannot load `system.ai.sandbox` and cannot call the Jobs API from its own code (no `jobs` scope; calling the Sandbox API from it was not tried).

## Options

* **A. Genie One + ephemeral MCP sandbox per task.** Blocked today: needs `system.ai.sandbox` loadable in Genie One and credentials in MCP-created sandboxes (an `identity` or `api_scopes` input on `create_sandbox`, like the REST spec).
* **B. Persistent credentialed sandbox per builder.** A setup step (Genie Code or CLI) creates `sandboxes/gbw-<user>` with `databricks_access_token_included` and `persistence_enabled`, clones the bundle and sets a Git credential; Genie One drives it by id through `system.ai.sandbox` `run_code`. Proven from outside Genie One (section B). Still needs `system.ai.sandbox` loadable in Genie One. Token lifetime, the 24 h runtime limit and stop/start are untested.
* **C. Custom UC MCP service on Databricks Apps (`gbw-mcp`).** A few narrow tools: `plan_lint` (manifest checker), `write_project_file`, `bundle_validate` and `deploy_instance`, `run_setup`, `start_build`, `build_status`, `repair_build`, each calling the CLI or SDK under the user's identity (on-behalf-of) or a declared service principal. Works within today's limits (custom UC MCP services are loadable, as the `devin` service shows) and Unity Gateway governs it (EXECUTE grant, audit). More to build and own.

## Identity and permissions

* Everything ran as the owner. Genie One code execution adds no permissions and has a downscoped token; a REST-created sandbox carries a PAT-type token (`auth_type = pat`) with the caller's rights, so it is as powerful as the user. Treat it as a credential: ephemeral, deleted after use.
* A build job runs as the automation owner (item 34), so a Genie One user who deploys their own instance also owns its automations. A shared instance needs the owner to deploy it.
* Genie One users need CAN USE on a SQL warehouse; consumer-only users cannot use code execution, and account-only users' MCP connectors cannot write (docs, not tested).

## Packaging

* Install `genie-build-planner` (and later monitor) for Genie One users: a workspace skill under `.assistant/skills`, or published and enabled (item 34: API-published skills start Disabled). Add a short Genie One section to the planner: no CLI in chat; hand deploy and run to the tool from option B or C.
* Ship option C's MCP service as a bundle resource of genie-build-waves so `deploy_instance.py` can deploy it with the instance.

## Product asks

1. `system.ai.sandbox` (and `system.ai.dbsql`) available as Genie One connectors.
2. MCP `create_sandbox` able to provision a workspace credential (same as REST `spec.identity`), and MCP sandboxes visible to the Sandbox API.
3. Genie One code execution: a way to grant API scopes (`jobs`) or use the CLI, within the user's own permissions.
4. An API to enable a published UC skill for a user (item 34).

## Recommendation

Do not move setup or execution into Genie One yet. Next steps, as follow-up backlog items:

1. **Now, small:** make `genie-build-planner` installable for Genie One and add a Genie One note to it (planning and writing plan files from chat).
2. **If business-user builds are wanted before the product asks land:** prototype option C with the read-only tools first (`plan_lint`, `build_status`), then `start_build` and setup.
3. **Watch:** product asks 1 and 2. Once both exist, option B (then A) needs no custom service and reuses the CLI flow verified here.
