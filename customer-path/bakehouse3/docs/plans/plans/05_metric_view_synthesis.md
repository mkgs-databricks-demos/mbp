# Session 05: Metric View YAML Synthesis

## Scope
Turn the discovery outputs for `bakehouse_retail_sales` into parameterized metric view YAML files under `ontology-metric-views/metric_views/`, with materialization blocks where the EDA signals call for them, write `manifest.json`, and write the domain relationship file `ontology-metric-views/relationships/bakehouse_retail_sales.yml`. Writing files only: registration is session 06.

## Context
* Skill: load `ontology-mv-synthesis` by its Unity Catalog id `<catalog>.<schema>.ontology_mv_synthesis` from `sdk_config.json` `skills` (B11: `readSkillFile("skills/<catalog>.<schema>.ontology_mv_synthesis/SKILL.md")`; setup's `check_prereqs` `skill_load` check proved that one id loads as the build identity), and the platform `metric-views` skill it points to. If the id is not in this session's skill list, read `skills/ontology-mv-synthesis/SKILL.md` in the SDK checkout, and say in the summary which source you used.
* Inputs: `docs/research/**`, `docs/semantics/**`, `docs/context/**`, `docs/data_profiles/**`, `sdk_config.json`.
* SDK functions: `genie_ontology_modeled_knowledge_sdk.mv_yaml` `load_mv`, `validate_mv`, CLI `python -m genie_ontology_modeled_knowledge_sdk.mv_yaml validate <dir>`; `genie_ontology_modeled_knowledge_sdk.manifest` `build_manifest(metric_views_dir)`, `write_manifest(...)`, `validate_manifest_json(list)`. In the project, use the installed SDK wheel `0.2.3` (`python -m genie_ontology_modeled_knowledge_sdk.mv_yaml validate` or the `gos-*` CLIs). Only a project scaffolded with `vendor=True` (`sdk_config.json` `sdk_distribution: vendored`) loads the vendored copy, through the notebooks' `load_sdk()` cell.
* Parameters: `${source_catalog}`, `${source_schema}`, `${target_catalog}`, `${target_schema}`. A literal catalog in `source:` is rule MV004.
* Dimension coverage (B37): the `## Persona slice list` in `docs/research/02_kpi_definitions.md` names, per KPI, the time grain and date, geography and party dimensions the personas slice by. A quarter dimension without a `yyyy-Qn` label is warning MV008.
* `manifest.json` entries: `{name, yaml_path, domain, subdomain}`, `yaml_path` relative to the metric-views bundle root, sorted by `name`.
* Relationship file (B19, D2, D3): one per domain, the single source of truth for the UC metric view relationships and the dashboard relationship model; both are rendered from it (`genie_ontology_modeled_knowledge_sdk.relationships` `load`, `validate`, `render_sql`, `render_dashboard_model`), never written by hand. Built from the `## Relationship candidates` table in `data_model_summary.md`; includes cross-subdomain relationships.

## Tasks
1. Plan one metric view per business process and grain; map each KPI to one view.
2. Write `ontology-metric-views/metric_views/<domain>/mv_<domain>_<process>.yml` per the skill, with `rely` cardinalities from `data_model_summary.md`. Name the basis of every basis-ambiguous measure (`Return Rate (Quantity)`, `Return Rate (Lines)`) and add `yyyy-Qn` / `yyyy-MM` label dimensions next to quarter and month dimensions (skill section 3, rules 10-11).
2b. Dimension coverage check (skill section 2b): for every KPI and every persona slice, the KPI's view has the dimension or the summary records why not. Put the coverage table in the session summary.
3. Add `materialization:` blocks for views that meet the skill's thresholds.
4. Run the validator CLI and fix every finding. Write `manifest.json` with `build_manifest` + `write_manifest`.
5. Write `ontology-metric-views/relationships/bakehouse_retail_sales.yml` per the skill (section 5b) and run `python -m genie_ontology_modeled_knowledge_sdk.relationships validate relationships/bakehouse_retail_sales.yml --metric-views metric_views` until it exits 0.
6. If `docs/context/bi_import/seed.yml` exists: review every seed candidate per the skill (section 5c) and write `docs/context/bi_import/seed_review.md` (accepted / modified / rejected with reason); seed relationships only through `relationships.merge_candidates` into `relationships/bakehouse_retail_sales.yml`.
7. Registration dry run (skill section 6, only with an `sql.ddl` authorization on `scratch_<project>_*` views in the SDK schema): `gos-mv-dry-run run ontology-metric-views/metric_views ... --report docs/registration/dry_run.md`; fix every error and re-run until all views pass. Without the authorization, record it as skipped.

## Acceptance Criteria
- [ ] The validator exits 0 on `ontology-metric-views/metric_views` with no MV008 (unlabeled quarter) warning.
- [ ] The session summary has the dimension coverage table: every persona slice of every KPI is a dimension of its view or has a recorded reason.
- [ ] `manifest.json` lists every YAML and passes `validate_manifest_json`.
- [ ] No literal catalogs, schemas or workspace values in any YAML.
- [ ] `relationships/bakehouse_retail_sales.yml` validates with 0 errors (or has `relationships: []` with a reason in the summary).
- [ ] With a BI seed, every candidate appears once in `docs/context/bi_import/seed_review.md`.
- [ ] `docs/registration/dry_run.md` lists every metric view as `pass` from this session's dry run, and no `scratch_<project>_*` view remains (or the dry run is recorded as skipped without authorization).

## Owned Paths
- `ontology-metric-views/metric_views/**`
- `ontology-metric-views/relationships/**`
- `docs/context/bi_import/seed_review.md`
- `docs/registration/dry_run.md`

## Dependencies
- Sessions 02, 03, 04: research, context and profile docs.
