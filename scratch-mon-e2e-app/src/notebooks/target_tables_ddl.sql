-- Target table DDL for scratch-mon-e2e-app (session 02, wave 1).
-- Columns follow docs/plans/INDEX.md (shared with session 03). Not executed by the build.

CREATE TABLE IF NOT EXISTS hls_fde_dev.scratch_gbw_mon_e2e.orders_raw (
  order_id BIGINT,
  amount DOUBLE,
  order_ts TIMESTAMP
)
COMMENT 'Raw order events for the scratch-mon-e2e-app test bundle: one row per order.';

CREATE TABLE IF NOT EXISTS hls_fde_dev.scratch_gbw_mon_e2e.orders_daily (
  order_date DATE,
  order_count BIGINT,
  total_amount DOUBLE
)
COMMENT 'Daily order rollup for the scratch-mon-e2e-app test bundle: order count and total amount per order date.';
