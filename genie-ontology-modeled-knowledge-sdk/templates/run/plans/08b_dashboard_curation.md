# Session 08b: Companion Dashboard Curation

## Scope
Generate the companion AI/BI dashboard for `{{domain_name}}`: exactly one `ontology-genie-agents/dashboards/{{domain_name}}.lvdash.json` over the registered SDK metric views, with dashboard relationships from the domain relationship file. This session writes files only; deployment is session 09 (B21).

## Context
* Skill: load `ontology-dashboard` by its Unity Catalog id `<catalog>.<schema>.ontology_dashboard` from `sdk_config.json` `skills` (B11: `readSkillFile("skills/<catalog>.<schema>.ontology_dashboard/SKILL.md")`; setup's `check_prereqs` `skill_load` check proved that one id loads as the build identity), and follow its rules. If the id is not in this session's skill list, read `skills/ontology-dashboard/SKILL.md` in the SDK checkout, and say in the summary which source you used.
* Local metric view backlog: in `apply_extend`, `write_local_mv_notes` writes `docs/recommendations/local_mv_backlog.md` (local metric view, base metric view, fields, measures); session 19 adds the "why dashboard-only" and promotion target columns (run kit template `recommendations/local_mv_backlog.md`).
* SDK (`genie_ontology_modeled_knowledge_sdk.dashboard`): `build(manifest_dir, relationships.load(file), seed, ...)`, `build_dashboard(...)`, `validate_dashboard(d, metric_views=...)`, `dataset_queries(d, params)`, `write(d, path)`, `write_local_mv_notes(result, project_dir)`; console script `gos-render-dashboards build | validate | render`.
* Inputs: `ontology-metric-views/metric_views/manifest.json`, `docs/registration/registration_results.md` (registered views only), `ontology-metric-views/relationships/{{domain_name}}.yml`, optional `docs/context/bi_import/seed.yml` (layout hints only, D9), `sdk_config.json` `features.companion_dashboard` and `features.previews.local_mv_mode`.
* Skip this session (write a one-line note in the summary) when `features.companion_dashboard.enabled` is `false`. Pass `--no-relationships` when `features.companion_dashboard.relationships` is `false`.
* Committed files stay tokenized. Never write a resolved catalog, schema or warehouse id. No publish, run-as, data access or companion Genie settings in the file (D5, D6).
* No deploys and no dashboard API writes. `EXPLAIN` on the warehouse is read-only.

## Tasks
1. Run `gos-render-dashboards build` into `ontology-genie-agents/dashboards/` (add `--seed` / `--seed-rename` when a seed exists; `--local-mv-mode` and `--project-dir .` per `local_mv_mode`).
2. Run `gos-render-dashboards validate <file> --metric-views ontology-metric-views/metric_views`: 0 errors.
3. `EXPLAIN` every dataset from `dataset_queries(d, {"target_catalog": ..., "target_schema": ...})` on the warehouse; fix failures by regenerating, never by editing metric views here.
4. After writing the dashboard file, write `ontology-genie-agents/resources/dashboards.yml` with `resources.dashboards` equal to `dashboard.bundle_resource("{{domain_name}}")` and a top-level `sync.exclude` equal to `[dashboard.SYNC_EXCLUDE]` (keep the comment header). `dashboard.SYNC_EXCLUDE` is `../**/*.lvdash.json`: included-file patterns are relative to `resources/`, so this becomes `**/*.lvdash.json` at the bundle root (build-2 observation 36). Without the entry no dashboard is deployed; without the exclude file sync creates a second dashboard object (observations 15 and 30). Do not edit `ontology-genie-agents/databricks.yml`; no owner prerequisite is needed. When the feature is off on a fresh scaffold, leave the empty dashboards map and no active sync mapping: strict validation rejects an exclude that matches no file.
5. Record skipped relationships, the seed mapping and local metric view decisions in the session summary.

## Acceptance Criteria
- [ ] Exactly one dashboard file for the domain, with datasets from every subdomain (gate check `dashboard_file`).
- [ ] `validate_dashboard` returns no errors and every dataset query `EXPLAIN`s.
- [ ] No literal catalog, schema or warehouse id; no publish, run-as or companion Genie settings.
- [ ] `resources/dashboards.yml` holds exactly the `dashboard.bundle_resource("{{domain_name}}")` entry and `sync.exclude: ["../**/*.lvdash.json"]` (`dashboard.SYNC_EXCLUDE`); no edit to `databricks.yml` and no owner sync request. With the feature off on a fresh scaffold, the dashboards map stays empty and no sync mapping is added.
- [ ] `suggest` / `off`: no local metric views in the file; `apply_extend`: each is listed in `docs/recommendations/local_mv_backlog.md`.

## Owned Paths
- `ontology-genie-agents/dashboards/**`
- `ontology-genie-agents/resources/dashboards.yml`
- `docs/previews/local_metric_views.md`
- `docs/recommendations/local_mv_backlog.md`

## Dependencies
- Session 05: metric views and relationship file. Session 06: registration results. Session 03: seed (optional).
