# Metric View Registration Results (session 06, wave 3)

Build run 491469137478902 (started epoch ms 1797810209305). Bundle `ontology-metric-views`, target `dev`, deployed with `--var enable_mv_relationships=false` (`modes.mv_relationships` = `suggest`).

## Deploy

* `bundle validate --strict --target dev`: Validation OK.
* `bundle plan --target dev -o json`: 3 creates (`resources.schemas.ontology_schema`, `resources.schemas.ontology_schema.grants`, `resources.jobs.register_metric_views`); no delete, recreate or rename.
* `setup_project.deploy_guard(plan, project_resources)`: `[]` (no problems).
* `bundle deploy`: deployment 159535215549700 version 1; 3 created, 0 changed, 0 deleted.

## Job run

| Field | Value |
| --- | --- |
| Job | `[dev matthew_giglia] register_metric_views` (job id 743583952930182) |
| Run id | 184269842648583 |
| Result state | SUCCESS |
| Start (epoch ms) | 1797813557191 (after the build run start) |
| End (epoch ms) | 1797813682108 |
| SDK imported | installed wheel `genie_ontology_modeled_knowledge_sdk-0.2.3` from the job environment `sdk` (`releases/0.2.3` in the SDK `sdk_wheels` volume); no vendored copy (`ontology-metric-views/src/` absent) |

| Task | Result |
| --- | --- |
| generate_manifest | SUCCESS: 3 metric views, 0 warnings |
| register_each_mv (for_each, 3 iterations) | SUCCESS |
| smoke_test | SUCCESS: 3 passed, failed [] |
| cardinality_test | SUCCESS: 3 checked, failed [] |
| check_mv_relationships | SUCCESS (outcome false) |
| register_relationships | SKIPPED (excluded by the condition; mode suggest, not a failure) |

## Per view

| manifest.json entry | Fully qualified name | Registered | Columns |
| --- | --- | --- | --- |
| mv_bakehouse_retail_sales_customer_activity | `${target_catalog}.${target_schema}.mv_bakehouse_retail_sales_customer_activity` | yes | 22 |
| mv_bakehouse_retail_sales_sales | `${target_catalog}.${target_schema}.mv_bakehouse_retail_sales_sales` | yes | 49 |
| mv_bakehouse_retail_sales_supplier_coverage | `${target_catalog}.${target_schema}.mv_bakehouse_retail_sales_supplier_coverage` | yes | 17 |

`information_schema.tables` for the target schema lists all three as `METRIC_VIEW`, plus the materialization objects of the sales view (`revenue_by_month_product_country` materialized view and its event log), created by the materialization block at registration.

## Independent value check

Against the reference values from session 05 (plain SQL on the source tables): sales view `MEASURE(Revenue)` = 66471, `Units Sold` = 22157, `Transaction Count` = 3333; customer_activity `Active Customers` = 300. All match.

Resolved target: `docs/registration/resolved_target.json`.
