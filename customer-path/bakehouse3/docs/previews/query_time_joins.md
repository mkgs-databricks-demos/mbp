# Query-time joins: bakehouse_retail_sales

Query-time joins between metric views are Beta (DBR 19+); every measure is read with MEASURE(). A metric view with one_to_many YAML joins is never a query-time-join input.

Example SQL per relationship of `relationships/<domain>.yml`. In `apply` the examples are added to the agent's `.geniespace.json` (`example_question_sqls`); the candidate questions are `type:cross_view` benchmark questions, scored separately.

| Relationship | From | To | Candidate question | Status |
|---|---|---|---|---|
| customer_activity_to_supplier_coverage_on_franchise | mv_bakehouse_retail_sales_customer_activity | mv_bakehouse_retail_sales_supplier_coverage | What are Active Customers and Franchise Count by Franchise ID? | example |
| sales_to_supplier_coverage_on_franchise | mv_bakehouse_retail_sales_sales | mv_bakehouse_retail_sales_supplier_coverage | What are Average Transaction Value and Franchise Count by Franchise ID? | example |

## customer_activity_to_supplier_coverage_on_franchise

Candidate benchmark question: What are Active Customers and Franchise Count by Franchise ID?
Tags: `type:cross_view`, `view:mv_bakehouse_retail_sales_customer_activity`, `view:mv_bakehouse_retail_sales_supplier_coverage`

```sql
SELECT f.`Franchise ID`, f.`Active Customers` AS `Active Customers`, t.`Franchise Count` AS `Franchise Count`
FROM (
  SELECT `Franchise ID`, MEASURE(`Active Customers`) AS `Active Customers`
  FROM ${target_catalog}.${target_schema}.`mv_bakehouse_retail_sales_customer_activity`
  GROUP BY ALL
) AS f
JOIN (
  SELECT `Franchise ID`, MEASURE(`Franchise Count`) AS `Franchise Count`
  FROM ${target_catalog}.${target_schema}.`mv_bakehouse_retail_sales_supplier_coverage`
  GROUP BY ALL
) AS t ON f.`Franchise ID` = t.`Franchise ID`
ORDER BY ALL
```

## sales_to_supplier_coverage_on_franchise

Candidate benchmark question: What are Average Transaction Value and Franchise Count by Franchise ID?
Tags: `type:cross_view`, `view:mv_bakehouse_retail_sales_sales`, `view:mv_bakehouse_retail_sales_supplier_coverage`

```sql
SELECT f.`Franchise ID`, f.`Average Transaction Value` AS `Average Transaction Value`, t.`Franchise Count` AS `Franchise Count`
FROM (
  SELECT `Franchise ID`, MEASURE(`Average Transaction Value`) AS `Average Transaction Value`
  FROM ${target_catalog}.${target_schema}.`mv_bakehouse_retail_sales_sales`
  GROUP BY ALL
) AS f
JOIN (
  SELECT `Franchise ID`, MEASURE(`Franchise Count`) AS `Franchise Count`
  FROM ${target_catalog}.${target_schema}.`mv_bakehouse_retail_sales_supplier_coverage`
  GROUP BY ALL
) AS t ON f.`Franchise ID` = t.`Franchise ID`
ORDER BY ALL
```

