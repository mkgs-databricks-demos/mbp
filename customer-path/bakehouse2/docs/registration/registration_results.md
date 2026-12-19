# Registration Results (bakehouse_retail_sales)

## Job run

* **Job:** `[dev matthew_giglia] register_metric_views` (id `435492760445664`)
* **Run:** `405100623786081` — **SUCCESS**
* **Started:** 2026-12-19 (epoch 1797672303265)
* **Ended:** epoch 1797672425277 (~2 min)
* **Parameter:** `enable_mv_relationships=false`
* **SDK:** installed wheel `genie_ontology_modeled_knowledge_sdk-0.2.0-py3-none-any.whl` from `/Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/releases/0.2.0/` (not vendored)

## Per-view registration

| View | Fully qualified name | YAML path | Columns | Status |
|---|---|---|---|---|
| mv_bakehouse_retail_sales_customer_activity | `${target_catalog}`.`${target_schema}`.mv_bakehouse_retail_sales_customer_activity | metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_customer_activity.yml | 15 | registered |
| mv_bakehouse_retail_sales_sales | `${target_catalog}`.`${target_schema}`.mv_bakehouse_retail_sales_sales | metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_sales.yml | 31 | registered |
| mv_bakehouse_retail_sales_supplier_coverage | `${target_catalog}`.`${target_schema}`.mv_bakehouse_retail_sales_supplier_coverage | metric_views/bakehouse_retail_sales/mv_bakehouse_retail_sales_supplier_coverage.yml | 16 | registered |

All 3 manifest.json entries registered.

## Task results

| Task | Run ID | Result | Detail |
|---|---|---|---|
| generate_manifest | 616350544303094 | SUCCESS | 3 metric views, 0 warnings |
| register_each_mv | 405997753298416 | SUCCESS | 3 iterations, all registered |
| smoke_test | 363616765377261 | SUCCESS | 3 passed, 0 failed |
| cardinality_test | 1087983840708567 | SUCCESS | 3 checked, 0 failed |
| check_mv_relationships | 902889481452980 | SUCCESS | Condition evaluated false (enable_mv_relationships=false) |
| register_relationships | 932757786258455 | SKIPPED | Excluded: conditional dependency on check_mv_relationships not met |

## Relationships

Mode `off` (`modes.mv_relationships` in `docs/previews/capabilities.json`). `register_relationships` was skipped by design. No RELATIONSHIP constraints created. See `docs/previews/mv_relationships.md`.
