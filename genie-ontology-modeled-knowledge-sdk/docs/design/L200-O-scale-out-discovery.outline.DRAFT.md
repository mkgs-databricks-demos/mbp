# L200-O — Scale-out Discovery and Ontology Snippets (OUTLINE, DRAFT)

Matthew Giglia | Field Engineering
Version: 0.1-outline (DRAFT) | Date: 2026-12-31 | Status: outline for the small-builds review gate; full L200 after owner approval

**Parent:** [L100 v0.3 outline](L100-v0.3-outline.DRAFT.md) (current: [L100 v0.2](L100-genie-ontology-modeled-knowledge-sdk.md))
**Build:** 3b | **Size:** S-M | **Branch / PR:** one branch and one PR to `main` for this build
**Research:** [scale-out limits](../research/2026-12-31_scale-out-discovery-limits.md), [Unity Ontology MCP](../research/2026-12-31_unity-ontology-mcp-snippets.md)

## 1. Overview

* Discovery that fits large use cases: session 01 shards the in-scope assets, fixed EDA and context slots run in parallel, wave 1b merges, wave 1c retrieves existing Unity Ontology knowledge.
* Diagrams [08](../diagrams/mermaid/08_scale_out_discovery_waves.md) and [12](../diagrams/mermaid/12_ontology_snippet_step_sequence.md).

## 2. Dependencies

* None (runs alongside build 3)
* Spikes 3b-S1..S9 before implementation
* Uses the framework's per-wave `timeout_minutes` and `concurrency` (on main)

## 3. Design (outline)

* Session 01: counts in-scope assets after the scope filter, writes `docs/inputs/shards/eda_shards.json` (~30 assets each; above shard_size x max_concurrent_sessions the size becomes ceil(N / max_concurrent_sessions)), and `context_shards.json` (per file)
* Wave 1: 20 fixed EDA slots `04-01`..`04-20` and 20 context slots `03-01`..`03-20` at concurrency 20; each slot profiles only its shard; empty slot ends pass `not triggered: no shard assigned`
* Slot outputs: per-table profiles under `docs/data_profiles/shards/<slot>/`, a shard-local join table and a key signature index for cross-shard candidates; context docs under `docs/context/slots/<slot>/`
* Wave 1b: `04m` verifies cross-shard joins and writes `data_model_summary.md` (unchanged contract: six-column join table, `verified_cardinality`); `03m` writes `00_source_inventory.md` and dedupes glossary candidates
* Wave 1c: `04o` ontology snippet step writes `docs/context/ontology_snippets.md` (verified candidate paths for wave 2 synthesis and wave 4 Pages and wikis); read-only; not triggered on CMK or when the MCP is unavailable
* Settings in `sdk_config.json`: `discovery.shard_size` 30, `discovery.max_concurrent_sessions` 20, `discovery.context_max_files` 50, `ontology_snippets.mode`; schema and validation in `config.py`
* Gates check every shard: one profile per assigned asset, every slot status final, shard plan totals equal the inputs report
* Per-wave `timeout_minutes`: wave 1 120, wave 1b 120, wave 1c 60 (spike-adjusted); continuation passes 2
* Helper `eda_profiles(project_dir)` so downstream sessions find profiles in shard folders; skills `ontology-deep-eda` and `ontology-context-extraction` gain a shard mode

## 4. Requests and observations closed

* Field finding: single deep-EDA session timed out on 10-13 schema use cases
* Context extraction budget (50 files) becomes a setting

## 5. Non-functional requirements

* A 600-asset use case completes wave 1 within the wave timeout plus continuation passes (spike-sized)
* Warehouse load about one statement per slot; sizing rule documented
* Job task count stays far below 1,000 (about +24 tasks)

## 6. Testing

* Unit: shard rule (N = 0, 1, 30, 599, 600, 601, 5,000), slot rendering, gate checks per shard
* Run kit: scaffold renders slots from settings; owned paths disjoint across slots
* Integration: TPC-H with shard_size 3 forces several shards and cross-shard joins; snippet step on a workspace with dashboards

## 7. Deployment and release

* Released with the build-3b version (0.3.0 proposed, new run kit waves); re-scaffold needed for existing projects

## 8. Planned L300s

* [L300-O1](L300-O1-shard-plan-and-discovery-settings.outline.DRAFT.md) shard plan and settings schema
* [L300-O2](L300-O2-ontology-snippet-step.outline.DRAFT.md) ontology snippet step

## Open questions

1. Slot count follows `max_concurrent_sessions` exactly (re-scaffold to change), or fixed 20 with the setting only lowering concurrency?
2. Context slots in wave 1 (one concurrency pool) or their own wave?
3. Snippet step as wave 1c or folded into 04m?
4. Release as 0.3.0 (new waves) or 0.2.x?
