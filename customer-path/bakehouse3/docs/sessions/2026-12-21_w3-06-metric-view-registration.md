# Session 06 (wave 3): Metric View Registration & Smoke Tests

Date: 2026-12-21. Job 570254609566374, run 491469137478902, task w3_session, branch genie-build-bakehouse3 (confirmed via Repos API, head 684ad904b4a0), mode edit (allow_deploy, allow_execute). Status: pass.

## Skill sources

* Runner: the UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` did not load; the workspace fallback `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md` was used.
* SDK wheel 0.2.3 installed in the session from the SDK `sdk_wheels` volume (`releases/0.2.3`).

## Authorizations used

* `bundle.deploy` on `bundle:ontology-metric-views (dev target)`: one deploy.
* `jobs.run_now` on `register_metric_views` (dev): one `bundle run register_metric_views --target dev`.

## What was done

1. Prerequisites: `variable-overrides.json` present (not printed); SDK wheel present at `<sdk_volume_path>/releases/0.2.3/` and `<sdk_volume_path>/.internal/`.
2. `bundle validate --strict --target dev`: OK.
3. `bundle plan --target dev --var enable_mv_relationships=false -o json`: 3 creates (schema, schema grants, job). `setup_project.deploy_guard` returned `[]` (sanity-checked: a synthetic foreign delete is flagged).
4. `bundle deploy --target dev --var enable_mv_relationships=false` (mode suggest): deployment 159535215549700 v1, 3 created.
5. `bundle run register_metric_views --target dev`: run 184269842648583 SUCCESS. 3/3 views registered; smoke_test 3 passed; cardinality_test 3 checked, 0 failed; register_relationships skipped by the condition (expected in suggest).
6. Relationships (suggest): `relationships validate` exit 0 (2 relationships); `render-sql` written tokenized to `ontology-metric-views/relationships/rendered/bakehouse_retail_sales.sql`; `docs/previews/mv_relationships.md` written. No RELATIONSHIP constraints exist in the schema (0 rows in information_schema.table_constraints).
7. `docs/registration/registration_results.md` and `docs/registration/resolved_target.json` written (resolved from `bundle summary`).

## Resolved targets

* Job `register_metric_views`: 743583952930182
* Schema: `hls_fde_dev.dev_matthew_giglia_bakehouse3_ontology` (development-mode prefix; differs from `sdk_config.json` `target_schema` `bakehouse3_ontology`, so later sessions must use `resolved_target.json`).
* Warehouse (from overrides): 24087b85239cacac

## Checks

| Check | Result | Detail |
| --- | --- | --- |
| bundle validate --strict | pass | dev |
| deploy_guard | pass | [] |
| registration_job | pass | run 184269842648583 SUCCESS, started after build run start |
| mv_smoke | pass | 3 registered, smoke + cardinality SUCCESS, installed wheel 0.2.3, no vendored copy |
| resolved_target | pass | docs/registration/resolved_target.json |
| relationships | pass | suggest: rendered SQL exists, validate exit 0, 0 constraints |
| value cross-check | pass | Revenue 66471, Units 22157, Transactions 3333, Active Customers 300 (match session 05 reference SQL) |

## Notes and decisions

* The bundle plan includes `resources.schemas.ontology_schema.grants` (USE_SCHEMA, SELECT to the deploying owner, the dev default). It was deployed as part of the authorized bundle deploy; no other grant was made.
* Registration also created the sales view materialization objects (`revenue_by_month_product_country` materialized view and event log) in the target schema.
* The full plan JSON was not committed (it holds user paths); a resource/action summary is in registration_results.md.

## Files written

* docs/registration/registration_results.md
* docs/registration/resolved_target.json
* ontology-metric-views/relationships/rendered/bakehouse_retail_sales.sql
* docs/previews/mv_relationships.md

## Requests

None. Owner (normal, carried from capabilities.json): to move relationships to apply, enable the preview and re-run `previews.check_previews(allow_ddl=True)`.
