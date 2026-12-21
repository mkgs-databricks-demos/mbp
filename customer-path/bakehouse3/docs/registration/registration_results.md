# Metric View Registration Results (session 06, wave 3)

Build run 457528214461507 (started epoch ms 1797833086518). Bundle `ontology-metric-views`, target `dev`, deployed with `--var enable_mv_relationships=true` (`modes.mv_relationships` = `apply` since commit ae81ddc; the earlier build run 491469137478902 ran in `suggest`, job run 184269842648583).

## Deploy

* `bundle validate --strict --target dev`: Validation OK.
* `bundle plan --target dev --var enable_mv_relationships=true -o json`: `resources.jobs.register_metric_views` update; `resources.schemas.ontology_schema` and its grants skip; no delete, recreate or rename.
* `setup_project.deploy_guard(plan, project_resources)`: `[]` (no problems).
* `bundle deploy`: deployment 159535215549700 version 2; 0 created, 1 changed (job parameter default `enable_mv_relationships` = `true`), 0 deleted.

## Job run

| Field | Value |
| --- | --- |
| Job | `[dev matthew_giglia] register_metric_views` (job id 743583952930182) |
| Run id | 850403490198303 |
| Result state | SUCCESS |
| Start (epoch ms) | 1797833354540 (after the build run start 1797833086518) |
| End (epoch ms) | 1797833487360 |
| Job parameter | `enable_mv_relationships` = `true` (deployed default) |
| SDK imported | installed wheel `genie_ontology_modeled_knowledge_sdk-0.2.3` from the job environment `sdk` (`releases/0.2.3` in the SDK `sdk_wheels` volume); `register_relationships` reports `sdk: {version: 0.2.3, source: wheel}`; no vendored copy (`ontology-metric-views/src/` absent) |

| Task | Result |
| --- | --- |
| generate_manifest | SUCCESS: 3 metric views, 0 warnings |
| register_each_mv (for_each, 3 iterations) | SUCCESS (3/3) |
| smoke_test | SUCCESS: 3 passed, failed [] |
| cardinality_test | SUCCESS: 3 checked, failed [] |
| check_mv_relationships | SUCCESS (outcome true) |
| register_relationships | SUCCESS: status applied, 2 relationships, 4 statements, verified 2, missing [], wrong_view [], unmanaged [], failed [] |

## Per view

| manifest.json entry | Fully qualified name | Registered | Columns |
| --- | --- | --- | --- |
| mv_bakehouse_retail_sales_customer_activity | `${target_catalog}.${target_schema}.mv_bakehouse_retail_sales_customer_activity` | yes | 22 |
| mv_bakehouse_retail_sales_sales | `${target_catalog}.${target_schema}.mv_bakehouse_retail_sales_sales` | yes | 49 |
| mv_bakehouse_retail_sales_supplier_coverage | `${target_catalog}.${target_schema}.mv_bakehouse_retail_sales_supplier_coverage` | yes | 17 |

`information_schema.tables` for the target schema lists all three as `METRIC_VIEW`, plus the materialization objects of the sales view. After this second `CREATE OR REPLACE`, the schema holds two sets of `revenue_by_month_product_country` materialization objects (two materialized views, their backing tables and two event logs): one from the earlier registration run and one from this run. They were created by the platform at registration; this session did not drop any of them (see the session summary note for the owner).

## Relationships (apply)

`hls_fde_dev.information_schema.table_constraints` for the target schema has exactly 2 rows with `constraint_type = 'RELATIONSHIP'`, equal to the names in `relationships/bakehouse_retail_sales.yml`, each on its `from` view: `sales_to_supplier_coverage_on_franchise` on `mv_bakehouse_retail_sales_sales`, `customer_activity_to_supplier_coverage_on_franchise` on `mv_bakehouse_retail_sales_customer_activity`. Details: `docs/previews/mv_relationships.md`.

## Independent value check

After this run, plain SQL on `samples.bakehouse.sales_transactions` (sum totalPrice 66471, sum quantity 22157, 3333 rows, 300 distinct customers) equals sales view `MEASURE(Revenue)` = 66471, `Units Sold` = 22157, `Transaction Count` = 3333 and customer_activity `Active Customers` = 300.

Resolved target: `docs/registration/resolved_target.json`.
