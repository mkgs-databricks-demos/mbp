# Session 75: TPC-H Pages Refresh: Data Usage, Publish Suggestions (dogfood B26, B40, B41)

## Scope
Update the TPC-H DRAFT pages this project created so "Data usage" names the registered metric views, and write the publish suggestions (`pages_publish: suggest`). Never publish, never touch pages this project did not create.

## Context
* Page ids: `examples/tpch/docs/pages/pages_registration.md`; domain from `.local/build-2.json` `pages_domain_id`.
* Dry run first (`title_collisions` must be empty for owned titles).

## Tasks
1. Dry run with `link_metric_views`; then `upsert_pages(..., only_ids=<owned ids>)`; second run reports 0 changes.
2. `examples/tpch/docs/previews/pages_publish.md` (pages, grants needed).
3. Update `pages_registration.md` (no domain id).

## Acceptance Criteria
- [ ] Gate check `pages_data_usage`: every term with a mapped source table has the metric view full name in its page (read back), idempotent second run.

## Owned Paths / Assets
- `examples/tpch/docs/pages/**`, `examples/tpch/docs/semantics/**`, `examples/tpch/docs/previews/pages_publish.md`, `tests/test_pages.py`
- DRAFT UC Pages for the TPC-H glossary in the development Discover domain (pages_domain_id in .local/build-2.json)

## Dependencies
- Sessions 65, 73.
