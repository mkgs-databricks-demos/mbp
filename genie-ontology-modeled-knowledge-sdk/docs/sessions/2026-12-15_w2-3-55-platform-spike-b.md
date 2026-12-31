# Session 55 (wave 2-3): Platform Checks Spike, Part B (B17)

Build run `1052560486948722`, branch `mg-genie-ontology-build-2-plan`, mode `edit` (allow_execute, allow_deploy). Plan: [build-2/55](../plans/build-2/55_platform_spike_b.md). Results: [platform-pattern-checks.md C21-C24 and the B17 go / no-go table](../research/platform-pattern-checks.md#build-2-b17-part-b-checks).

## Inputs

* Owner prerequisite P2-3: `.local/build-2.json` has `subagent_probe: unavailable` (sub-agents preview off), so the sub-agent questions are recorded as not checked and B32 `apply` stays blocked (plan context).
* Object ids from the session 48 summary: parent space `01f1f87d9297134b9cb6ac40df1f73b7`, SDK schema `hls_fde_dev.dev_matthew_giglia_ontology_sdk`, warehouse `24087b85239cacac`.

## What was done

1. **Task 1 (C21):** `GET /api/2.0/genie/spaces/<parent>?include_serialized_space=true` and `GET /api/2.0/genie/agents/<parent>`: both 200. Spaces API: `serialized_space` version 2 with `config.sample_questions` and `data_sources.tables` only. Agents API: `definition.config` and `definition.resources.tables`, same etag (weak) and `update_time` (2026-12-15T11:49:45.169Z). No sub-agent key, but nothing was attached; write-back not tried.
2. **Task 2 (C22):** `bundle deploy -t dev` from `spikes/b17` with the same `--var` flags as session 48: 0 created, 0 changed, 0 deleted, 4 unchanged. Parent etag and `update_time` unchanged after the deploy. Survival of a UI-attached sub-agent not testable.
3. **Task 3 (C23):** Agent-mode routing questions not run (no sub-agent attached).
4. **Task 4:** C21-C24 rows and a "B17 go / no-go" table (19 feature rows + 5 acceptance-criterion rows, each with an evidence id or a not-checked reason). `MAX_DATA_SOURCES` verdict: **50** (C18).
5. **Task 5:** Status lines in `aibi-dashboards.md`, `genie-sub-agents.md`, `metric-view-joins-and-relationships.md`, `uc-wikis-and-pages.md` now read "partly verified by B17" with what is left.
6. **Task 6 (C24):** Dropped `scratch_b17_limit_01` .. `_51` (51 metric views, created by session 48 in this build run, explicitly approved by the owner authorization for this session). `information_schema.tables` now shows only `scratch_b17_orders` and `scratch_b17_lineitem` under `scratch_b17%`. The deployed `scratch_b17_limit` agent now references dropped views until the owner destroys the scratch bundle (`spikes/b17/README.md`).

## Decisions and notes

* Guardrail tension: the runner skill forbids dropping objects this session did not create, while the owner authorization line explicitly approves dropping these 51 views (plan 55 task 6). I followed the explicit, object-specific owner approval and limited the DDL to exactly the 51 named views. Owner may want the framework to state which rule wins for named same-build scratch objects.
* C22 nuance: an unchanged agent file is not rewritten on deploy, so the real risk for B32 is a redeploy after the router file changes; recorded as "assume it drops sub-agents" until verified.

## Not checked (with reason)

* Sub-agent key / write-back, redeploy survival, routing and the 20-run cap: sub-agents preview unavailable.
* Carried from part A: disabled-preview responses, Pages publish error, minimum dashboard grants, BI import (see go / no-go table).

## Checks run

| Check | Result |
|---|---|
| `bundle validate --strict -t dev` (spikes/b17) | pass |
| `bundle deploy -t dev` (spikes/b17) | pass (0 changes, 4 unchanged) |
| Go / no-go table: every row has 4 columns and an evidence id or not-checked reason | pass (24 data rows) |
| Leak grep (host, space/domain ids, catalog/schema, warehouse id, home path) over the 5 changed docs | pass, no matches |
| Scratch limit views remaining after drop | 0 (2 part-A views remain) |

## Files modified

* `docs/research/platform-pattern-checks.md`, `aibi-dashboards.md`, `genie-sub-agents.md`, `metric-view-joins-and-relationships.md`, `uc-wikis-and-pages.md`

## Assets changed

* Dropped 51 metric views `<sdk_schema>.scratch_b17_limit_01..51`.
* Bundle `gos-b17-spike` (dev) redeployed, no changes. Resolved ids unchanged from session 48.

## Requests

* Owner: destroy the scratch bundle and drop `scratch_b17_orders` / `scratch_b17_lineitem` per `spikes/b17/README.md` when B17 results are accepted.
* Owner: decide D5 (dev deploy publishes, C16), carried from session 48.
* B32 sessions: `MAX_DATA_SOURCES` = 50; keep `apply` falling back to `suggest`; routers need at least one data source (C19); re-run the attach checklist after any redeploy that changes a router file (C22).
