# genie-build-waves

A reusable Declarative Automation Bundle that orchestrates parallel Genie Code sessions to do any kind of work inside Databricks. Decompose any large project — code builds, data pipelines, ML training, migrations, infrastructure setup — into dependency-ordered waves. Run sessions in parallel within each wave, and gate progression with deterministic quality checks.

## What you can build with this

* **DABs bundles and apps** — Author code in parallel sessions, commit per wave (`git` mode)
* **Data engineering pipelines** — Create tables, run notebooks, validate outputs (`workspace` mode)
* **ML model training** — Parallel EDA, feature engineering, and model training with champion selection
* **Platform migrations** — Move workloads from external platforms into Databricks
* **Infrastructure setup** — Create schemas, volumes, endpoints, grants across environments
* **Testing campaigns** — Run validation notebooks in parallel, gate on pass/fail
* **Documentation** — Generate docs, diagrams, or reports across a project

## How it works

```
Wave 0:  [01] -> integrate -> gate -> gate_check (If/else)
                                          |
                                        true
                                          |
Wave 1:  [02] [03] [04] -> integrate -> gate -> gate_check
                                                    |
                                                  true
                                                    |
Wave N:  [...] ----------> integrate -> gate -> gate_check -> done

build_verdict (run_if ALL_DONE, depends on every gate and sync): fails the run if any gate or sync failed

git / hybrid workflows: each wave starts with sync -> synced (If/else), which pulls the build branch
```

Each wave follows a four-phase pattern, after a branch sync in `git` / `hybrid` workflows:

