# TPC-H preview outputs

What each file in `examples/tpch/docs/previews/` is, and which session wrote it. Consolidated recommendations, feature modes and owner actions: [RECOMMENDATIONS.md](RECOMMENDATIONS.md).

* [capabilities.json](capabilities.json): session 73, `previews.check_previews` probes and resolved modes (requested, effective, probe, detail) for every preview feature; no workspace ids.
* [mv_relationships.md](mv_relationships.md): session 73, suggest-mode output for metric view relationships (5 relationships, rendered SQL location, why not `apply`, steps to apply).
* [pages_publish.md](pages_publish.md): session 75, the 23 DRAFT TPC-H pages to publish, grants needed and a certification suggestion (`pages.render_publish_preview`).
* [subagents.md](subagents.md): session 74, sub-agent router preview and plan result (0 routers: one agent) with the manual attach checklist.
* [wikis/README.md](wikis/README.md): session 76, wikis mode, the 7 drafted metric views and how to apply.
* [wikis/mv_tpch_supply_chain_fulfillment.md](wikis/mv_tpch_supply_chain_fulfillment.md): session 76, wiki draft (`wikis.draft_wikis`) for the fulfillment metric view.
* [wikis/mv_tpch_supply_chain_market_share.md](wikis/mv_tpch_supply_chain_market_share.md): session 76, wiki draft for the market share metric view.
* [wikis/mv_tpch_supply_chain_orders.md](wikis/mv_tpch_supply_chain_orders.md): session 76, wiki draft for the orders metric view.
* [wikis/mv_tpch_supply_chain_profit.md](wikis/mv_tpch_supply_chain_profit.md): session 76, wiki draft for the profit metric view.
* [wikis/mv_tpch_supply_chain_returns.md](wikis/mv_tpch_supply_chain_returns.md): session 76, wiki draft for the returns metric view.
* [wikis/mv_tpch_supply_chain_revenue.md](wikis/mv_tpch_supply_chain_revenue.md): session 76, wiki draft for the revenue metric view.
* [wikis/mv_tpch_supply_chain_supply_cost.md](wikis/mv_tpch_supply_chain_supply_cost.md): session 76, wiki draft for the supply cost metric view.
* [RECOMMENDATIONS.md](RECOMMENDATIONS.md): session 79, feature modes, downgrades, owner actions and the local metric view count.
* [README.md](README.md): session 79, this index.

Related outputs outside this folder: `examples/tpch/docs/tuning/query_time_joins.md` (session 77, query-time join examples), `examples/tpch/docs/dashboards/dashboard_probe.md` (session 74) and [local_mv_backlog.md](../recommendations/local_mv_backlog.md) (session 79).
