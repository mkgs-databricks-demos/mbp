-- GENERATED from relationships/tpch_supply_chain.yml by relationships.render_sql; do not edit by hand.
-- Mode: suggest (features.previews.mv_relationships). NOT applied by the build; review before running.
-- Target: dev (hls_fde_dev.dev_matthew_giglia_ontology). Re-run after every registration run:
-- CREATE OR REPLACE VIEW drops a replaced source's relationships (B17 C11).
-- 5 relationships, 10 statements (drop-then-add, idempotent). UC metric view relationships are Beta.

ALTER VIEW `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_market_share` DROP CONSTRAINT IF EXISTS market_share_to_orders_by_order_year;
ALTER VIEW `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_market_share` ADD CONSTRAINT market_share_to_orders_by_order_year MANY TO MANY RELATIONSHIP TO `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_orders` ON mv_tpch_supply_chain_market_share.`Order Year` = mv_tpch_supply_chain_orders.`Order Year`;
ALTER VIEW `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_profit` DROP CONSTRAINT IF EXISTS profit_to_orders_by_order_year;
ALTER VIEW `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_profit` ADD CONSTRAINT profit_to_orders_by_order_year MANY TO MANY RELATIONSHIP TO `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_orders` ON mv_tpch_supply_chain_profit.`Order Year` = mv_tpch_supply_chain_orders.`Order Year`;
ALTER VIEW `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_profit` DROP CONSTRAINT IF EXISTS profit_to_supply_cost_by_part_type;
ALTER VIEW `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_profit` ADD CONSTRAINT profit_to_supply_cost_by_part_type MANY TO MANY RELATIONSHIP TO `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_supply_cost` ON mv_tpch_supply_chain_profit.`Part Type` = mv_tpch_supply_chain_supply_cost.`Part Type`;
ALTER VIEW `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_returns` DROP CONSTRAINT IF EXISTS returns_to_orders_by_order_year;
ALTER VIEW `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_returns` ADD CONSTRAINT returns_to_orders_by_order_year MANY TO MANY RELATIONSHIP TO `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_orders` ON mv_tpch_supply_chain_returns.`Order Year` = mv_tpch_supply_chain_orders.`Order Year`;
ALTER VIEW `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_revenue` DROP CONSTRAINT IF EXISTS revenue_to_orders_by_order_year;
ALTER VIEW `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_revenue` ADD CONSTRAINT revenue_to_orders_by_order_year MANY TO MANY RELATIONSHIP TO `hls_fde_dev`.`dev_matthew_giglia_ontology`.`mv_tpch_supply_chain_orders` ON mv_tpch_supply_chain_revenue.`Order Year` = mv_tpch_supply_chain_orders.`Order Year`;
