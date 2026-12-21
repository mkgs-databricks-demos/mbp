# Metric View Relationships (preview, B23)

Mode: **apply** (`docs/previews/capabilities.json` `modes.mv_relationships`; DDL probe `enabled`: added and dropped a relationship on scratch metric views).

Source: `ontology-metric-views/relationships/bakehouse_retail_sales.yml` (`relationships validate` exit 0: 2 relationships, 0 errors).
Rendered SQL: `ontology-metric-views/relationships/rendered/bakehouse_retail_sales.sql` (tokenized with `${target_catalog}.${target_schema}`).

| Name | From -> To | Cardinality | On | Source |
| --- | --- | --- | --- | --- |
| sales_to_supplier_coverage_on_franchise | mv_bakehouse_retail_sales_sales -> mv_bakehouse_retail_sales_supplier_coverage | many_to_one | `Franchise ID` = `Franchise ID` | eda |
| customer_activity_to_supplier_coverage_on_franchise | mv_bakehouse_retail_sales_customer_activity -> mv_bakehouse_retail_sales_supplier_coverage | many_to_one | `Franchise ID` = `Franchise ID` | eda |

## Apply result (build run 457528214461507)

* Deployed with `--var enable_mv_relationships=true`; `register_metric_views` run 850403490198303 SUCCESS; `check_mv_relationships` outcome true; `register_relationships` (task run 337098114497162) SUCCESS.
* Notebook exit summary: `status` applied, `relationships` 2, `statements` 4 (DROP CONSTRAINT IF EXISTS + ADD per relationship), `verified` 2, `missing` [], `wrong_view` [], `unmanaged` [], `failed` [], SDK 0.2.3 from the wheel.
* `information_schema.table_constraints` (`constraint_type = 'RELATIONSHIP'`) for the target schema: exactly `sales_to_supplier_coverage_on_franchise` on `mv_bakehouse_retail_sales_sales` and `customer_activity_to_supplier_coverage_on_franchise` on `mv_bakehouse_retail_sales_customer_activity`, the same set as the relationship file, each on its `from` view.
* Because `CREATE OR REPLACE VIEW` removes relationships of a replaced view, the deployed job default now re-applies them after every registration run.
