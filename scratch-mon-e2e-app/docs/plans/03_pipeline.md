# 03 Pipeline Code (wave 1)

Author a one-table Lakeflow Spark Declarative Pipeline. Do not deploy or run it.

## Tasks

1. Create `scratch-mon-e2e-app/src/pipelines/orders_daily.sql`: one materialized view `orders_daily` that reads `${catalog}.${schema}.orders_raw` and groups by `DATE(order_ts)` into `order_date`, `order_count` (COUNT(*)) and `total_amount` (SUM(amount)), matching the columns in INDEX.md. Reference the source table by its full name built from the pipeline configuration (`catalog`, `schema`).
2. Create `scratch-mon-e2e-app/resources/pipeline.pipeline.yml` with resource key `scratch_mon_e2e_pipeline`: `serverless: true`, `catalog: ${var.catalog}`, `schema: ${var.schema}`, the SQL file above as its only library, and `configuration` entries `catalog` and `schema` set from the bundle variables.

## Done when

`databricks bundle validate --strict --target dev` passes from `scratch-mon-e2e-app` with the pipeline resource present (record it as a check).
