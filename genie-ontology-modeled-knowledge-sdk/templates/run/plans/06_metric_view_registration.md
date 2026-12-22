# Session 06: Metric View Registration & Smoke Tests

## Scope
Deploy the `ontology-metric-views` bundle to the `{{bundle_target}}` target and run its `register_metric_views` job. The job registers every metric view in `manifest.json` (`CREATE OR REPLACE VIEW ... WITH METRICS LANGUAGE YAML`), then runs the smoke and cardinality tests. Record the results in `docs/registration/`. This is the only session in its wave, because it deploys.

## Context
* Skill: none required. The bundle README (`ontology-metric-views/README.md`) documents the variables, the overrides file and the run command.
* Workspace values (catalog, warehouse) come from the gitignored `ontology-metric-views/.databricks/bundle/{{bundle_target}}/variable-overrides.json`, written by the owner. Never print, edit or commit it. If it is missing, stop with `status: "blocked"`.
* Approvals: `bundle.deploy` of `ontology-metric-views` and `jobs.run_now` of `register_metric_views` (both on `{{bundle_target}}`) are in the session's `authorizations` (rendered into the prompt). Deploy nothing else.
* Deploy guard (B7): before every `bundle deploy`, run `bundle plan --target {{bundle_target}} -o json` in the same bundle folder and pass the output to `genie_ontology_modeled_knowledge_sdk.setup_project.deploy_guard(plan, project_resources)`. `project_resources` are the resource keys this bundle defines (`resources.<type>.<key>` from `bundle validate --target {{bundle_target}} -o json`). A non-empty result means the plan would delete, recreate or rename a resource this project did not create (for example another project's resources in the same `workspace.root_path` state). Do not deploy: stop with `status: "blocked"`, list the problems in `blocking`, and add a high-priority owner request. Record the result as a `deploy_guard` check in the status file.
* SDK wheel prerequisite (wave `manual_prereqs`, wheel mode only): `genie_ontology_modeled_knowledge_sdk-{{sdk_version}}-py3-none-any.whl` is in the SDK `sdk_wheels` volume, `sdk_volume_path` is set in the overrides file, and the run-as principals have `READ VOLUME`. If it is missing, stop with `status: "blocked"`. A `vendor=True` project has no such prerequisite.
* Job tasks: `generate_manifest` -> `register_each_mv` (for_each) -> `smoke_test` -> `cardinality_test`, and after `register_each_mv` the condition task `check_mv_relationships` -> `register_relationships` (runs only when the job parameter `enable_mv_relationships` is `true`).
* Metric view relationships (B23, Beta): the mode is `modes.mv_relationships` in `docs/previews/capabilities.json` (`off | suggest | apply`, resolved by `config.resolve_modes`). `ontology-metric-views/relationships/<domain>.yml` is the only source (D3); never edit `relationships/rendered/*.sql` by hand, regenerate it. `CREATE OR REPLACE VIEW` deletes the relationships of a replaced source view and hides those of a replaced target view (B17 C11), so `apply` re-applies every relationship (`DROP CONSTRAINT IF EXISTS`, then `ADD`) after every registration run. A relationship file error is session 05's file: record a `request` to the owner; do not edit the relationship file here.

## Tasks
1. From `ontology-metric-views/`, run `bundle validate --strict --target {{bundle_target}}`, then `bundle plan --target {{bundle_target}} -o json <args>` and `setup_project.deploy_guard` (Context; stop on any problem), then `bundle deploy --target {{bundle_target}} <args>`, where `<args>` is `setup_project.metric_views_deploy_args('.')` from the project root. It sets the `enable_mv_relationships` variable to `true` only when `modes.mv_relationships` is `apply` and `relationships/*.yml` exists, otherwise `false` (which also resets an earlier `apply` deploy). Every session that deploys this bundle passes the same arguments (plan 12), so never type the variable yourself.
2. Run `bundle run register_metric_views --target {{bundle_target}}` and wait for it to finish. In `apply`, `register_relationships` must be `SUCCESS`; otherwise it is skipped by the condition task, which is not a failure.
3. On failure, read the failed task's error. A YAML defect is session 05's file: record a `request` to the owner (re-run wave 2) and stop with `status: "fail"`. Do not edit metric view YAML here.
4. Write `docs/registration/registration_results.md`: run id and result state, start time, per-view registered yes/no (fully qualified names written with `${target_catalog}.${target_schema}` tokens), and the smoke and cardinality task results with any failing view, plus the SDK the job imported (installed wheel version, or vendored).
5. Write `docs/registration/resolved_target.json` with `catalog`, `schema` and `warehouse_id` resolved from `bundle summary --target {{bundle_target}}`. Later sessions render agents with `geniespace render --params docs/registration/resolved_target.json --check`.
6. Relationships, in `suggest` and `apply` (skip in `off`, or when there is no `relationships/*.yml`), for each `relationships/<domain>.yml`:
   * `python -m genie_ontology_modeled_knowledge_sdk.relationships validate ontology-metric-views/relationships/<domain>.yml --metric-views ontology-metric-views/metric_views` exits 0.
   * `python -m genie_ontology_modeled_knowledge_sdk.relationships render-sql ontology-metric-views/relationships/<domain>.yml --catalog <catalog> --schema <schema>` with the resolved catalog and schema; write it to `ontology-metric-views/relationships/rendered/<domain>.sql` with every `` `<catalog>`.`<schema>`. `` prefix replaced by `${target_catalog}.${target_schema}.` (no workspace values in committed files).
   * Write `docs/previews/mv_relationships.md`: the mode; one row per relationship (name, from -> to view, cardinality, `on` / `using`, `source`); the rendered SQL path. In `suggest`: no constraint was created, and what `apply` needs (the preview enabled, DBR 19+ or a SQL warehouse, `mode: apply`). In `apply`: the `register_relationships` run result and the summary the notebook exits with (`relationships`, `verified`, `missing`, `wrong_view`, `unmanaged`).

## Acceptance Criteria
- [ ] The `register_metric_views` run finished `SUCCESS` after this build run started.
- [ ] Every `manifest.json` entry is registered, and `smoke_test` and `cardinality_test` are `SUCCESS`; the job imported the installed SDK wheel (wheel mode).
- [ ] `docs/registration/resolved_target.json` exists.
- [ ] Deployed IDs are recorded under `resolved_targets` in the status file.
- [ ] `relationships` check (wave 3; skipped in `off` or without a relationship file): in `suggest`, `relationships/rendered/<domain>.sql` exists for every relationship file, `relationships validate` exits 0, and no constraint was created; in `apply`, `register_relationships` finished `SUCCESS` in the job run above and the set of relationship names with `constraint_type = 'RELATIONSHIP'` in `<catalog>.INFORMATION_SCHEMA.TABLE_CONSTRAINTS` for the schema equals the set in the relationship files, each on its `from` view. `docs/previews/mv_relationships.md` exists in both modes.

## Owned Paths
- `docs/registration/**`
- `ontology-metric-views/relationships/rendered/**`
- `docs/previews/mv_relationships.md`

## Dependencies
- Session 05: `ontology-metric-views/metric_views/**`, `manifest.json` and `ontology-metric-views/relationships/<domain>.yml`.
