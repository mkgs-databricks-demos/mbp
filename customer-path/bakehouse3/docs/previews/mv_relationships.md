# Metric View Relationships (preview, B23)

Mode: **suggest** (`docs/previews/capabilities.json` `modes.mv_relationships`; `apply` was requested but the DDL probe was not run, so it resolved to suggest).

Source: `ontology-metric-views/relationships/bakehouse_retail_sales.yml` (`relationships validate` exit 0: 2 relationships, 0 errors).
Rendered SQL: `ontology-metric-views/relationships/rendered/bakehouse_retail_sales.sql` (tokenized with `${target_catalog}.${target_schema}`).

| Name | From -> To | Cardinality | On | Source |
| --- | --- | --- | --- | --- |
| sales_to_supplier_coverage_on_franchise | mv_bakehouse_retail_sales_sales -> mv_bakehouse_retail_sales_supplier_coverage | many_to_one | `Franchise ID` = `Franchise ID` | eda |
| customer_activity_to_supplier_coverage_on_franchise | mv_bakehouse_retail_sales_customer_activity -> mv_bakehouse_retail_sales_supplier_coverage | many_to_one | `Franchise ID` = `Franchise ID` | eda |

No constraint was created: the job ran with `enable_mv_relationships=false`, `register_relationships` was skipped, and `information_schema.table_constraints` for the target schema returns 0 rows.

What `apply` needs: the mv_relationships preview enabled for the workspace, a re-run of `previews.check_previews(allow_ddl=True)` so the probe resolves to enabled, DBR 19+ or a SQL warehouse, and `mode: apply`; then redeploy with `--var enable_mv_relationships=true` and re-run `register_metric_views`.
