# Query-time joins: tpch_supply_chain

Query-time joins between metric views are Beta (DBR 19+); every measure is read with MEASURE(). A metric view with one_to_many YAML joins is never a query-time-join input.

Example SQL per relationship of `relationships/<domain>.yml`. In `apply` the examples are added to the agent's `.geniespace.json` (`example_question_sqls`); the candidate questions are `type:cross_view` benchmark questions, scored separately.

> Session 77 (build 2, B24): generated with `benchmark.query_time_join_examples` from `examples/tpch/ontology-metric-views/relationships/tpch_supply_chain.yml` and rendered with `render_query_time_joins_md`. Written here because `docs/previews/` is not owned by session 77. Checks: `check_query_time_join_sql` found 0 problems, and `EXPLAIN` of all 5 rendered statements on the bundle warehouse SUCCEEDED with no planning error.

| Relationship | From | To | Candidate question | Status |
|---|---|---|---|---|
| market_share_to_orders_by_order_year | mv_tpch_supply_chain_market_share | mv_tpch_supply_chain_orders | What are Line Item Count and Average Order Total by Order Year? | example |
| profit_to_orders_by_order_year | mv_tpch_supply_chain_profit | mv_tpch_supply_chain_orders | What are Cost of Goods Sold and Average Order Total by Order Year? | example |
| profit_to_supply_cost_by_part_type | mv_tpch_supply_chain_profit | mv_tpch_supply_chain_supply_cost | What are Cost of Goods Sold and Available Quantity by Part Type? | example |
| returns_to_orders_by_order_year | mv_tpch_supply_chain_returns | mv_tpch_supply_chain_orders | What are Line Item Count and Average Order Total by Order Year? | example |
| revenue_to_orders_by_order_year | mv_tpch_supply_chain_revenue | mv_tpch_supply_chain_orders | What are Average Discount and Average Order Total by Order Year? | example |

## market_share_to_orders_by_order_year

Candidate benchmark question: What are Line Item Count and Average Order Total by Order Year?
Tags: `type:cross_view`, `view:mv_tpch_supply_chain_market_share`, `view:mv_tpch_supply_chain_orders`

```sql
SELECT f.`Order Year`, f.`Line Item Count` AS `Line Item Count`, t.`Average Order Total` AS `Average Order Total`
FROM (
  SELECT `Order Year`, MEASURE(`Line Item Count`) AS `Line Item Count`
  FROM ${target_catalog}.${target_schema}.`mv_tpch_supply_chain_market_share`
  GROUP BY ALL
) AS f
JOIN (
  SELECT `Order Year`, MEASURE(`Average Order Total`) AS `Average Order Total`
  FROM ${target_catalog}.${target_schema}.`mv_tpch_supply_chain_orders`
  GROUP BY ALL
) AS t ON f.`Order Year` = t.`Order Year`
ORDER BY ALL
```

## profit_to_orders_by_order_year

Candidate benchmark question: What are Cost of Goods Sold and Average Order Total by Order Year?
Tags: `type:cross_view`, `view:mv_tpch_supply_chain_profit`, `view:mv_tpch_supply_chain_orders`

```sql
SELECT f.`Order Year`, f.`Cost of Goods Sold` AS `Cost of Goods Sold`, t.`Average Order Total` AS `Average Order Total`
FROM (
  SELECT `Order Year`, MEASURE(`Cost of Goods Sold`) AS `Cost of Goods Sold`
  FROM ${target_catalog}.${target_schema}.`mv_tpch_supply_chain_profit`
  GROUP BY ALL
) AS f
JOIN (
  SELECT `Order Year`, MEASURE(`Average Order Total`) AS `Average Order Total`
  FROM ${target_catalog}.${target_schema}.`mv_tpch_supply_chain_orders`
  GROUP BY ALL
) AS t ON f.`Order Year` = t.`Order Year`
ORDER BY ALL
```

## profit_to_supply_cost_by_part_type

Candidate benchmark question: What are Cost of Goods Sold and Available Quantity by Part Type?
Tags: `type:cross_view`, `view:mv_tpch_supply_chain_profit`, `view:mv_tpch_supply_chain_supply_cost`

```sql
SELECT f.`Part Type`, f.`Cost of Goods Sold` AS `Cost of Goods Sold`, t.`Available Quantity` AS `Available Quantity`
FROM (
  SELECT `Part Type`, MEASURE(`Cost of Goods Sold`) AS `Cost of Goods Sold`
  FROM ${target_catalog}.${target_schema}.`mv_tpch_supply_chain_profit`
  GROUP BY ALL
) AS f
JOIN (
  SELECT `Part Type`, MEASURE(`Available Quantity`) AS `Available Quantity`
  FROM ${target_catalog}.${target_schema}.`mv_tpch_supply_chain_supply_cost`
  GROUP BY ALL
) AS t ON f.`Part Type` = t.`Part Type`
ORDER BY ALL
```

## returns_to_orders_by_order_year

Candidate benchmark question: What are Line Item Count and Average Order Total by Order Year?
Tags: `type:cross_view`, `view:mv_tpch_supply_chain_returns`, `view:mv_tpch_supply_chain_orders`

```sql
SELECT f.`Order Year`, f.`Line Item Count` AS `Line Item Count`, t.`Average Order Total` AS `Average Order Total`
FROM (
  SELECT `Order Year`, MEASURE(`Line Item Count`) AS `Line Item Count`
  FROM ${target_catalog}.${target_schema}.`mv_tpch_supply_chain_returns`
  GROUP BY ALL
) AS f
JOIN (
  SELECT `Order Year`, MEASURE(`Average Order Total`) AS `Average Order Total`
  FROM ${target_catalog}.${target_schema}.`mv_tpch_supply_chain_orders`
  GROUP BY ALL
) AS t ON f.`Order Year` = t.`Order Year`
ORDER BY ALL
```

## revenue_to_orders_by_order_year

Candidate benchmark question: What are Average Discount and Average Order Total by Order Year?
Tags: `type:cross_view`, `view:mv_tpch_supply_chain_revenue`, `view:mv_tpch_supply_chain_orders`

```sql
SELECT f.`Order Year`, f.`Average Discount` AS `Average Discount`, t.`Average Order Total` AS `Average Order Total`
FROM (
  SELECT `Order Year`, MEASURE(`Average Discount`) AS `Average Discount`
  FROM ${target_catalog}.${target_schema}.`mv_tpch_supply_chain_revenue`
  GROUP BY ALL
) AS f
JOIN (
  SELECT `Order Year`, MEASURE(`Average Order Total`) AS `Average Order Total`
  FROM ${target_catalog}.${target_schema}.`mv_tpch_supply_chain_orders`
  GROUP BY ALL
) AS t ON f.`Order Year` = t.`Order Year`
ORDER BY ALL
```
