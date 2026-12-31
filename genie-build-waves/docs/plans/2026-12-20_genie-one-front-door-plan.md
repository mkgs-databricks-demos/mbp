# Plan: Genie One front door for genie-build-waves (backlog item 36)

**Date:** 2026-12-20
**Status:** Proposed 2026-12-20, awaiting the owner's answers to Q1-Q5. Nothing built yet.
**Backlog:** item 36 in `docs/plans/2026-11-15_framework-backlog.md`. Follows item 35 (spike report `docs/plans/2026-12-20_spike-genie-one-coworker.md`, option B) and its end-to-end test (same report, section "End-to-end test"; evidence `scratch/spike-genie-one-sandbox/out/04_genie_one_e2e.md`). Absorbs follow-up 35a (planner for Genie One) and implements 35b.

## Goal

A builder can plan, deploy, start and check a genie-build-waves build from Genie One chat, without the workspace UI and without knowing the CLI, while sessions keep running in Genie Code job tasks.

Done when, on a scratch instance, a **fresh Genie One conversation** that is given only a project folder and a sandbox id (no scripts pasted by a person) deploys the instance, runs setup with smoke, starts the build and reports `BUILD_PASSED`, using only the new skill's text; and each step is confirmed by independent Jobs API and workspace reads, as in the end-to-end test.

## What the end-to-end test proved, and what it left out

Proved (2026-12-20): with a REST-created sandbox carrying the owner's token, Genie One ran clone, `bundle validate --strict`, `deploy_instance.py` (check-only, then deploy), setup with `run_smoke=true`, the build to `BUILD_PASSED`, and a real `git push` with the owner's Git credential (preconfigured credential helper), all through `system.ai.sandbox` `run_code`.

Left out:

* **The sandbox must be created outside Genie One.** Genie One's own `create_sandbox` gives a sandbox with no credential, and its code execution gets PermissionDenied on `POST /api/2.0/sandboxes`. In the test a Genie Code session created it.
* **A person wrote every command.** Genie One followed one exact script per turn. The mistakes it hit (no `--job-parameters` flag in CLI 1.31.0; `--json` must hold `job_id`; a project name with spaces broke an unquoted argument; one long multi-step prompt failed after 318 s) are the things a skill must get right.
* **Planning was not tested from Genie One with the real planner** (`genie-build-planner` is not installed for Genie One; spike, turn 4).
* Not tested: token lifetime, the sandbox runtime limit, stop and start, and whether another user can drive a sandbox by id.

## Design

### D1. New skill `genie-build-genie-one` (the front door)

`src/skills/genie-build-genie-one/SKILL.md`, written for Genie One (no `runGit`, no `readSkillFile` of framework files, no Jobs API from its own code execution). Sections:

1. **When to use.** The user wants to plan, deploy, start, check or stop a genie-build-waves build from Genie One.
2. **Which skill does what.** Planning and plan files: `genie-build-planner` (D3). Deploy, setup, start and status: this skill, through the builder sandbox. Sessions: Genie Code job tasks (runner and integrator skills); never run them from chat. Repairs and code review: the `genie-build-monitor` skill in Genie Code (Genie One may only report and suggest; Q4).
3. **Before anything: find the sandbox.** Ask for the sandbox id, or use the default `gbw-<user>` (D2). Check it with one `run_code` call (`databricks current-user me`, `databricks -v`). If it fails or the id is unknown, stop and tell the user to run the bootstrap (D2), with the exact command. Never call `create_sandbox` for build work: its sandboxes have no credential.
4. **Step catalog.** One command per Genie One turn, each a fixed template with filled-in values, then paste the raw output and say whether it passed:
   * `clone`: sparse clone of the framework branch into `/tmp/fw` (from the vars file or the user).
   * `validate`: `bundle validate --strict --target <t>`, with variables passed as a list (D4 helper), never an unquoted `$(...)`.
   * `check`: `deploy_instance.py --target <t> --vars <file> --check-only`.
   * `deploy`: same without `--check-only`; only after `check` passed in the same conversation and the user agreed.
   * `setup`: `databricks jobs run-now --json '{"job_id": <setup>, "job_parameters": {"run_smoke": "true"}}' --no-wait`, then status reads until it ends.
   * `start`: the same for the build job (no parameters).
   * `status`: `databricks jobs get-run <run_id>` reduced to state, result and per-task results; plus the build's `build_verdict.json` and session status files under `<build_root>/<status_dir>/<run_id>/`.
   * `stop`: `databricks jobs cancel-run <run_id>`, only when the user asks.
