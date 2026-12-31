# Scale-out Discovery: Platform Limits for Build 3b

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: research for build 3b (scale-out discovery); spike items open

## Why this research

A field run on a large CPG supply-chain use case (10-13 source schemas) timed out in the single deep-EDA session (run kit session 04, wave 1). One Genie Code session profiles every table in table order and verifies every join, so the session's step budget and task timeout cap the size of a use case. Build 3b splits discovery into fixed parallel slots. Before designing the slots we need the limits that bound them: Genie Code sessions per run-as identity, SQL warehouse concurrency, Lakeflow Jobs task limits, continuation passes and automation counts.

## Summary

| Limit | Value | Source | Impact on 3b |
|---|---|---|---|
| Tasks per job | 1,000 | Lakeflow Jobs limits (public docs) | Not binding. Slots run inside one `for_each` task per wave, so 20 slots add no tasks. The run kit is about 225 tasks today; 3b adds about 24-36 |
| Tasks per wave (genie-build-waves) | 6 + 3 per continuation pass (4 base + 2 Branch Sync in `hybrid`) | `genie-build-waves/docs/manifest-schema.md` | 9 / 12 / 15 tasks per wave with 1 / 2 / 3 passes |
| Concurrent task runs per workspace | 2,000 | Lakeflow Jobs limits | Not binding for one build; matters only when many builds run at once (Genie Factory) |
| Saved jobs per workspace / job creates per hour | 12,000 / 10,000 | Lakeflow Jobs limits | Not binding |
| Session job concurrency (Level 5 framework) | `max_concurrent_runs` = largest wave `concurrency` (floor 20) | framework session-job design and tests | A 20-slot wave fits the default; a larger setting raises the session job's cap at setup |
| Genie Code task definition | Jobs UI only; auto-approval always on | Genie Code task for jobs (public docs) | Slots must be rendered into the manifest at scaffold time; setup creates the tasks. No run-time slot creation |
| Genie automation creates | 200 per workspace (create calls beyond it return HTTP 429 with Retry-After) | comment in the framework setup notebook (observed, not in public docs) | Setup only. Verify the meaning (automations vs. tasks) in the spike |
| Genie Code concurrent sessions per run-as identity | **Not documented** | none found | **Spike 3b-S1**: run a 20-slot no-op wave as the build identity and record throttling |
| Genie Code usage | Free monthly allowance plus paid usage; budgets can block paid usage | Genie consumption guide, budgets FAQ | 20 parallel sessions spend the allowance faster. Pre-flight (build 5) reads the budget state |
| SQL warehouse queue | max 1,000 queued queries; classic/pro: about 1 cluster per 10 concurrent queries; autoscale adds clusters by estimated queue time | SQL warehouse sizing, scaling and queuing behavior | 20 profilers issue about 20 concurrent statements: set max clusters >= 2-3 (pro) or rely on serverless autoscale. Pre-flight warns when max clusters is 1 |
| Session timeout | wave `timeout_minutes`, default 60 for `edit` sessions | manifest-schema.md | Per-wave timeouts sized to one shard (see Sizing) |
| Continuation passes | 0-3 per wave, default 1; only non-final statuses re-run | manifest-schema.md | A slot that runs out of steps resumes from `progress.next`; record progress per table |

## Findings

### 1. Manifests cannot add sessions at run time

The session list of each wave is rendered into the job's `for_each` inputs at setup. A session cannot create new sessions, and Genie Code tasks cannot be defined through bundles or the Jobs API (UI only, per the public docs; the framework creates them through its setup notebook). So the number of discovery sessions must be fixed before the run. Build 3b renders a fixed number of slots (`04-01` .. `04-NN`) at scaffold time from the `max_concurrent_sessions` setting; session 01 decides at run time how many of them have work. An empty slot ends `pass` with detail `not triggered: no shard assigned`, the pattern build 2 already uses for required checks.

> **Superseded by review decisions R1, R2 and D18 (2026-12-31):** discovery runs as framework **fan-out sessions**: a sub-job sized at run time from the shard plan, with shard session ids `04.sNN` (context `03.sNN`). No fixed slots are rendered at scaffold. See `../design/small-builds-review-decisions.md`.

### 2. Task budget is not the constraint

Per genie-build-waves, each wave costs 4 tasks (sessions `for_each`, integrate, gate, gate check) plus 3 per continuation pass plus 2 for Branch Sync in `hybrid` workflows. The run kit's 18 waves with their current pass settings come to about 225 tasks. Adding waves `1b` (merges) and `1c` (ontology snippets) with 2 passes each adds 24 tasks; a separate wave for agent composition (build 7) adds 12. The total stays under 300, well below 1,000. The slots themselves are `for_each` iterations, not tasks.

### 3. Warehouse concurrency is the practical ceiling

