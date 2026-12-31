# Session 58 (wave 2-5): Relationship Model from EDA (B19, B41 skill text)

Run `605072441871957`, mode `edit`, branch `mg-genie-ontology-build-2-plan` (verified through the repos API). No Git commands, no deploy, no DDL; the only SQL-like work was local Python on repo files.

## Changes

* **New `src/genie_ontology_modeled_knowledge_sdk/relationships.py`** with the plan contracts: `load(path) -> RelationshipSet`, `validate(rs, metric_views) -> list[str]`, `render_sql(rs, catalog, schema) -> list[str]`, `render_dashboard_model(rs, datasets) -> dict`. Also `load_text`, `parse`, `load_metric_views(metric_views_dir)` (reads `manifest.json` + YAMLs into `MetricViewInfo`: subdomain, fields, measures, `has_one_to_many`), `merge_candidates(rs, candidates, metric_views, source="bi_import")` for B31 seeds, `dashboard_field_alias`, and a CLI (`validate`, `render-sql`).
* **File format** (`relationships/<domain>.yml`): `version`, `domain`, `relationships[]` with `name`, `from`, `to`, `from_subdomain`, `to_subdomain`, `cardinality`, exactly one of `on` / `using`, `source` (provenance `eda | bi_import | owner`, so the B19 `source: bi_import` marker is literal), optional `evidence`, `orphan_rate`, `query_time_join` (default true), `comment`. The source and target views are `from` / `to` because `source` is the provenance key.
* **Validator rules:** identifier names unique in the file (case-insensitive); views must be in the domain and subdomains must match the manifest; `on` at most 1,024 characters, no `MEASURE`/aggregate/generator/non-deterministic calls, no `OVER`, every qualified reference must be `from` or `to` view and a field (a measure is rejected); `using` 1-20 fields present in both views; cardinality enum `many_to_one | one_to_many | one_to_one | many_to_many`; `query_time_join` refused when either view has `one_to_many` YAML joins.
* **render_sql:** sorted by name; for every relationship `ALTER VIEW <cat>.<sch>.<from> DROP CONSTRAINT IF EXISTS <name>` then `ADD CONSTRAINT <name> <CARD> RELATIONSHIP TO <cat>.<sch>.<to> ON ... | USING (...)`. Always all relationships, per the B17 C11 verdict (source replace deletes, target replace hides). Catalog/schema must be plain or backtick identifiers (injection guard).
* **render_dashboard_model:** returns `{"graph": {"sources", "relationships"}, "skipped": [{name, reason}]}`; `graph` matches the `relationshipGraphs` entry shape in `spikes/b17/dashboards/scratch_b17.lvdash.json` (`from`, `to`, `` on: `a`.`col` = `b`.`col` ``, `CARDINALITY_MANY_TO_ONE` / `CARDINALITY_ONE_TO_MANY`). `datasets` maps a metric view to a dataset name or `{dataset, fields: {field: alias}, grain: [fields]}`. Single equality joins only. `many_to_many` renders as many-to-one toward a dataset grouped exactly by its join field; otherwise skipped and reported.
* **TPC-H file** `examples/tpch/ontology-metric-views/relationships/tpch_supply_chain.yml`: 5 relationships, 2 of them cross-subdomain (`profit_to_orders_by_order_year` procurement -> sales, `returns_to_orders_by_order_year` fulfillment -> sales), plus revenue/market_share -> orders on `Order Year` and profit -> supply_cost on `Part Type`. All `many_to_many` (see decision 1).
* **Skills:** `ontology-mv-synthesis` gets the single-grain rule, a stricter `rely` guard (exact EDA uniqueness proof only), new section 5b (write and validate the relationship file) and checklist items. `ontology-deep-eda` gets a `## Relationship candidates` table in the data model summary contract, a B19 section, a B41 "Values from EDA" section (report listed columns in `## Coded values`; do not edit glossary files) and a checklist item.
* **Run kit plans:** `04_deep_eda.md` (relationship candidates, B41 values), `05_metric_view_synthesis.md` (relationship file task, acceptance item, owned path `ontology-metric-views/relationships/**`).
* **Tests:** `tests/test_relationships.py` (rule-by-rule parametrized rejection, render determinism, BI import merge, TPC-H validation, CLI) with `tests/fixtures/relationships/good.yml` and `bad.yml` (one entry per rule).

