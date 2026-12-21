# Metric View Registration Dry Run: bakehouse3

Run: 2026-12-21T00:28:13Z.

Each view was registered under a scratch name in the SDK schema (`CREATE OR REPLACE VIEW ... WITH METRICS LANGUAGE YAML`), queried once (one dimension, every measure with `MEASURE()`, `LIMIT 1`) and dropped. Materialization blocks were removed for the dry run (they create a pipeline that `DROP VIEW` leaves behind); rule MV007 checks them statically.

Result: 3 pass, 0 error, 3 total.

| Metric view | Result | Stage | Scratch view dropped | Error |
|---|---|---|---|---|
| mv_bakehouse_retail_sales_customer_activity | pass | - | yes | - |
| mv_bakehouse_retail_sales_sales | pass | - | yes | - |
| mv_bakehouse_retail_sales_supplier_coverage | pass | - | yes | - |
