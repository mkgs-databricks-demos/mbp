# Session 76: TPC-H Wikis (dogfood B25)

## Scope
Draft wikis for the 7 TPC-H metric views into `examples/tpch/docs/previews/wikis/`; when the resolved `wikis` mode is `apply`, upsert them as drafts after the `MANAGE` check. Source tables in `samples` are read-only: never write wikis on them.

## Context
* `wikis.py` (session 64); mode from `examples/tpch/sdk_config.json` (session 73).

## Tasks
1. `draft_wikis`; `lint_sensitive` returns nothing.
2. In `apply`: `upsert_wikis(publish=False)` on the metric views only; read back.
3. `examples/tpch/docs/previews/wikis/README.md`: mode, objects, result.

## Acceptance Criteria
- [ ] Gate check `wikis`: 7 drafts; in `apply`, 7 draft wikis read back.

## Owned Paths / Assets
- `examples/tpch/docs/previews/wikis/**`
- Draft UC wikis on the 7 TPC-H metric views in the TPC-H dev schema

## Dependencies
- Sessions 64, 73.