## Problems and root causes

* First test run: every `on` entry was reported as unknown key `True`. PyYAML (YAML 1.1) parses a bare `on:` key as boolean. Fixed in `_parse_entry` (map key `True` back to `on`) with a regression test.

## Decisions

1. **TPC-H relationships are `many_to_many` on conformed dimensions.** No TPC-H metric view exposes a row key that another view could reference (field lists read with `load_metric_views`: e.g. orders has no `Order Key`, supply_cost has `Part Key` but profit does not), so a row-grain `many_to_one` would be a false claim. Dashboards still get a graph because the dataset grain rule renders them many-to-one toward an orders dataset grouped by `Order Year` and a supply_cost dataset grouped by `Part Type`.
2. Name uniqueness is checked within the file; the file covers the domain's schema (D2). Uniqueness against other constraints already in the schema is a platform check at `ADD` time (B17 C10 `CONSTRAINT_ALREADY_EXISTS_IN_SCHEMA`).
3. `load_metric_views` reads `manifest.json` `yaml_path` relative to the bundle root (parent of `metric_views/`).

## Checks (run in /tmp copies of build_root)

| Check | Result |
|---|---|
| `pytest tests/test_relationships.py tests/test_run_kit.py tests/test_skills.py` | pass: 67 passed, 2 skipped |
| Full `pytest` | 681 passed, 3 skipped, 2 failed, both outside this session: `test_config.py::test_no_features_resolves_every_preview_to_suggest_without_warnings` (session 57 in flight) and `test_sdk_services.py::test_installed_sdk_meets_floor` (scratch env has databricks-sdk 0.122.0) |
| `ruff check` + `ruff format --check` on my two Python files | pass |
| `ruff check .` | 4 errors, all in session 57 files (`config.py`, `previews.py`, `tests/test_previews.py`) |
| `mypy src` | 4 errors in `config.py` and `skills_publish.py`; none in `relationships.py` |
| `relationships validate` TPC-H file against `examples/tpch/ontology-metric-views/metric_views` (gate check `relationships_file`) | pass: 5 relationships, 0 errors, exit 0 |
| Render twice gives identical SQL and dashboard model; every name in both outputs (TPC-H and fixture) | pass (tests) |

Not checked: the rendered SQL on a warehouse (no DDL authorization; session 63 runs it), `ruff format --check .` for files outside this session (output truncated).

## Requests for other sessions

* **66 (wave 2-7, owns TPC-H metric view YAMLs):** optional: add key fields (`Order Key` to the orders view and the line-item views; `Part Key` / `Supplier Key` where useful) so row-grain `many_to_one` relationships can replace the conformed-dimension ones; then the relationship file (owned by this session's paths) needs an update by a later session. Also the Profit measure comment's "inner join on Order Year" advice can now point to `profit_to_orders_by_order_year`.
* **62 / 68 (dashboard):** pass `grain` for datasets grouped by a join field, or `many_to_many` relationships are skipped.
* **63 (register_relationships notebook):** use `render_sql` after every registration run; it always renders every relationship.

## Files

`src/genie_ontology_modeled_knowledge_sdk/relationships.py`, `tests/test_relationships.py`, `tests/fixtures/relationships/good.yml`, `tests/fixtures/relationships/bad.yml`, `examples/tpch/ontology-metric-views/relationships/tpch_supply_chain.yml`, `skills/ontology-mv-synthesis/SKILL.md`, `skills/ontology-deep-eda/SKILL.md`, `templates/run/plans/04_deep_eda.md`, `templates/run/plans/05_metric_view_synthesis.md`.
