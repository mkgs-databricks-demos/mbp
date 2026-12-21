-- Rendered by session 06 (wave 3) with: python -m genie_ontology_modeled_knowledge_sdk.relationships render-sql
--   ontology-metric-views/relationships/bakehouse_retail_sales.yml --catalog <catalog> --schema <schema>
-- Source of truth: ontology-metric-views/relationships/bakehouse_retail_sales.yml. Do not edit by hand; regenerate.
-- Mode: apply (constraints re-applied by the register_relationships job task after every registration run). Tokens ${target_catalog}.${target_schema} replace the resolved catalog and schema.
ALTER VIEW ${target_catalog}.${target_schema}.`mv_bakehouse_retail_sales_customer_activity` DROP CONSTRAINT IF EXISTS customer_activity_to_supplier_coverage_on_franchise;
ALTER VIEW ${target_catalog}.${target_schema}.`mv_bakehouse_retail_sales_customer_activity` ADD CONSTRAINT customer_activity_to_supplier_coverage_on_franchise MANY TO ONE RELATIONSHIP TO ${target_catalog}.${target_schema}.`mv_bakehouse_retail_sales_supplier_coverage` ON mv_bakehouse_retail_sales_customer_activity.`Franchise ID` = mv_bakehouse_retail_sales_supplier_coverage.`Franchise ID`;
ALTER VIEW ${target_catalog}.${target_schema}.`mv_bakehouse_retail_sales_sales` DROP CONSTRAINT IF EXISTS sales_to_supplier_coverage_on_franchise;
ALTER VIEW ${target_catalog}.${target_schema}.`mv_bakehouse_retail_sales_sales` ADD CONSTRAINT sales_to_supplier_coverage_on_franchise MANY TO ONE RELATIONSHIP TO ${target_catalog}.${target_schema}.`mv_bakehouse_retail_sales_supplier_coverage` ON mv_bakehouse_retail_sales_sales.`Franchise ID` = mv_bakehouse_retail_sales_supplier_coverage.`Franchise ID`;
