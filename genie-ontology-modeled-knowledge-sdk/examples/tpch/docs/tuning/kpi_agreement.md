# TPC-H KPI Agreement (B28, build 2, session 77)

Compares each KPI (counter) tile on the TPC-H companion dashboard's Overview page with the answer of the SDK's own agent `tpch_supply_chain_agent` to the question tagged `tile:<widget name>` in [kpi_tile_questions.yml](kpi_tile_questions.yml). The tile query runs read-only on the bundle warehouse. Per D6, the question is asked of the SDK agent and never of the dashboard's auto-created Genie space.

* Dashboard: rendered dev `.lvdash.json` (`examples/tpch/ontology-genie-agents/.rendered/tpch_supply_chain.lvdash.json`), deployed and published in this run (2026-12-18 13:30 UTC). It has 7 counter tiles from `benchmark.kpi_tiles`.
* Call: `benchmark.kpi_agreement(dashboard, agent, ws, warehouse_id, questions=kpi_tile_questions)` gave 0 mismatches. `kpi_agreement` only keeps values for mismatches, so the values below come from a second pass with the same tile SQL and the same agent question and tolerance (`matches_expected`).

| Tile | Measure | Question id | Dashboard value | Agent value | Match | Error |
|---|---|---|---|---|---|---|
| kpi_tpch_supply_chain_fulfillment | Line Item Count | k01 | 29999795 | 29999795 | yes | |
| kpi_tpch_supply_chain_market_share | Market Volume | k02 | 1089835179247.2155 | 1089835179247.2155 | yes | |
| kpi_tpch_supply_chain_orders | Order Count | k03 | 7500000 | 7500000 | yes | |
| kpi_tpch_supply_chain_profit | Revenue | k04 | 1089835179247.2155 | 1089835179247.2155 | yes | |
| kpi_tpch_supply_chain_returns | Returned Revenue | k05 | 269147687267.2029 | 269147687267.2029 | yes | |
| kpi_tpch_supply_chain_revenue | Gross Sales | k06 | 1147191013439.20 | 1147191013439.20 | yes | |
| kpi_tpch_supply_chain_supply_cost | Offer Count | k07 | 4000000 | 4000000 | yes | |

**Rate:** `kpi_agreement_rate(7, [])` = **1.0** (7 of 7 tiles match). The target `KPI_AGREEMENT_TARGET` is 0.95, so the target is **met**. No tiles use local `dash_` measures, so there are no backlog rows.

Note: all seven tiles are ungrouped all-time totals. This check shows the agent and the dashboard agree on each view's headline measure. It does not test filtered or grouped tiles.
