# Benchmark Coverage Gaps

Open `benchmark.coverage` problems over `docs/tuning/benchmark/*.yml` and `ontology-metric-views/metric_views/*.yml`, one line per problem exactly as `benchmark.coverage` reports it (SDK 0.2.3, session 10c, wave 6, run 781914527918389). Close these during tuning under the coverage rule in `docs/tuning/benchmark_review.md`. The final tuning iteration must leave this list empty.

## Problems

metric view mv_bakehouse_retail_sales_customer_activity: measures never asked about: Repeat Customers, Repeat Customer Rate
metric view mv_bakehouse_retail_sales_customer_activity: dimensions never asked about: Transaction ID, Customer ID, Customer Continent, Transaction Year
