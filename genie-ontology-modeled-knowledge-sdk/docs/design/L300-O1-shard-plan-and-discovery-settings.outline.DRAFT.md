# L300-O1 — Shard Plan and Discovery Settings (OUTLINE, DRAFT)

Matthew Giglia | Field Engineering
Version: 0.1-outline (DRAFT) | Date: 2026-12-31 | Status: planned L300 under [L200-O](L200-O-scale-out-discovery.outline.DRAFT.md); written after owner approval and spikes 3b-S1..S5

## 1. Settings schema (`sdk_config.schema.json` additions)

* `discovery` object: `shard_size` (int, 5-200, default 30), `max_concurrent_sessions` (int, 1-50, default 20), `context_max_files` (int, default 50), `timeout_minutes` overrides per discovery wave (optional).
* `ontology_snippets` object: `mode` (`off` | `suggest`, default `suggest`), `max_questions` (default 40), `max_asset_reads` (default 25).
* Validation rules in `config.validate_config`; warnings when `max_concurrent_sessions` exceeds the verified concurrency (spike 3b-S1) or the warehouse sizing rule.

## 2. Shard rule (function `scaffold`/`config` helper `plan_shards(assets, shard_size, max_sessions)`)

* Ordering: catalog, schema, name. Deterministic output for the same inputs.
* `N <= shard_size * max_sessions`: shards of at most `shard_size`; else `max_sessions` shards of `ceil(N / max_sessions)`.
* Edge cases: N = 0 (all slots not triggered; wave 0 gate already fails on no tables), single huge schema, views counted as assets.

## 3. Shard plan file format

* `docs/inputs/shards/eda_shards.json`: `{version, created_at, shard_size, max_sessions, n_assets, shards: [{slot: "04-01", assets: [...]}]}`.
* `docs/inputs/shards/context_shards.json`: same with `files`.
* Owned by session 01; read-only for every other session.

## 4. Slot rendering at scaffold time

* `scaffold_project` renders `04-01`..`04-NN` and `03-01`..`03-NN` from `max_concurrent_sessions`; wave 1 `concurrency` = the same value.
* Owned paths per slot: `docs/data_profiles/shards/<slot>/**`, `docs/context/slots/<slot>/**` (disjoint, setup rule 1).
* Session id format verified by spike 3b-S4.

## 5. Merge contracts

* `04m` inputs: every slot's shard-local joins and key signature index; outputs `data_model_summary.md` (six-column join table unchanged, cross-shard rows marked) and `## Tables` index with profile paths.
* `03m` outputs `00_source_inventory.md` (all slots), merged glossary candidates.

## 6. Gate checks

* Wave 1: every slot status final; triggered slots equal non-empty shards; one profile per assigned asset.
* Wave 1b: every asset in the inputs report has exactly one profile; every join row has `verified_cardinality` and `query_used`.

## 7. Tests

* Rule table tests; scaffold render tests; gate text tests; TPC-H with `shard_size` 3.
