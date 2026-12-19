# Metric view relationships preview (bakehouse_retail_sales)

Mode: `off` (`modes.mv_relationships` in `docs/previews/capabilities.json`; requested `off`, source `override`; DDL probe not run).

In `off` mode, session 06 does nothing for relationships:

* The bundle was deployed and the job run with `enable_mv_relationships=false`, so the condition task `check_mv_relationships` skips `register_relationships`. No RELATIONSHIP constraint was created.
* `ontology-metric-views/relationships/rendered/*.sql` was not rendered.

The source file `ontology-metric-views/relationships/bakehouse_retail_sales.yml` (session 05) declares 2 relationships, kept for a later `suggest` / `apply` run:

| Name | From -> To | Cardinality | Using |
|---|---|---|---|
| sales_to_supplier_coverage_by_franchise | mv_bakehouse_retail_sales_sales -> mv_bakehouse_retail_sales_supplier_coverage | many_to_one | Franchise ID |
| customer_activity_to_supplier_coverage_by_franchise | mv_bakehouse_retail_sales_customer_activity -> mv_bakehouse_retail_sales_supplier_coverage | many_to_one | Franchise ID |

To enable: re-run `check_previews(allow_ddl=True)` so the DDL probe resolves the preview, set `mv_relationships` to `suggest` or `apply` (apply needs the preview enabled and DBR 19+ or a SQL warehouse), then re-run session 06.
