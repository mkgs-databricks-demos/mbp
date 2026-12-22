# Benchmark Coverage Gaps

Open `benchmark.coverage` problems over `docs/tuning/benchmark/*.yml` and `ontology-metric-views/metric_views/*.yml`, updated after iteration 1 (session 12, wave 8, run 781914527918389, SDK 0.2.3). Close these during tuning under the coverage rule in `docs/tuning/benchmark_review.md`. The final tuning iteration must leave this list empty.

## Problems

metric view mv_bakehouse_retail_sales_customer_activity: measures never asked about: Repeat Customers, Repeat Customer Rate
metric view mv_bakehouse_retail_sales_sales: measures never asked about: Active Customers, Revenue per Customer, Units per Customer, Purchase Frequency
metric view mv_bakehouse_retail_sales_supplier_coverage: measures never asked about: Approved Supplier Count, Approved Supplier Share, Franchises per Supplier
metric view mv_bakehouse_retail_sales_customer_activity: dimensions never asked about: Transaction ID, Customer ID, Customer Continent, Franchise Size, Has Supplier Record, Supplier Name, Transaction Week, Transaction Year
metric view mv_bakehouse_retail_sales_sales: dimensions never asked about: Customer State, Supplier Size, Has Supplier Record