0. **Branch sync** (`git` / `hybrid` workflows, `workflow.sync_branch`, default on) — `wN_sync` (notebook) pulls the build branch into the `build_root` Git folder, then `wN_synced` (If/else) lets the sessions start. The integrator never pulls, so this is how a fix pushed to the branch from elsewhere reaches a repaired run: repair from `wN_sync`. A failed sync (folder on another branch, or an incoming commit changes a file left uncommitted in the folder) excludes the wave, and `build_verdict` fails the run. See [Branch Sync](docs/manifest-schema.md#branch-sync).
1. **Sessions** (`for_each` at full wave concurrency) — Genie Code tasks that each complete one plan file. `edit` sessions write files within `owned_paths`; `execute` sessions run notebooks/SQL; `configure` sessions set up resources; `converge` sessions (follow-up builds) deploy, read telemetry, fix and redeploy.
   * **Continuation passes** (manifest or wave `continuation_passes`, default 1, `0` = off) — a session that hits the Genie Code step limit still ends its iteration SUCCESS, and a repair cannot re-run it. `wN_find_incomplete` (notebook, `run_if: ALL_DONE`) lists sessions whose status file is missing, unreadable or not final (anything but `pass`, `fail`, `blocked`, `error`); `wN_has_incomplete` (If/else) and `wN_continue` (`for_each`) re-run only those, with `continuation=k`, so each resumes from `progress.next`. When nothing is incomplete the continue task is Excluded and the integrator runs as before. See [Continuation Passes](docs/manifest-schema.md#continuation-passes).
2. **Integrator** (single Genie Code task, `run_if: ALL_DONE`) — Collects session status files, runs gate checks. In `git`/`hybrid` mode: checks for stray files and commits by explicit path (the *only* committer). In `workspace` mode: status collection and gates only.
3. **Gate notebook** (`run_if: ALL_DONE`) — Reads the integrator's gate JSON and every session's status file independently. Sets a `gate_passed` task value (`true`/`false`).
4. **Gate check** (If/else condition task) — Checks `gate_passed == "true"`. If false, all downstream wave tasks are **Excluded** — zero compute on cascade failure.

After the last wave, **`build_verdict`** (notebook, `run_if: ALL_DONE`, depends on every wave's gate) reads each gate's task state and `wave_<N>_gate_result.json` and raises `BUILD_FAILED` when any gate failed, so the run ends **FAILED** and notifications fire. If no gate was checked at all (every wave disabled, excluded or not in the run), it succeeds with `BUILD_WARNING: no wave gate was checked in this run (...)` instead of a pass. The gate itself never raises on a failed wave: a FAILED gate would make the next wave `UPSTREAM_FAILED`, and that wave's `run_if: ALL_DONE` integrator and gate would still run (Jobs treats Upstream failed as failed, and ALL_DONE runs regardless of status).

## Initial builds and follow-up builds

| Phase | Waves | Sessions | Gate | Pass means |
|---|---|---|---|---|
| **Initial build** | Wide, parallel | `edit` / `execute` / `configure`, disjoint ownership | Static (validate, files, tables) | The pieces exist |
| **Follow-up (convergence)** | Sequential, one session each | `converge`: deploy, read telemetry, fix, redeploy | Static + deterministic `runtime_gate` | It deploys, runs, stays up, logs are clean |

A follow-up appends waves to the same `waves.json`. Optionally start with a parallel `edit` wave for known, file-disjoint errors; then add one `converge` wave per deployable thing, in dependency order. Each `converge` session gets `runtime_targets` (how to deploy it, where its OTel logs land, what "stable" means) and loops up to `max_attempts`. The gate notebook then checks the target itself. For an app: deployment succeeded during this run, `RUNNING`, unchanged through a soak window, no error lines for that deployment, startup markers present; for custom agents and MCP servers, optional `probes` (HTTP or MCP `initialize`, authenticated as a service principal whose OAuth credentials sit in a secret scope, `probe_auth`) pass, and the probe traffic shows up as traces without errors (`min_traces`, `max_trace_errors`) in the app's OTel spans table in Unity Catalog and/or its MLflow 3 experiment. For a job or pipeline: its latest run or update since the build started succeeded; for a pipeline, optionally its expectation failures and dropped records stay within `max_failed_records` / `max_dropped_records`. For an AI/BI dashboard: published during this run, and every dataset query passes `EXPLAIN` (or runs with `LIMIT 1` when `execute_datasets` is set). For a Genie space: updated during this run, warehouse attached, every table and metric view resolves, column configs match the current columns, and every example SQL passes `EXPLAIN`; optional `probe_questions` must produce SQL that runs (recorded as warnings by default, `probe_mode: fail` to block). For a table (any wave, no converge session needed, e.g. `workspace` mode): it exists, has the `required_columns`, at least `min_rows` rows, and was written during this run. **A passing stable build is part of the pass criteria.**

Deploys are single-writer: the setup job rejects any wave where a deploying session (`converge` or `allow_deploy`) shares the wave with another session. See `examples/converge-waves.json`.

### Several builds in one manifest: archived waves

Keep earlier builds in `waves.json` as history instead of deleting them. Mark every wave of a finished build `"archived": true` and append the next build's waves. Name waves `<build>-<n>` (`"wave_id": "4-1"`, with an optional informational `"build": "4"`), so task keys read `w<build>-<n>_sessions`, `w4-1_integrate`, `w4-1_gate`, `w4-1_gate_check`.

* Setup generates **no** tasks for archived waves; the first runnable wave has no upstream dependency. It prints `Manifest OK: N waves (A archived, R runnable), S sessions, T runtime targets`.
* Archived waves are still validated (unique wave ids and session ids, modes, `runtime_gate` and converge targets that exist); the single-writer rule is skipped for them.
* `depends_on` entries that name archived sessions count as done. Runners, the integrator and the gate notebook never expect `.build-status` files for them.
* "First wave" (remote-branch check) and "last wave" (unclaimed carryover) mean the first and last **runnable** wave.

Manifests without `archived` behave exactly as before. See [docs/manifest-schema.md](docs/manifest-schema.md#archived-waves).

A manifest can span several bundles. List them in a wave's `validate_bundles` (`root` + `target` each) and the integrator runs `bundle validate --strict` on every one; the gate notebook fails the wave if any is missing or failing. Runtime targets carry their own `bundle_root` and `bundle_target`. See [docs/manifest-schema.md](docs/manifest-schema.md#multiple-bundles-in-one-manifest).

## Architecture

| Component | Path | Purpose |
|---|---|---|
| Session Runner skill | `src/skills/genie-build-session-runner/SKILL.md` | Prompt for one session: load manifest, read plan, implement within owned paths, validate, write status JSON |
| Wave Integrator skill | `src/skills/genie-build-wave-integrator/SKILL.md` | Prompt for per-wave integration: collect status, check strays, commit+push, write gate JSON |
| Build Monitor skill | `src/skills/genie-build-monitor/SKILL.md` | Optional external monitor (any agent with the Databricks CLI and Git): reports waves, repairs per a decision table, optional level 3 fix-and-repair via `wN_sync`, code review after the build. Setup publishes it to UC as `<skills_catalog>.<skills_schema>.genie_build_monitor` for agents that read UC Skills; no automation uses it. See `docs/plans/2026-11-03_devin-monitor-requirements.md` |
| Build Planner skill | `src/skills/genie-build-planner/SKILL.md` | Planning guide you give Genie Code in your project folder: decompose into waves/sessions, write plans and `waves.json`. Not published to UC |
| Branch sync notebook | `src/notebooks/sync_branch.ipynb` | First task of each wave in `git` / `hybrid` workflows: pulls the build branch into the Git folder (helpers in `branch_sync.py`), writes `wave_<N>_sync.json`, sets `synced` for `wN_synced` |
| Monitor grants helpers | `src/notebooks/monitor_grants.py` | Least-privilege grants setup gives `monitor_principal`: USE CATALOG, USE SCHEMA, READ VOLUME on the monitor skill only, and CAN_READ on the build Git folder (`git_folder_of`, `repo_read_held`, `repo_grant_command`) |
| Find incomplete notebook | `src/notebooks/find_incomplete_sessions.ipynb` | Continuation pass: lists the wave's sessions with no final status (helper `incomplete_sessions` in `session_status.py`) and sets the `incomplete` / `has_incomplete` task values for `wN_continue` |
| Gate check notebook | `src/notebooks/wave_gate_check.ipynb` | Deterministic stop: reads gate + status files; for `runtime_gate` waves also checks app/job/pipeline/dashboard/Genie space state, soak stability, OTel error lines, app probes and traces, dashboard datasets, Genie space tables, example SQL and probe questions, pipeline expectation budgets, and `table` row counts, columns and freshness itself; checks `validate_bundles` results |
| App probe module | `src/notebooks/app_probes.py` | HTTP / MCP `initialize` probes against an app's own URL as the `probe_auth` service principal, plus MLflow 3 trace counts; shared by the gate and the smoke job |
| Manifest module | `src/notebooks/waves_manifest.py` | Manifest validation (including `archived` waves) and task-graph generation; shared by setup and the gate |
| Jobs API module | `src/notebooks/jobs_api.py` | Jobs API 2.2 calls (`jobs/get`, `runs/get` following `next_page_token`, `jobs/reset`, `run-now`); 2.1 rejects jobs with more than 100 tasks |
| Unit tests | `tests/` | Paged reads and reset of a job with more than 100 tasks (fake client), archived/runnable waves, backwards compatibility with `examples/` |
| Placeholder notebook | `src/notebooks/genie_task_placeholder.ipynb` | Stand-in for `genie_task` (bundle CLI has no schema); fails loud if run |
| Build verdict notebook | `src/notebooks/build_verdict.ipynb` | Final task (`run_if: ALL_DONE`, depends on every wave gate): fails the run with `BUILD_FAILED` when any gate failed or did not finish |
| Gate helpers | `src/notebooks/gate_helpers.py` | Pure helpers (tested): verdict, `required_checks`, Genie space content matching for freshness |
| Instance guard | `src/notebooks/instance_guard.py` | Pure ownership checks (tested), shared by the deploy script and setup: job `deployment.metadata_file_path` under the instance root, summary IDs vs remote state, build job manifest and latest run |
| Deploy script | `scripts/deploy_instance.py` | The supported way to deploy an instance: moves the local state cache aside, runs the instance guard, deploys, then checks job ownership again. Run it in the web terminal |
| Setup helper notebook | `scripts/setup_helper.ipynb` | Per-project helper driven by the vars file: validates the manifest, prints the deploy commands, finds the instance's jobs from its bundle state, runs setup and shows its result. Serverless-safe; never deploys or starts a build |
| Setup notebook | `src/notebooks/setup_build_waves_job.ipynb` | Validates the manifest, publishes the runner and integrator skills to UC, creates/reuses automations, generates the task graph (with per-task timeouts and retries) from the manifest, resets the build and smoke jobs |
| Build job YAML | `resources/build_waves.job.yml` | Shell job (one placeholder); setup notebook replaces with full wave graph |
| Setup job YAML | `resources/setup_build_waves.job.yml` | Runs the setup notebook. Run it after every deploy (deploy restores the placeholders); `run_smoke=true` also runs the smoke job |
| Smoke job YAML | `resources/build_waves_smoke.job.yml` | 2-item `for_each` nonce echo, a read-only `capability_probe` (CLI, apps/jobs read, SQL, telemetry) for converge sessions, and `app_probe_check` (`src/notebooks/app_probe_check.ipynb`), which proves from a job that the `probe_auth` service principal can call the apps, that their trace sources are readable, and that the job can read each Genie space's configuration (`CAN_EDIT`) |

## Getting started with Genie Code

Clone this repo into the same workspace where the project you want to build lives. The bundle and the project are separate Git folders — the bundle orchestrates the build, the project is what gets built.

```
/Workspace/Users/you@example.com/
  ├─ genie-build-waves/    ← this bundle (cloned once per workspace)
  └─ my-project/            ← the project being built
```

### Let Genie Code plan your build

Open Genie Code in your **project** folder and paste this prompt (replace the two paths):

> Read the build planner skill at `[/Workspace/Users/you@example.com/genie-build-waves]/src/skills/genie-build-planner/SKILL.md`, then read the files it references in that same `genie-build-waves/` directory (README, manifest schema, examples, and the two runtime skills). Once you understand the framework, analyze this project and help me decompose it into waves and sessions. The project is: **[describe what you're building]**. The genie-build-waves bundle is at `[/Workspace/Users/you@example.com/genie-build-waves]`.

Genie Code will:
1. Read the planner skill and all framework docs from the bundle repo
2. Analyze your project's files and structure
3. Propose a wave/session decomposition
4. Write the plan files, waves.json manifest, and plan index in your project
5. Deploy the bundle with `scripts/deploy_instance.py` and a vars file (does not modify `databricks.yml` — the bundle stays generic)

### Deploy and run

If you've already written your plans and manifest and just need to deploy:

> Read `[/Workspace/Users/you@example.com/genie-build-waves]/README.md`. Deploy the bundle with `scripts/deploy_instance.py` (run it with Python `subprocess`, not the CLI tool) and a vars file — do **not** edit `databricks.yml` (keep it generic so multiple projects can share the same bundle). My project is at `[project workspace path]` on branch `[branch name]`. Use catalog `[catalog]` and schema `[schema]` for skills. [Create the schema automatically / I already have this schema].

**Important:** Always pass project-specific values as `--var` flags at deploy time. Never edit `databricks.yml` with project-specific values — the bundle is a shared tool, not a per-project config file.

### The planner skill

The full planning guide lives at `src/skills/genie-build-planner/SKILL.md` in the bundle repo. It covers:
* Project analysis and workflow mode selection
* Session decomposition rules (ownership, sizing, mode selection)
* Wave grouping and gate design
* Plan file format and conventions
* Manifest and bundle configuration

## Prompt examples

Copy-paste prompts for the three most common Genie Code sessions:

* **New project** — Kick off an initial build: [docs/prompts/new-project.md](docs/prompts/new-project.md)
* **Follow-up build** — After the initial build completes, append convergence waves that deploy, read telemetry, and iterate until stable: [docs/prompts/follow-up-build.md](docs/prompts/follow-up-build.md)
* **Repair a failed wave** — Re-start the build from a specific wave's sessions, integrator, or gate step: [docs/prompts/repair-failed-wave.md](docs/prompts/repair-failed-wave.md)

Each prompt has bracketed placeholders for paths, names, and IDs. Replace them with your project's values before pasting into Genie Code.

## Quick start (manual)

### 1. Prepare your project

In your target project folder (Git folder for `git`/`hybrid` mode, any workspace folder for `workspace` mode):

1. Write **session plans** as markdown files in `docs/plans/` with numbered tasks, scope, and acceptance criteria.
2. Write a **plan index** (`docs/plans/INDEX.md`) with the dependency graph and wave grouping.
3. Create a **`waves.json` manifest** — choose your workflow mode:
   * `git` (default): for code builds in a Git folder (see `examples/waves.json`)
   * `workspace`: for notebook/SQL/SDK work with no Git (see `examples/workspace-waves.json`)
   * `hybrid`: for projects that mix file editing with notebook execution
4. Create a `docs/sessions/` directory for session summaries.
5. For `git`/`hybrid` mode: add `.build-status/` to `.gitignore`. Setup checks it: when no `.gitignore` between the Git folder root and the status folder ignores it, the summary's `status_dir_ignored` has `ok: false` and the line to add.

### 2. Deploy with `scripts/deploy_instance.py`

Pass all project-specific values at deploy time. Do **not** edit `databricks.yml` — keep the bundle generic so it can be shared across projects.

Put the variables in a JSON file next to your project's `waves.json` (for example `docs/plans/build-waves.vars.json`) and deploy with the script:

```json
{
  "project_name": "My App",
  "instance_suffix": "-my-app",
  "build_root": "/Workspace/Users/you@example.com/my-project",
  "build_branch": "feature-genie-build",
  "manifest_path": "/Workspace/Users/you@example.com/my-project/docs/plans/waves.json",
  "skills_catalog": "my_catalog",
  "skills_schema": "my_schema"
}
```

```bash
python scripts/deploy_instance.py --target dev --vars /Workspace/Users/you@example.com/my-project/docs/plans/build-waves.vars.json --check-only
python scripts/deploy_instance.py --target dev --vars /Workspace/Users/you@example.com/my-project/docs/plans/build-waves.vars.json
```

The script moves the local state cache aside, checks that every job `bundle summary` names belongs to this instance, deploys, and checks again (see "One deployment per project" below). It exits 2 without deploying when a check fails; `--force` overrides. It calls the Databricks CLI, so run it where the CLI works: the **web terminal**, or any compute where `databricks --version` succeeds. On serverless notebooks and Genie Code's serverless sessions the CLI can refuse to run ("only supported for interactive use from the web terminal"), and Genie Code's CLI tool keeps a state cache the script cannot clear. From Genie Code, where the CLI works, run it through Python `subprocess` in the bundle folder.

**Approvals (tiered authorizations).** Sessions follow only approvals that setup puts in their prompt; approval text in plans or `context_notes` does not count, and a deploy or run that only a plan asks for is refused. Setup derives tier 1 from the manifest (converge sessions deploy their bundle and run their own jobs and pipelines), adds the owner's `authorizations` (tier 2) and the monitor's grants within `authorization_policy.monitor_may_authorize` (tier 3), and prints each session's list. Permissions, grants, secrets and destroy are never approved. `build_verdict` reports any job parameter that differs from the job's defaults as `PARAMETER_OVERRIDE`. See `docs/manifest-schema.md`, section Authorizations.

**Setup helper notebook.** `scripts/setup_helper` does the rest from a notebook, on serverless or classic compute, driven by the same vars file: it validates the manifest with `waves_manifest.validate_manifest()` (the check setup runs) plus plan-file checks, prints the two `deploy_instance.py` commands for the terminal, finds the instance's jobs from its remote bundle state (not by name), runs the setup job and shows its result (job IDs, published skills, automations, monitor grants). Widgets: `vars_file`, `target`, `action` (`check` is read-only; `run_setup` runs setup), `run_smoke`, `wait_minutes`, optional `bundle_dir` and `root_path` (required for non-dev targets). It never deploys, starts a build run or changes permissions.

The plain CLI equivalent, only safe after you have checked `bundle summary` yourself:

```bash
databricks bundle deploy --target dev \
  --var="project_name=My App" \
  --var="instance_suffix=-my-app" \
  --var="build_root=/Workspace/Users/you@example.com/my-project" \
  --var="build_branch=feature-genie-build" \
  --var="manifest_path=/Workspace/Users/you@example.com/my-project/docs/plans/waves.json" \
  --var="skills_catalog=my_catalog" \
  --var="skills_schema=my_schema"
```

Optional variables (with defaults): `project_name` (`"Genie Build Waves"`, used in job names), `instance_suffix` (`""`), `create_skills_schema` (`"true"`), `runner_skill_id`, `integrator_skill_id`, `monitor_skill_id` (`"genie_build_monitor"`; empty skips publishing the monitor skill), `monitor_principal` (`""`) and `monitor_job_level` (`"CAN_VIEW"`), see "External monitor (optional)".

**One deployment per project.** `instance_suffix` is appended to the bundle root path (`.bundle/genie-build-waves<suffix>/<target>`), so each project gets its own **remote** deployment state and its own build, setup and smoke jobs. Use the same suffix every time you deploy or validate for a project. Without it, deploying for a second project replaces the first project's jobs.

`instance_suffix` does **not** isolate the CLI's local state cache. Every instance deployed from this folder shares `.databricks/bundle/<target>/`, and the Genie Code CLI tool keeps a cache of its own. If that cache holds instance A's state, deploying instance B binds to A's jobs: it renames them, resets the build job to the placeholder and points its defaults at B's manifest, so A's runs can no longer be repaired. Nothing warns. So:

* Deploy instances only with `scripts/deploy_instance.py`, which clears the folder cache and refuses foreign jobs.
* If you deploy with the plain CLI, first run `bundle summary` with the same `--var` flags and check the job IDs and names: a first deploy must show no job IDs, and an existing instance must show its own.
* Do not deploy instances through the Genie Code CLI tool; its cache cannot be cleared.
* Setup runs the same guard before it publishes or resets anything, and fails with `INSTANCE_GUARD_FAILED` when the jobs look like another instance's (for example the build job's latest run used a different manifest). If you deliberately moved a project to a new manifest, run setup once with `force=true`.

Background: [docs/plans/2026-10-26_instance-state-isolation.md](docs/plans/2026-10-26_instance-state-isolation.md).

**A dedicated build Git folder per instance.** Use a `build_root` Git folder that only this instance uses, not the folder you work in interactively, demo from, or build another project in. Clone a second Git folder of the same repo for the build if needed, and review from the remote branch or your own folder. Reasons, all seen in real builds:

* Sessions and the integrator run the project's tests **in place** in `build_root`, so gitignored files there are part of the test environment. A `.databricks/` cache left by an interactive `bundle validate` broke a file-set comparison test in one build.
* The folder must stay on the build branch for the whole build (branch sync never switches it), and a blocked or failed session leaves its files uncommitted there between runs. Interactive work can overwrite them, and an incoming commit that touches one fails the next `w<wave>_sync`.
* A demo or other work in the same folder then has to wait for the build, or switch the folder's branch and break the next run.

Pick `build_branch` before the first build: an instance's branch only changes by redeploying it (see "Retarget after merge").

**Test ownership warning.** Setup warns when a session owns a file or folder that a test under `test_roots` (default `tests/`) is named for, for example `src/pkg/manifest/schema/` and `tests/unit/test_schema.py`, and no session in the same wave owns that test. A change the test pins would fail the gate one session run later. See `test_roots` in [docs/manifest-schema.md](docs/manifest-schema.md).

### 3. Run setup to patch jobs

```bash
# Run setup to patch placeholders into real Genie Code tasks:
databricks bundle run setup_build_waves --target dev
```

### 4. Smoke test

Run setup with `run_smoke=true` to verify Genie Code tasks work inside `for_each`:

```bash
databricks bundle run setup_build_waves --target dev --params run_smoke=true
```

Pass = both iterations SUCCESS, each echoing its `session_id` and the nonce. Before a follow-up build, also read the `capability_probe` output: every check should be `ok` (and `deploy_permitted=yes`), otherwise `converge` sessions cannot work unattended. If the manifest's apps use `probes` or `min_traces`, or it has Genie spaces, `app_probe_check` must be `pass`; `skipped` means no app was running or no space exists yet, so re-run the smoke once they do. Probes always need `probe_auth`: Apps accept only OAuth tokens, so the job's own credential is redirected to sign-in.

### 5. Start the build

```bash
databricks bundle run build_waves --target dev
```

Or choose **Run now** on the build job in the Jobs UI. `branch` defaults to `build_branch`; override it with `--params branch=<branch>`. Each wave runs (`wN_sync` → `wN_synced`, in `git` / `hybrid` workflows) → `wN_sessions` → (`wN_find_incomplete` → `wN_has_incomplete` → `wN_continue`, per continuation pass) → `wN_integrate` → `wN_gate` → `wN_gate_check`, and the next wave starts only when `wN_gate_check` is true. Watch each `wN_gate` task. The run's result comes from `build_verdict`: FAILED when any wave gate or branch sync failed.

## When a wave fails

1. Read the `build_verdict` error (`BUILD_FAILED: ...` with each failed wave's first problems), the `wN_gate` output (`GATE_FAILED: wave N: ...` and the result JSON, also in `.build-status/<run_id>/wave_<N>_gate_result.json`), `.build-status/<run_id>/wave_<N>_gate.json` and, for convergence waves, `wave_<N>_runtime.json` (deployment id, states, error samples, missing markers, Genie space `freshness`).
2. Read the failing session's status file and summary in `docs/sessions/`. A session that hit the Genie Code step limit, is still `in_progress`, or wrote no status file is named in the gate problems with its conversation id and its `progress.next`: resume that conversation, then repair from `wN_integrate`. Such a session has usually already been re-run by the continuation passes; the problem then says `after continuation pass k` and names the latest conversation. A repair does not re-run continuation iterations that ended SUCCESS, so resume by hand.
3. Passing sessions are already committed. Failing sessions' code is left uncommitted.
4. Fix the cause (plan, manifest, or code), then repair the run (below).
5. `requests` in the gate file list changes a session needed outside its owned paths. Apply them before repairing. Requests with `to: "framework"` (and a `component`) are for the framework, not this build: they never fail a gate, and the build ledger collects them across runs (see [Build ledger](#build-ledger)).

Note: downstream waves show as **Excluded** (not failed). This is the correct cascade behavior — they never ran and consumed no compute. `build_verdict` still runs (Excluded dependencies count as done) and fails the run. Waves whose tasks are disabled in the job (for example waves finished in an earlier run) end **Disabled**; `build_verdict` ignores them like Excluded waves and lists them as skipped in its message. If every wave is disabled, the verdict is `BUILD_WARNING` (the run succeeds, but nothing was built or checked).

**Fixes outside every session's paths.** If you (or a planner session) fix something outside every session's `owned_paths` before repairing (manifest, shared config, a plan file), commit it to the build branch yourself first; otherwise the integrator correctly reports it as a stray and fails the wave again. If you commit it from another clone (or an external monitor pushes it), repair from `wN_sync` so the Git folder pulls it before the integrator pushes. Push only while no build run is active.

### Repairing a failed wave

Once `wN_gate_check` has evaluated to `false`, every later wave is Excluded. Re-running only `wN_gate` does **not** re-evaluate `wN_gate_check`, so the Excluded waves stay excluded and the run stays terminated. Always repair with dependents:

```python
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()
w.jobs.repair_run(
    run_id=<failed_run_id>,
    rerun_tasks=["wN_sessions", "wN_integrate", "wN_gate"],  # start of the failed wave
    rerun_dependent_tasks=True,  # re-runs wN_gate_check, every later wave and build_verdict
)
```

CLI equivalent: `databricks jobs repair-run <failed_run_id> --json '{"rerun_tasks": ["wN_sessions", "wN_integrate", "wN_gate"], "rerun_dependent_tasks": true}'`. If the run was already repaired once, also pass `latest_repair_id` (from `w.jobs.get_run(run_id, include_history=True).repair_history`). In the UI, choose **Repair run** and select the failed wave's tasks **and** everything after them, including each `wN_gate_check` and `build_verdict`. Jobs' default selection picks only the FAILED `build_verdict`, which would just repeat the verdict.

Which tasks to name in `rerun_tasks`:

| What failed | `rerun_tasks` |
|---|---|
| The branch sync, or a fix was pushed to the build branch from outside the `build_root` Git folder | `wN_sync` |
| `BLACKOUT` (the wave was due to start inside a blackout window or its margin) | `wN_sync`, after the time the message gives; not counted in the ledger's `budget.total` |
| A session that ended `fail`, `blocked` or `error`, timed out or crashed, and must run again (cause fixed) | `wN_sessions`, `wN_integrate`, `wN_gate`; `wN_sync` instead when the fix was pushed to the build branch. Instances without session jobs: see **Why not repair?** below |
| An owner decision: the owner set the session's status file to `pass`, no session runs again | `wN_integrate`, `wN_gate` |
| Only the integrator (sessions passed) | `wN_integrate`, `wN_gate` |
| Only the gate verdict (e.g. stray files committed by hand, runtime soak) | `wN_gate` |

Keep `rerun_dependent_tasks=True` in every case. Without it, nothing after the named tasks runs.

**Pass `job_parameters` on every repair.** A `repair_run` falls back to the job-level parameter defaults when `job_parameters` is omitted. The setup job writes these defaults from the manifest, but if the original run was started with custom parameters (e.g. a different branch), the repair would silently use the wrong values. Always pass `branch`, `build_root`, and `manifest_path`.

**Transient agent start-up errors** (`INTERNAL_ERROR: start_agent_run`) are retried automatically: Genie Code tasks get `max_retries` (default 2, one minute apart, override with manifest `task_retries`). If a task still fails after its retries, repair as above; don't start a fresh run. Note that `min_retry_interval` counts from the **start** of the failed attempt, so after a long failure the retry starts almost immediately (seen: 2 s after a 32-minute failure). A retry that fails at once with `PrincipalContext must contain an account ID for login RPC auth` is a platform error; repair later.

**Fresh runs.** If the build job was redeployed and re-patched since the failed run, Jobs refuses to repair it ("job structure has changed"). Start a new run with `only` set to the failed wave's task keys and everything after it, plus `build_verdict` (earlier waves show as skipped; without `build_verdict` in `only`, the run gets no verdict and a failed gate leaves it SUCCESS). Files left in the working tree by the earlier run (uncommitted summaries, code from failed sessions) are reported by the integrator as `carryover_files`, not strays, so they no longer fail the new run's first gate. Summary carryover is committed; code carryover is left for the session that owns it. The last wave fails on any carryover code nobody claimed, so a human decides what to do with it.

**Inherited files.** When the failed session itself reruns in the new run, it keeps its earlier changes and lists them in `files_changed`, even though none of this run's attempts touched them. The gate (`src/notebooks/session_status.py`) and the integrator credit such a file as **inherited** when the same session's status file from another run lists it and it is inside the session's `owned_paths` (and not its `exclude_paths`). For converge sessions, `files_changed` must equal the inherited files plus the union of the attempts' `files_changed`. Inherited files are committed with the session and recorded in the gate's `carryover_files` as `kind: "inherited"`.

**Session jobs make failed sessions repairable.** Each `for_each` iteration starts the session job (`build_waves_session`: the Genie Code `session` task, then `status_check`). `status_check` fails the iteration when the session's status file says `fail`, `error` or `blocked` (any `blocked_on`), so a repair re-runs exactly those sessions and keeps the passed ones, and evidence this run already produced stays fresh. In a repair, `status_check` re-runs the session through the session-only job first. The gate reads conversation ids through the session job run. `build_verdict` says which advice applies (`rerun_by`: `repair` or `fresh_run`).

**Why not repair? (instances without session jobs)** An instance set up before session jobs (or with `session_job_id` empty) runs the Genie Code task inline: a session that ends `blocked` or `fail` still finishes its iteration SUCCESS, so a repair re-runs nothing. Start a fresh run from that wave (above), or re-run setup from this framework version to get session jobs. A session that is waiting on external work it started should write `in_progress`, not `blocked`, so the continuation pass resumes it in the same run (runner skill, step 4).

A convergence wave can commit (its session passed) and still fail on `runtime_gate` (e.g. the app crashed during the soak). The commit is kept as progress. If the cause was external and is gone, repair from `wN_gate`. If the code must change, the converge session's iteration ended SUCCESS (it passed), so a repair from `wN_sessions` does not re-run it: start a fresh run from `wN_sync`, and the session starts from the committed code.

### Retarget after merge

After a feature branch is merged to main and deleted on the remote, the build job's `branch` parameter still points at the deleted branch. The integrator will fail with `branch not found on remote`. To retarget: create a new feature branch, update `branch` in `waves.json`, re-deploy with `--var build_branch=<new>`, re-run setup, and start a new run.

## Build ledger

A build often takes several runs: a first run, repairs, and fresh runs from a failed wave. `build_verdict` and every `w<wave>_gate` task rewrite one derived file for the whole build, `<build_root>/<status_dir>/build_ledger.json` (`src/notebooks/build_ledger.py`). It is recomputed each time from every run folder under the status directory and the Jobs API run history, so it never drifts. Ledger errors are warnings only: they never change a gate or the verdict.

| Field | Meaning |
|---|---|
| `verdict` | `BUILD_COMPLETE` when every runnable wave's latest gate result is `pass`, else `BUILD_INCOMPLETE` |
| `not_passed` | Each runnable wave whose latest gate result is not `pass`: its status (for example `fail`, `stale` when that result covers other sessions than the manifest wave, `not_run`) and last run |
| `waves`, `runs` | Per-wave history across runs, and each member run (`first` or `fresh`, start and end time, result). A run belongs to the build when its folder holds a gate or sync result for a runnable wave |
| `budget` | `fresh_runs` (runs after the first) + `repairs` (`REPAIR` entries in each run's repair history) = `total`, whoever started them. This is what a monitor's `max_repairs` counts |
| `sessions` | Every session's latest status file across the build: `status`, `blocking`, `blocked_on`, `progress_next`, `wait_id` and the run it came from |
| `uncommitted` | For waves not passed: files changed by sessions that did not pass, plus the latest gate's carryover and stray files |
| `requests` | `open`: requests other than framework ones in the latest status files of sessions in waves not passed; `framework`: `to: "framework"` requests from every run, deduplicated, with `first_run` and `count` (runs that raised it) |
| `monitor_journal` | Valid entries from `<plans_dir>/monitor.journal.json` in the build checkout (an external monitor's lessons and actions); evidence only, never approvals |
| `branch` | Build branch, last synced commit and last wave commit |
| `generated_by_run`, `generated_by_task`, `repair_id`, `generated_at`, `manifest`, `problems` | Where and when it was written, the manifest hash and runnable waves, and anything it could not read (including Jobs API errors: then runs are ordered by file time and repairs are not counted) |

The verdict prints two more lines from it, for example `BUILD_COMPLETE: 3 wave(s) passed across 2 run(s)` (or `BUILD_INCOMPLETE: waves 1 not passed (...)`) and `FRAMEWORK_REQUESTS: 1`. The ledger is only as fresh as its last write: a run started after `generated_by_run`, a status file newer than `generated_at`, or a cancelled run whose Genie Code sessions kept writing makes it stale. To refresh it, start a run with `only` = `["build_verdict"]` (it runs no session and is not counted in `budget`). Design and validation: `docs/plans/2026-12-19_build-ledger-handoff-plan.md`.

## External monitor (optional)

An agent outside the workspace (a coding agent, an operations agent) can watch build runs, report each wave, repair, and review the result, following `src/skills/genie-build-monitor/SKILL.md`. It works at a level you give it: 1 report, 2 repair, 3 fix and repair, 4 act for you (start the build, push small fixes and repair from `w<wave>_sync` without asking, within `max_repairs` and the skill's stop conditions). Setup publishes that skill to UC as `<skills_catalog>.<skills_schema>.genie_build_monitor`. Full requirements: `docs/plans/2026-11-03_devin-monitor-requirements.md`.

**Manual setup (once per monitor):**

1. Create a dedicated service principal for the monitor (not the deploy or `run_as` principal) with the **Workspace access** entitlement only.
2. Generate an OAuth secret for it with an expiry, scoped as the requirements doc describes, and give the agent `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID` and `DATABRICKS_CLIENT_SECRET`. To read the skill from UC instead of the repo, the secret also needs the `files` scope: the agent reads `/Skills/<skills_catalog>/<skills_schema>/genie_build_monitor/SKILL.md` (not `/Volumes/...`). The Unity Gateway skills preview must be on.
3. It needs `CAN_READ` on the Git folder that contains `build_root` (the bundle does not manage it). Setup grants it when `monitor_principal` is set (step 4, "What setup grants"); grant it by hand only when setup reports `failed`. Never more. Do not grant it the shared `/Workspace/.bundle` folder: a grant there covers every bundle deployed under it.
   * If the workspace uses IP access lists, allow the agent's egress address first (a `/32` when you know it); changes take a few minutes to apply.
   * Give the agent a Databricks CLI profile with `scopes = jobs,workspace` (plus `files` to read the UC skill): the CLI requests `all-apis` by default and a scoped secret is refused.
   * Levels 3-4: a fine-grained Git token on the project repo with **Contents: Read and write** (add Pull requests write only to post its review), ideally for the agent's own Git identity so its commits are not attributed to you. The monitor checks `git push --dry-run` before its first run or repair and reports the level actually in effect (a failed push check means level 2 until fixed).
   * Credentials are read when the agent's session starts. After you rotate the Git token or the OAuth secret, start a new monitor session with a hand-off brief and end the old one; a running session keeps the old credential.
4. Set the bundle variables in your vars file (or with `--var`): `monitor_principal` = its application (client) ID for a service principal, its user name for a user, or the group name for a group (every member then gets the grants; setup matches the group's own ACL entry, and for a service principal or user also the entries of groups it belongs to; use an **account** group: Unity Catalog does not know workspace-local groups, so the skill grants fail with "Could not find principal" while the job and Git folder grants still work, checked 2026-12-23), and `monitor_job_level` = `CAN_VIEW` (report, the default) or `CAN_MANAGE_RUN` (repair). `scripts/deploy_instance.py` refuses any other level. The same level applies to the build job and the setup job: `CAN_MANAGE_RUN` also lets a level 4 monitor run setup (job defaults only) to apply its own tier 3 grants; setup pulls the build branch first and drops any grant outside `authorization_policy.monitor_may_authorize`. Then deploy and run setup.

**Job grants (setup, not deploy):** the job YAML has no `permissions` blocks (since 2026-12-22: an entry with an empty `monitor_principal` made `bundle validate --strict` fail with CLI v1.33.0). When `monitor_principal` is set, setup grants it `monitor_job_level` on the build job and the setup job (so a level 4 monitor can run setup and read its output) and `CAN_VIEW` on the two session jobs, with a Permissions API PATCH that leaves the other entries alone. A level already held directly, through a group or inherited counts. The result is `monitor_grants.jobs` in the setup output (`granted`, `already_held`, or `failed` with the `databricks permissions update jobs <id> --json ...` command a job manager can run). Setup never lowers a level, and `jobs/reset` does not touch permissions. The smoke job gets no monitor grant. An instance deployed before this change loses the bundle-declared monitor entry on its next deploy; run setup after it (as always) to grant it again.

**What setup grants** when `monitor_principal` is set (`monitor_grants.py`): `USE CATALOG` on `skills_catalog`, `USE SCHEMA` on `skills_schema`, and `READ VOLUME` on the monitor skill only. That is the minimum to read one skill: UC Skills use the volume privileges, and `READ VOLUME` is granted on the skill, not the schema, so the other skills (and any volumes) in the schema stay private. Grants the principal already holds, directly or through a group, are skipped. Setup grants as its job's `run_as` identity, which needs `MANAGE` (or ownership) on the catalog, schema and skill; when a grant fails, setup prints the `databricks grants update ...` command for an owner and carries on.

Setup also grants `CAN_READ` on the **build Git folder** (backlog item 33): it walks up from `build_root` to the Git folder, keeps any read-or-higher level the principal already holds (directly, through a group, or inherited from a parent folder), else adds `CAN_READ` with a PATCH that leaves the other entries alone. The result is `monitor_grants.git_folder` in the setup output: `granted`, `already_held`, or `failed` with the `databricks permissions update repos <id> --json ...` command a manager of the folder can run. Without this grant the failure is quiet (`workspace get-status` works, `export` says the path doesn't exist), so the monitor checks it with an export of the manifest before it acts (monitor skill section 0 step 10). All monitor grants (UC, Git folder and jobs) are additive: after changing or clearing `monitor_principal`, or lowering `monitor_job_level`, revoke the old principal's UC grants and remove it from the Git folder's and the jobs' permissions by hand. Leave `monitor_principal` empty (the default) for no grants.

Genie Code prompt to wire it up:

> Read `[/Workspace/Users/you@example.com/genie-build-waves]/README.md`, section "External monitor (optional)", and `docs/plans/2026-11-03_devin-monitor-requirements.md`. The monitor's principal (service principal application ID, user name or group name) is `[principal]` (or: I have not created it yet; list the manual steps for me and stop). Add `monitor_principal` to my vars file `[vars file path]`, redeploy this instance with `scripts/deploy_instance.py`, run the setup job, and show me `monitor_grants` from the setup output. Also set `monitor_job_level` to `[CAN_VIEW | CAN_MANAGE_RUN]`, show me `monitor_grants.jobs` and the build job's permissions after setup, and show me `monitor_grants.git_folder` (setup grants `CAN_READ` on the Git folder that holds `build_root`; if it reports `failed`, show me the command it printed and stop). Do not edit `databricks.yml`.

**Between builds.** The same agent can make small owner-requested changes on the build branch while no run is active: Genie Code drafts the prompt (scope, files allowed, checks, expected branch HEAD), you review it, the agent pulls, checks the HEAD, commits and pushes fast-forward only, and Genie Code pulls, reviews the diff, validates with your credentials and deploys. Keep one writer at a time on the branch.

## Level 5 monitor (in-workspace, optional)

The bundle also deploys a monitor job, `<project>: Build Waves Monitor`, that watches the build from inside the workspace: a short `tick_check` notebook decides each tick whether anything changed, and only then a Genie Code task (the monitor agent, skill `genie_build_monitor`) reads the run, reports, and acts within its level through `monitor_act.py` (C14). It is off (level 0, schedule paused) until you start it. Design: `docs/design/level5-monitor/`; live checks: `docs/plans/2026-12-24_level5-spikes-runbook.md`.

**Start, check, answer, stop** (`scripts/monitor_ctl.py`, from any machine with the Databricks SDK; it reads and writes the monitor files through the Workspace API):

```bash
python scripts/monitor_ctl.py start  --monitor-job <id> --build-root <root> --manifest <manifest> --level 4 --max-repairs 2 [--no-tick]
python scripts/monitor_ctl.py status --monitor-job <id> --build-root <root> --manifest <manifest>
python scripts/monitor_ctl.py answer --monitor-job <id> --build-root <root> --manifest <manifest> --text "1"
python scripts/monitor_ctl.py stop   --monitor-job <id>
```

* `start` sets the level and `max_repairs`, unpauses the schedule, creates the journal (`<status_dir>/monitor/journal.json`) if there is none, and pushes a first tick. `--no-tick` skips the push: the next scheduled tick (or a Jobs UI start with `reason=owner`) starts it. `--observe` decides and records without ever starting the agent.
* Levels: 1 report, 2 repair, 3 fix and repair, 4 act for you (start the first run, repair from `w<wave>_sync` or `w<wave>_sessions`, fresh runs with `skip_passed_from_run`), all within `max_repairs` and the skill's stop conditions; 5 adds level 5 decision frames, shadow only (below).
* **Restart budget:** `max_repairs` counts repairs plus fresh runs; the build's first run is free. The budget lives in the journal: setting `journal.json` aside starts a fresh budget, as for a new build.

**Ticks.** `monitor_tick_cron` (Quartz, UTC; default `0 7/7 * * * ?`, minutes 7, 14, ..., 56) is the safety tick; the build also pushes a tick at run start, at each wave end and at the verdict. A tick with nothing new ends in about 20 s without starting the agent. After the final report the next tick pauses the schedule. Do not add triggers to the monitor job by hand: a second trigger turns the job into the multi-trigger form and every later deploy of it fails; change `monitor_tick_cron` instead.

**The project's Genie One thread.** Every report and escalation goes to one Genie One conversation per project. On the first post the monitor creates it and writes its id into your vars file as `genie_one_conversation_id` (deploy with `scripts/deploy_instance.py`, which passes the vars file's path as `vars_file`); later deploys reuse it. Rename and pin it in Genie One (API conversations show under the "Genie API" source filter). If you delete it, the next post creates a new one and updates the vars file. Genie One answers each post with "ACK" only.

**Answering an escalation.** An escalation lists numbered options, each with its effect, and fails the tick so you also get the job's failure email. Reply in the thread with the option number (add a sentence if you changed something outside Git, such as a gitignored file, a setting or a grant), or use `monitor_ctl.py answer`. The next tick reads the answer and acts on exactly that option.

**Level 5 (shadow only).** With `authorization_policy.monitor_policy` in the manifest (schema: `docs/design/level5-monitor/L300-01_monitor-policy-schema.md`) and `monitor_ctl.py start --level 5`, the monitor runs the level 5 decision pipeline before each escalation a listed kind covers (restart point after a fix, an owner stop a wave precondition checks, an artifact identical to its source). The pipeline checks protected resources, blackouts, the kind's per-build limit and the kind's own rules, asks `ai_decide` to classify the stop (recorded only), and writes a decision frame (`<status_dir>/monitor/frames/`). In this version no frame is acted on: the escalation recommends the frame's choice and shows a "Level 5 (shadow)" block, your answer decides, and the match between the two is recorded in `<status_dir>/monitor/labelled.jsonl` (`monitor_ctl.py export-labelled` prints it; export it before deleting the build root). `start --level 5` is refused without a valid policy; a kind set to `live` runs as shadow with a warning. Without a frame a level 5 monitor acts as level 4.

**Deploys and repairs.**
* Every deploy sets the monitor schedule back to PAUSED: run `monitor_ctl.py start` again afterwards.
* Never redeploy between a build run and its repair, even for notebook-only changes: Jobs refuses to repair a run whose job's tasks were replaced ("job structure has changed"). The monitor then falls back to a fresh run that reuses the passed sessions, which costs a restart.
* Genie Code start-up failures (every attempt fails after about 55 s with no conversation) are classified `BUILD_PAUSED_PLATFORM`. The monitor reports them and repairs only after a later tick sees a smoke run or another task start normally.

## Changing a build

* **Skill or prompt change**: Edit the `SKILL.md` in this repo, then re-run the setup job (it republishes the skills). On `dev`, deployments are source-linked, so setup reads `src/skills` straight from this repo. On other targets, setup reads the deployed copy, so run `bundle deploy` first.
* **Next build in the same manifest**: mark the finished build's waves `"archived": true`, append the new `<build>-<n>` waves, then re-run the setup job.
* **Wave or session change**: Edit `waves.json` in your project, then re-run the setup job. The setup notebook reads the manifest from `manifest_path` and regenerates the full task graph; no deploy is needed unless you change bundle variables.
* Never edit the build jobs in the UI; deploy and setup overwrite them.

## Workflow modes

| Mode | Sessions write to | Integrator commits | Use for |
|---|---|---|---|
| `git` (default) | Files in a Git folder | Yes, by explicit path | Code builds, app development |
| `workspace` | Notebooks, tables, dashboards, UC objects | No Git | Data engineering, ML, migrations, infra |
| `hybrid` | Mix of file edits and workspace operations | Commits file edits only | Projects combining code + execution |

Sessions also have **modes** (`edit`, `execute`, `configure`, `converge`) that control what they're allowed to do. See [docs/manifest-schema.md](docs/manifest-schema.md) for details.

## Key design decisions

* **Ownership boundaries prevent conflicts** — `owned_paths` (for file work) and `owned_assets` (for resource work) don't overlap within a wave.
* **Git guardrails are conditional** — Only active in `git`/`hybrid` mode. `workspace` mode has no Git requirements at all.
* **Sessions are Git read-only** — In `git`/`hybrid` mode, only the integrator commits, by explicit path, to a feature branch.
* **Placeholder workaround** — `genie_task` isn't in the bundle CLI schema; notebook placeholders get swapped via `jobs/reset`.
* **Dynamic task graph** — The setup notebook generates the wave task structure from the manifest, so different projects with different wave counts work without YAML changes. Jobs calls use API 2.2 and read every page, so graphs with more than 100 tasks work.
* **Repair-friendly** — `run_if: ALL_DONE` on integrator/gate means failures get reported. Repair re-runs from the failed wave (with dependents); passing earlier waves are not re-run.
* **Zero-compute cascade** — If/else gate checks use the Excluded propagation rule: when a gate fails, all downstream wave tasks are Excluded instantly (no wasted Genie Code compute).
* **Build jobs run as the automation owner** — A Genie Code task starts only when the job's `run_as` identity has *Can run* on its automation, and automations cannot be shared (Genie Code docs; no Permissions API object type). Setup creates the automations as the identity that runs setup, so the build, smoke and session jobs' `run_as` must be that same identity (the session job and the session re-run job hold the Genie Code runner since item 7). A job whose `run_as` differs fails before the session starts ("The job's run-as identity doesn't have Can run permission on this Genie Code task"). A service principal works when it owns the automations. For a service principal build, set the `run_as` of all five jobs (setup, build, smoke, session, session re-run) to that principal; setup then creates the automations as it. Tested end to end 2026-12-20 (setup, smoke and a one-wave build all running as a service principal; backlog item 34), before the session jobs existed; the session jobs follow the same variable since item 43, not yet re-tested as a service principal. The bundle variable `run_as` sets all five jobs' run identity (default: the deploying user). It is a complex variable, which `--var` cannot set: put `"run_as": {"service_principal_name": "<application ID>"}` in the `deploy_instance.py` vars file (the script writes it to `.databricks/bundle/<target>/variable-overrides.json` and checks it names exactly one identity), or set it in a target's `variables`. The deployer needs the Service Principal User role on the principal. The principal also needs Can Manage on every job of the instance (setup resets them, and running as a principal gives it no rights on the job): `deploy_instance.py` adds that grant after deploy; with a plain `bundle deploy`, add it by hand. A target-level `run_as` does not reach these jobs; `prod` sets the variable instead.
* **Skills load through the Skills MCP server** — Automation prompts load the published skill with the Skills MCP `load_skill` call, then the Files API copy under `/Skills/...`, then the workspace copy (`skill_prompt.py`). Genie Code's own skill loading only sees skills the run-as identity enabled in Customizations > Skills, and published skills start Disabled, so no skill needs enabling. Runner status files record the source as a `skill_source` check.

## Guardrails

* In `git`/`hybrid` mode: sessions never run Git write commands; only the integrator commits.
* `main`/`master` are refused as branch targets.
* `edit` sessions touch only their `owned_paths`; `execute`/`configure` sessions touch only their `owned_assets`.
* Deploys only where `allow_deploy: true` or in `converge` sessions, only to their declared targets, and only one deploying session per wave.
* `converge` sessions must fix causes, not hide them; any suppression (test skip, compile exclude, `@ts-ignore`, swallowed errors) must be listed in the status file and is surfaced in the gate output.
* Never put the build-waves job in the bundle a `converge` session deploys — the deploy would reset the running build job.
* Notebook/SQL execution only where `allow_execute: true` (default for `execute`/`configure` sessions).
* `.build-status/` is never committed.
* Resources listed in `protected_resources` are never changed, and no wave starts inside a `blackout_windows` entry (next section).

## Protected resources and blackout windows

Owner constraints that hold for the whole build go in the manifest, not in plan text (P6; field rules in [docs/manifest-schema.md](docs/manifest-schema.md), section "Protected Resources and Blackout Windows").

* **`protected_resources`**: `[{"type", "name_pattern", "reason"}]` for UC objects, volume paths, clean rooms, jobs, pipelines, apps, workspace paths and serving endpoints. Setup refuses an approval that names one, warns when a runnable wave owns a protected path or targets a protected job, app, pipeline or table, and drops a monitor grant on one. Every session's prompt lists them: a session that needs to change one stops `blocked` with a request to the owner (`why: "protected: <reason>"`) and does not make the change. The gate fails the wave if a session reports changing one anyway (`protected_resources: {entries, hits}` in the gate result, `protected_hits` in the build ledger).
* **`blackout_windows`**: `[{"start", "end", "tz", "reason"}]` in local time with an IANA zone (DST handled), plus `blackout_margin_minutes` (default 30) before each window. Inside a window or its margin, `w<wave>_sync` pulls nothing and writes `SYNC_FAILED: ... BLACKOUT: <reason> until <time> (<tz>); repair from w<wave>_sync after it`, so the wave starts no session; the sync task itself ends SUCCESS and the wave's sync condition stops the wave. `build_verdict` marks the wave `blackout: true`, `rerun_by: repair`. Repair from `wN_sync` after the window; the event is kept in `wave_<N>_blackouts.json`, and that repair is shown as `budget.blackout_repairs`, not counted in `budget.total`. A monitor acts on nothing during a window (monitor skill guardrail 11).

To move or end a window early, edit `waves.json` **in the `build_root` Git folder itself** (commit and push from there while no run is active), then repair from `wN_sync`. The sync checks the window in the folder's copy of the manifest *before* it pulls, and pulls nothing during a blackout, so a window edit pushed from another clone is not seen until the old window ends. Checked end to end on a scratch instance on 2026-12-22 (plan `docs/plans/2026-12-22_protected-resources-and-monitor-read-plan.md`, phase 7).

## Manifest reference

See [docs/manifest-schema.md](docs/manifest-schema.md) for the complete `waves.json` schema.
