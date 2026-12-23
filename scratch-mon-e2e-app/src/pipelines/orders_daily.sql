-- orders_daily: daily order counts and totals from orders_raw (session 03, wave 1).
-- ${catalog} and ${schema} come from the pipeline configuration (resources/pipeline.pipeline.yml).
CREATE OR REFRESH MATERIALIZED VIEW orders_daily
COMMENT 'Daily order count and total amount aggregated from orders_raw.'
AS
SELECT
  DATE(order_ts) AS order_date,
  COUNT(*) AS order_count,
  SUM(amount) AS total_amount
FROM ${catalog}.${schema}.orders_raw
GROUP BY DATE(order_ts);
