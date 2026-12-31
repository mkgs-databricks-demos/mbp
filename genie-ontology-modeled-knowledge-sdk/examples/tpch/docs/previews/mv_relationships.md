# TPC-H metric view relationships (suggest mode)

Mode: `suggest`, from `examples/tpch/sdk_config.json` `features.previews.mv_relationships` and [capabilities.json](capabilities.json) (build-2 session 73).

Why not `apply`:

* The `mv_relationships` probe is `unknown`: `check_previews` ran with `allow_ddl=False`, because the session had no owner approval for the scratch DDL probe. Only `enabled` keeps `apply`.
* The pinned SDK wheel (`sdk_version` 0.1.2) the job installs does not ship `relationships.py` (checked in the wheel's file list), and the `register_relationships` task imports it.

So the build did not apply any relationship. The `register_metric_views` job was deployed with `enable_mv_relationships` = `false`; its `check_mv_relationships` condition is false and `register_relationships` is skipped.

## Source and rendered output

* Source of truth: `examples/tpch/ontology-metric-views/relationships/tpch_supply_chain.yml` (validated against the 7 metric view YAMLs: 0 problems).
* Rendered SQL: `examples/tpch/ontology-metric-views/relationships/rendered/tpch_supply_chain.sql` (10 statements, drop-then-add, for target `dev`). Regenerate it with `relationships render-sql`; never edit by hand.

| Name | From | To | Cardinality | Join |
|---|---|---|---|---|
| revenue_to_orders_by_order_year | mv_tpch_supply_chain_revenue | mv_tpch_supply_chain_orders | many_to_many | `Order Year` |
| market_share_to_orders_by_order_year | mv_tpch_supply_chain_market_share | mv_tpch_supply_chain_orders | many_to_many | `Order Year` |
| profit_to_orders_by_order_year | mv_tpch_supply_chain_profit | mv_tpch_supply_chain_orders | many_to_many | `Order Year` |
| returns_to_orders_by_order_year | mv_tpch_supply_chain_returns | mv_tpch_supply_chain_orders | many_to_many | `Order Year` |
| profit_to_supply_cost_by_part_type | mv_tpch_supply_chain_profit | mv_tpch_supply_chain_supply_cost | many_to_many | `Part Type` |

## To move to apply

1. Re-run `check_previews(..., allow_ddl=True)` with owner approval for the scratch DDL probe; it must report `mv_relationships` = `enabled`.
2. Pin an SDK wheel that ships `relationships.py`.
3. Set `features.previews.mv_relationships` to `apply`, deploy with `--var enable_mv_relationships=true`, and run `register_metric_views`. Relationships must be re-applied after every registration run (B17 C11).
