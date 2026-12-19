# Metric View Registration Dry Run: bakehouse2

Run: 2026-12-19T09:14:06Z.

Each view was registered under a scratch name in the SDK schema (`CREATE OR REPLACE VIEW ... WITH METRICS LANGUAGE YAML`), queried once (one dimension, every measure with `MEASURE()`, `LIMIT 1`) and dropped. Materialization blocks were removed for the dry run (they create a pipeline that `DROP VIEW` leaves behind); rule MV007 checks them statically.

Result: 3 pass, 0 error, 3 total.

| Metric view | Result | Stage | Scratch view dropped | Error |
|---|---|---|---|---|
| mv_bakehouse_retail_sales_customer_activity | pass | - | yes | - |
| mv_bakehouse_retail_sales_sales | pass | - | yes | - |
| mv_bakehouse_retail_sales_supplier_coverage | pass | - | yes | - |

Run context: `gos-mv-dry-run run metric_views --catalog hls_fde_dev --schema dev_matthew_giglia_ontology_sdk --project bakehouse2 --warehouse-id 24087b85239cacac` with params `source_catalog=samples`, `source_schema=bakehouse`, `target_catalog=hls_fde_dev`, `target_schema=bakehouse2_ontology` (SDK 0.2.0 wheel).

History: the first run (2026-12-19T09:13:30Z) failed `mv_bakehouse_retail_sales_supplier_coverage` at the query stage with `DIVIDE_BY_ZERO` (`Supplier Coverage` and `Approved Supplier Share` divide by `Supplier Count`, which is 0 for franchises without a supplier record). Both measures now use `TRY_DIVIDE`; the rerun above passed. All scratch views of both runs were dropped by the tool.

Post-check: `hls_fde_dev.information_schema.tables` has 0 tables matching `scratch_bakehouse2_%` in `dev_matthew_giglia_ontology_sdk`.