5. **Rules.** One command per turn; on failure, stop and propose the fix, do not retry on your own. Never deploy or run another instance's jobs (the job ids come from `deploy_instance.py` output or bundle state for this vars file). Never run setup as a service principal. Never use `--force` unless the user asks. Do not print the token or the contents of `databrickscfg`. Destructive actions (cancel, `bundle destroy`, deleting branches or schemas) need the user's explicit request naming the thing.
6. **Reading results.** How to read `BUILD_PASSED` / `BUILD_FAILED`, a blocked session's `blocked_on`, and when to hand over to the owner or the monitor (Q4).
7. **Cleanup.** At the end, offer to delete the sandbox (the user runs the bootstrap's `delete`; D2).

The catalog's command templates live in one place (D4) so the skill text and the tests agree.

### D2. Bootstrap script `scripts/create_builder_sandbox.py`

Run outside Genie One (Genie Code, the web terminal or a local CLI with the user's profile). Subcommands:

* `create [--name gbw-<user>] [--persist]`: `POST /api/2.0/sandboxes?sandbox_id=<name>` with `spec.identity.databricks_access_token_included = true` and `spec.storage.persistence_enabled = <persist>`; wait for RUNNING; check with `exec-sync` (`databricks current-user me` = the caller, CLI version); print the id and the one line to paste into Genie One.
* `status`: GET the sandbox and run the same check.
* `delete`: `DELETE /api/2.0/sandboxes/<name>` and confirm GET 404.

Default name `gbw-<user name before @, lowercased, non-alphanumerics to ->`; one sandbox per builder, reused across conversations. Uses the Sandbox REST paths proven in the spike (`exec-sync`, not `run-command-sync`, which returns 501). Never prints the token. Exit codes: 0 OK, 1 check failed, 2 API error.

### D3. Planner for Genie One (was 35a)

Make `genie-build-planner` loadable from Genie One (same packaging as D5) and add a short "From Genie One" section: plan in chat, write plan files and `waves.json` through the builder sandbox (`/Workspace` is writable there; verified in the spike), run the manifest validator there before deploy, then hand over to the front-door skill.

### D4. Shared command helpers and tests

New pure module `scripts/genie_one_commands.py`: `sandbox_name(user)`, `vars_args(vars_dict)` (a list, so values with spaces stay one argument), and one builder per catalog step returning the exact shell line (`shlex.quote` for every value). The skill's templates are written from it, and tests check that:

* every `run-now` uses `--json` with `job_id` inside and no positional id, and no command uses `--job-parameters`;
* a project name with spaces round-trips through `vars_args` and `shlex.split`;
* the skill text contains each template exactly as the builders render it for placeholder values (so the two cannot drift);
* `sandbox_name` handles dots, plus signs and upper case.

### D5. Packaging

* Setup publishes `genie_build_genie_one` (and the planner) to the instance's skills schema like the other skills (new variable `genie_one_skill_id`).
* Because API-published skills start Disabled (item 34) and Genie One cannot use a disabled skill, README tells the builder to enable both skills once in the Skills UI, or to install them as workspace skills under `.assistant/skills` (Genie One used the runner's workspace copy in the spike). Q2 picks the default.
* README gets a short "From Genie One" section: bootstrap, enable skills, the first message to send, cleanup.

## Phases

1. D4 helpers and tests (no workspace effect).
2. D2 bootstrap script; test it on a scratch sandbox (create, status, delete; GET 404 after delete).
3. D1 skill text from D4; D3 planner section.
4. D5 packaging (setup publishes; README).
5. **Acceptance run** on a fresh scratch instance (new suffix): bootstrap, enable the skills, then one fresh Genie One conversation given only the project folder, the vars file and the sandbox id. Count the turns and the commands it chose; confirm each step with my own reads; clean up (sandbox, conversations; the owner deletes jobs).
6. **Open-question probe** (can run beside phase 5): token lifetime and the runtime limit (a sandbox left running overnight; `current-user me` the next day).

## Stop and start (tested 2026-12-20)

Two scratch sandboxes, both with the owner's token, one with `persistence_enabled = true` and one without; both deleted afterwards (GET 404).

* **Stop needs persistence.** `POST /api/2.0/sandboxes/<id>/stop` on a non-persistent sandbox returns 400 ("StopSandbox is not supported when home_volume_persisted is false"); its only lifecycle is create and delete. Persistence is set at creation.
* **Same id, same home.** A persistent sandbox stopped in 34-58 s and restarted with `POST .../start` (PENDING, then RUNNING in about 3 s). `$HOME` (a separate 98 GB volume) kept a marker file and a sparse clone across two stop/start cycles; `/tmp` was wiped.
* **Credentials survive.** After restart, `current-user me` = owner and `git push --dry-run` of a new branch from the clone in `$HOME` succeeded (no branch created on the remote).
* **A command wakes a stopped sandbox.** Both `exec-sync` and Genie One's `system.ai.sandbox` `run_code` with the id ran on a STOPPED sandbox and left it RUNNING (a following `start` returned "already active"). So Genie One needs no start step.
* `spec.compute.inactivity_timeout` auto-stops an idle sandbox (tested below).

## Idle auto-stop and the 45 s command limit (tested 2026-12-20)

Persistent scratch sandbox `gbw-idle-test`, `inactivity_timeout = "120s"` (deleted afterwards, GET 404).

* **Auto-stop works.** Idle after a short command: STOPPING at 131 s, STOPPED at 151 s.
* **`exec-sync` returns after about 45 s** whatever `execution_timeout` says: `sleep 60` returned at 45 s with empty output and no exit code; `sleep 30` returned normally. The command itself seems to keep running and counts as activity: after a 200 s command the sandbox stopped about 282 s after the call returned (about 155 s left + 120 s).
* **A detached background process does not count as activity.** `nohup ... &` with 150 s of work: the sandbox stopped at 131 s and the process never finished (its output file was missing after restart).
* **Any sandbox API call can wake it**, even `GET .../commands` (which returned an empty list).

Consequences for D1 and D2: steps that can exceed about 40 s (`deploy`, `bundle validate` on a cold sandbox) must not rely on one synchronous call; run them detached with output to a log in `$HOME` and read the log in later turns (`status` step), and set `inactivity_timeout` longer than the longest step (for example 30 min; polling counts as activity). Jobs started with `--no-wait` are unaffected. The MCP `run_code` limit was not measured (all end-to-end steps took 20-46 s).

## Can another identity drive my sandbox? (tested 2026-12-20)

Probe notebook `scratch/spike-genie-one-sandbox/sbx_other_identity_probe`, run as one-time job runs against the owner's persistent sandbox `gbw-share-test` (deleted afterwards).

| Call | As the owner (run 563736757660536) | As service principal `hls_fde_admin` (run 513626968997409) |
| --- | --- | --- |
| List sandboxes | sees it | empty list |
| GET | 200 | 403 `sandboxes.get` denied ("or it might not exist") |
| `exec-sync` | 200, runs as the owner | 403 |
| Files API list of `$HOME` | 200 | 403 |
| MCP `system.ai.sandbox` `run_code` with the id | succeeded | refused (PERMISSION_DENIED from `sandboxes.get`) |
| Control: create, run, delete its own sandbox | 200 / OK / 200 | 200 / OK / 200 |

So a sandbox id is not a capability: only its owner can read or drive it, through REST or Genie One, and no sharing API exists (the API catalog has no sandbox permissions endpoint). Not tested: a workspace admin user and a second human user; the error text suggests the same check. Consequence: one sandbox per builder; a team cannot share one builder sandbox, and the skill must ask each user for their own.

Consequence for D2 and Q3: `create` should default to `--persist` with an inactivity timeout, keep the clone in `$HOME` (not `/tmp`), and add `stop`; `delete` remains for tokens that must be revoked.

## Risks

* The sandbox carries a PAT-type token with all of the user's rights. Keep it per user, delete it when idle, never share its id, and keep the destructive-action rule in D1.
* Genie One may still mangle long outputs or improvise commands. The acceptance run measures this; the fallback is option C (custom UC MCP service with narrow tools; spike report, Options).
* CLI flags change between versions: the tests pin the templates to CLI 1.31.0 (the sandbox image); the bootstrap prints the CLI version so a mismatch is visible.
* Product changes may make parts of this unnecessary: if MCP `create_sandbox` gains a credential (spike product ask 2), D2 shrinks to a skill step.

## Questions for the owner

* **Q1.** Skill name `genie-build-genie-one`? (Alternative: `genie-build-front-door`.)
* **Q2.** Default install for Genie One: publish to UC and enable in the Skills UI (recommended: same path as the other skills), or workspace skills under `.assistant/skills`?
* **Q3.** Sandbox lifetime: ephemeral per build, or persistent `gbw-<user>` with `--persist`? Recommended after the stop/start test: persistent, with an inactivity timeout (for example 1 h), deleted when the builder is done with the project.
* **Q4.** May Genie One start repairs (`jobs repair-run`) through the sandbox, or only report and hand over to the monitor in Genie Code? Recommended: report only for now.
* **Q5.** Should Git work (commit and push of plan files) be in the catalog? The test proved the credential works; recommended: yes, on a feature branch only, never `main`.
