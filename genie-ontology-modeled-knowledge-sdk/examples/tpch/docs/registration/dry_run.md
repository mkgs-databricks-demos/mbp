# Metric View Registration Dry Run: tpch

Run: 2026-12-15T14:00:38Z. Build-2 run 605072441871957, session 61; source tokens samples / tpch.

Each view was registered under a scratch name in the SDK schema (`CREATE OR REPLACE VIEW ... WITH METRICS LANGUAGE YAML`), queried once (one dimension, every measure with `MEASURE()`, `LIMIT 1`) and dropped. Materialization blocks were removed for the dry run (they create a pipeline that `DROP VIEW` leaves behind); rule MV007 checks them statically.

Result: 7 pass, 0 error, 7 total.

| Metric view | Result | Stage | Scratch view dropped | Error |
|---|---|---|---|---|
| mv_tpch_supply_chain_fulfillment | pass | - | yes | - |
| mv_tpch_supply_chain_market_share | pass | - | yes | - |
| mv_tpch_supply_chain_orders | pass | - | yes | - |
| mv_tpch_supply_chain_profit | pass | - | yes | - |
| mv_tpch_supply_chain_returns | pass | - | yes | - |
| mv_tpch_supply_chain_revenue | pass | - | yes | - |
| mv_tpch_supply_chain_supply_cost | pass | - | yes | - |

After the run, `information_schema.tables` in the SDK schema had no `scratch_tpch_*` view.
