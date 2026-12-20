# Session 04: Deep EDA & Join Cardinality

## Scope
Profile every source table of `bakehouse_retail_sales` with read-only SQL and verify how the tables join. Write one profile per table and `docs/data_profiles/data_model_summary.md`. This session runs in parallel with sessions 02 and 03.

## Context
* Skill: load `ontology-deep-eda` by its Unity Catalog id `<catalog>.<schema>.ontology_deep_eda` from `sdk_config.json` `skills` (B11: `readSkillFile("skills/<catalog>.<schema>.ontology_deep_eda/SKILL.md")`; setup's `check_prereqs` `skill_load` check proved that one id loads as the build identity), and follow its per-table checklist, sampling rules and output contracts. If the id is not in this session's skill list, read `skills/ontology-deep-eda/SKILL.md` in the SDK checkout, and say in the summary which source you used.
* Inputs: `docs/inputs_report.md` (table list) or `genie_ontology_modeled_knowledge_sdk.config.expand_tables(cfg, ws)`; `warehouse_id` from `sdk_config.json` if set. KPI and join hints from `docs/research/` and `docs/context/` may be incomplete while sessions 02/03 run; verify what exists and note the rest.
* Join table contract in `data_model_summary.md`: columns `left`, `right`, `keys`, `verified_cardinality` (`many_to_one` / `one_to_one` / `many_to_many`), `orphan_rate`, `query_used`. The metric view validator reads `verified_cardinality` (rule MV005).
* Read-only SQL only (`SELECT`, `DESCRIBE`, `SHOW`, `EXPLAIN`). Record progress after each table so a continuation pass resumes at the next one.

## Tasks
1. Profile each table into `docs/data_profiles/<table>.md` (structure, nulls, grain, keys, cadence, volume, materialization signals).
2. Detect candidate joins and verify each cardinality with an exact grain query on the full table.
3. Write `docs/data_profiles/data_model_summary.md` with the join table, the `## Relationship candidates` table (keys proven unique by an exact grain query, conformed dimensions note) and cross-table notes. Session 05 builds `relationships/<domain>.yml` from it.
4. For glossary terms with `values_from_eda: true` (`## Values from EDA` in `docs/semantics/`), report the listed columns' observed values in the table profile's `## Coded values` section (B41).

## Acceptance Criteria
- [ ] One profile per table in `docs/inputs_report.md`.
- [ ] Every join row has a `verified_cardinality` and the `query_used`.
- [ ] `## Relationship candidates` exists; every candidate cites exact uniqueness evidence.
- [ ] Every column listed under a term's `## Values from EDA` appears in a `## Coded values` section.
- [ ] No row-level values from sensitive columns.

## Owned Paths
- `docs/data_profiles/**`

## Dependencies
- Session 01: `docs/inputs_report.md`.
