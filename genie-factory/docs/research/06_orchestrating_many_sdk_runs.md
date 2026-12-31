# Research 06 — Orchestrating Many SDK Runs

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: Phase 1 research (pre-review gate)

**Track:** 2 (launch contract), 4 (upkeep)
**Question:** How does Factory run the GOMK SDK for many approved domains, in parallel where safe, within platform limits and a known cost?

## How one SDK run works today (from the repo)

* One SDK **project per domain**, scaffolded by `scaffold_project` / `gos-scaffold` into a Git folder on a feature branch (never `main`), with `sdk_config.json` validated by `validate_config` and `check_access`.
* Two project bundles (metric views, Genie Agents) named after the project; a project name must be **unique on the bundle target**, or two projects share deployment state and can delete each other's resources (run kit README).
* One **genie-build-waves instance per project**: own `instance_suffix`, own dedicated `build_root` Git folder, deployed with `scripts/deploy_instance.py` from the **web terminal** (the CLI can refuse to run on serverless notebooks and Genie Code serverless sessions), then the setup job, then the build job. The build job is a Lakeflow Job of Genie Code tasks in `for_each` sessions with integrators and deterministic gates (genie-build-waves README on GitHub `main`).
* Owner steps that stay human: writing `variable-overrides.json`, committing the scaffold (wave 0 fails while scaffold files are untracked), choosing preview modes, accepting tuning asymptotes, merging the PR.
* Page titles are unique per Discover domain: one Pages domain per project, or qualified entity names.

## Platform limits

| Limit | Value | Source |
|---|---|---|
| Tasks per job | 1,000 | [Lakeflow Jobs](https://learn.microsoft.com/en-us/azure/databricks/jobs/index/) |
| Concurrent task runs per workspace | 2,000 (429 when exceeded) | same |
| Jobs created per hour | 10,000 | same |
| Saved jobs per workspace | 12,000 | same |
| `for_each` inputs | 5,000 characters inline, 48 KB via task values, 10,000 characters via job parameters; use a lookup table for larger inputs | [For each task](https://learn.microsoft.com/en-us/azure/databricks/jobs/tasks/for-each/), [lookup example](https://learn.microsoft.com/en-us/azure/databricks/jobs/tasks/for-each-lookup-example/) |
| Max concurrent runs of one job | default 1 | [Configure jobs](https://learn.microsoft.com/en-us/azure/databricks/jobs/configure-job/) |
| genie-build-waves | setup fails when a build job would exceed 1,000 tasks; each wave adds about 9 tasks with branch sync and one continuation pass | manifest schema |

## Options

| Option | Shape | Pros | Cons |
|---|---|---|---|
| A. Per-domain instances, owner launches each | Factory prepares N projects; owner deploys and starts each | Works today; matches SDK safety rules | Manual; slow for 20 domains |
| B. Factory launcher job | One Factory job: `prepare` (render configs, scaffold, validate) as `for_each` over domain keys from the approved manifest; human gate; `launch` `for_each` over per-domain build jobs (run-job tasks) with bounded concurrency | Deterministic, auditable, parallel within a budget; inputs are keys into a manifest file (lookup pattern) | Instance deploy needs the CLI outside serverless; run-job task with per-iteration job id needs a spike (S4) |
| C. One mega-manifest | All domains as waves in one build | One job | Breaks the 1,000-task limit quickly; couples unrelated domains; violates one-project-per-domain |

**Recommendation:** B, delivered in two steps: B1 automates `prepare` and reporting while deploy and start stay owner actions (option A ergonomics, Factory bookkeeping); B2 automates `launch` once spike S4 proves instance deploy from a job identity and per-iteration run-job.

## Concurrency and cost

* Start with **2-3 concurrent domain runs**, raise after measuring Genie Code task throughput and rate limits (unknown; S4).
* Warehouses: one shared serverless warehouse per environment with a cap, or one per wave of domains; registration and benchmarks are the heavy SQL stages.
* Cost attribution: tag Factory jobs and SDK build jobs with `factory_run_id`, `domain_name` and `snapshot_id`; read `system.billing.usage` by tag for a per-domain cost line in the run report.
* Benchmark evaluation runs and tuning iterations dominate wall time; the SDK asymptote rule caps iterations.

## Demand signal

A health plan that completed its first SDK run asked for about 19 more use cases. At one domain per use case and 2-3 concurrent runs, the queue is roughly 7-10 launch rounds, so preparation, review and reporting must be batched to keep owners from becoming the bottleneck.