Each EDA slot runs one statement at a time, so 20 slots put about 20 statements on the warehouse, more during cardinality checks on large facts. Public guidance for classic and pro warehouses is one cluster per 10 concurrent queries; serverless autoscales on queue time, and a query waiting 5 minutes triggers a scale-up. Build 3b therefore:

* documents a warehouse sizing rule in the usage guide (max clusters >= ceil(max_concurrent_sessions / 10));
* lets build 5's pre-flight read the warehouse's `max_num_clusters` and warn;
* keeps the EDA skill's bounded queries and sampling rules (tables over 10M rows sample at 1%; exact grain checks only on keys).

### 4. Genie Code per-identity concurrency is unknown

No public document gives a limit on concurrent Genie Code chats or job tasks per identity. Every session in a build runs as the build's run-as identity, so 20 slots mean 20 concurrent agent runs for one identity. The framework already retries `INTERNAL_ERROR: start_agent_run` (`task_retries`, default 2). **Spike 3b-S1** (before building 3b): a throwaway manifest with one wave of 20 no-op sessions at concurrency 20, run as the intended build identity; record start latency, 429 or start errors, retries used and Genie usage consumed. Outcome sets the default `max_concurrent_sessions` (20 if clean, else the highest clean value).

### 5. Sizing a shard

Field evidence: one session handled the TPC-H (8 tables) and bakehouse (4 tables) examples well inside 60 minutes, and timed out on 10-13 schemas (hundreds of tables). A per-table profile is 9 checklist items plus join candidates. Working assumption, to confirm in spike 3b-S2 on a 30-table schema: about 2-3 minutes per table for profiling, so a 30-asset shard needs 60-90 minutes plus continuation. Proposal: wave 1 `timeout_minutes` = 120 and 2 continuation passes; merges (wave 1b) 120 minutes; snippets (wave 1c) 60 minutes.

### 6. Shard rule

* `N` = in-scope assets after the scope filter (tables, views, materialized views, streaming tables, metric views; external and foreign tables included; system schemas excluded).
* `shard_size` (default 30) and `max_concurrent_sessions` (default 20) are `sdk_config.json` settings.
* If `N <= shard_size * max_concurrent_sessions`: `shards = ceil(N / shard_size)`, each at most `shard_size` assets.
* Else: `shards = max_concurrent_sessions`, `size = ceil(N / max_concurrent_sessions)` (the 600-asset default threshold).
* Assets keep schema locality: sort by catalog, schema, then name, and fill shards in order so most joins stay inside one shard; the merge session verifies the cross-shard joins.

### 7. Supplemental context extraction per file

The context skill budgets 50 files per run and 20 pages per PDF. Per-file slots (`03-01` .. `03-NN`) take `ceil(F / max_concurrent_sessions)` files each. A merge session (`03m`) writes `docs/context/00_source_inventory.md` and resolves duplicate glossary candidates. The 50-file budget becomes a setting (`context_max_files`, default 50) because large intakes exceed it.

## Spike plan (run before build 3b implementation)

| # | Question | Method | Pass rule |
|---|---|---|---|
| 3b-S1 | Concurrent Genie Code sessions per identity | 20 no-op sessions at concurrency 20, build identity | No start error after retries; record the highest clean concurrency |
| 3b-S2 | Minutes per profiled table | One 30-table shard on a public sample catalog | Session ends `pass` within 120 minutes, progress recorded per table |
| 3b-S3 | Warehouse behaviour at 20 profilers | Same run, query history for queue time | Peak queued queries recorded; sizing rule confirmed |
| 3b-S4 | Session id format | Setup on a manifest with ids `04.s01`, `04.s02` and `04m` (fan-out shard ids per review decision R1) | Setup accepts the ids and task keys render |
| 3b-S5 | Automation count | Count Genie automations after setup of an instance with 20-slot waves | Count recorded against the 200 figure |

## Open questions

1. Should the slot count follow `max_concurrent_sessions` exactly (re-scaffold to change it), or stay fixed at 20 with the setting only lowering concurrency?
2. Do context slots run in wave 1 with the EDA slots (one concurrency pool) or in their own wave?
3. Should deep EDA skip views whose definition only renames another in-scope table (see build 5 dedupe)?

## Sources

* Lakeflow Jobs limits: https://learn.microsoft.com/en-us/azure/databricks/jobs/index/
* Genie Code task for jobs: https://learn.microsoft.com/en-us/azure/databricks/jobs/tasks/genie-code/
* SQL warehouse sizing, scaling and queuing: https://learn.microsoft.com/en-us/azure/databricks/compute/sql-warehouse/warehouse-behavior/
* Genie consumption guide: https://learn.microsoft.com/en-us/azure/databricks/genie/consumption-guide/
* genie-build-waves manifest schema: `genie-build-waves/docs/manifest-schema.md` (repository main)
