# 05 Domain / Subdomain Proposal — bakehouse_retail_sales

## Proposed domain
* Name: bakehouse_retail_sales
* Description: Point-of-sale sales of a franchised bakery chain, with its customers, franchise stores and ingredient suppliers.

## Subdomains
| subdomain | description | source tables | candidate metric views | glossary terms |
|---|---|---|---|---|
| sales | POS revenue, transactions, units, ticket and basket size, product and payment mix, store sales | samples.bakehouse.sales_transactions, samples.bakehouse.sales_franchises (shared) | mv_bakehouse_retail_sales_sales | gross_sales_revenue, transaction_count, units_sold, average_transaction_value, units_per_transaction, average_unit_price, sales_per_store, same_store_sales_growth, payment_method_mix, product_sales_mix, franchise, point_of_sale_transaction, product |
| customer | customer reach, frequency and repeat behavior by customer geography | samples.bakehouse.sales_customers | mv_bakehouse_retail_sales_customer_activity | customer, active_customers, revenue_per_customer, purchase_frequency, repeat_purchase_rate, customer_retention_rate |
| supply | supplier coverage of the franchise network and supplier approval | samples.bakehouse.sales_suppliers, samples.bakehouse.sales_franchises (shared) | mv_bakehouse_retail_sales_supplier_coverage | supplier, supplier_coverage, approved_supplier_share |

## Shared dimensions
| table | used by subdomains | home subdomain (tie-break) |
|---|---|---|
| samples.bakehouse.sales_franchises | sales, supply | sales |

Tie-break: in `02_kpi_definitions.md`, `sales_franchises` is a candidate table for Sales per Store and Same-Store Sales Growth (sales, 2 KPIs) and Supplier Coverage (supply, 1 KPI), so its home is `sales`.

## Rationale
* `sales_transactions` is the single fact table; every revenue, ticket and payment KPI in [02](02_kpi_definitions.md) uses it, so the sales subdomain owns it.
* Customer KPIs (revenue per customer, purchase frequency, repeat purchase rate) follow the customer-loyalty grouping used by retail analytics vendors ([Customer Loyalty Analytics - Shopify UK](https://www.shopify.com/uk/blog/loyalty-analytics)), and `sales_customers` carries the personal data that [03](03_regulatory_context.md) says to aggregate, so it sits in its own subdomain.
* Supplier relationships are a franchisor responsibility separate from store sales ([What is a Franchise - IFA](https://www.franchise.org/franchising-overview/what-is-a-franchise/)), and only `sales_suppliers` and the franchise-to-supplier key serve them.
* Size: about 3 metric views in total, far below `max_metric_views_per_agent` (50), so one Genie Agent covers the domain (PROJECT_MEMORY decision 1). No subdomain is likely to exceed the limit.

## Alternatives considered
* One subdomain (`sales`) for everything: simpler, but mixes customer personal data and supplier data into the sales pages, and loses the supply view the `domain_context` asks for.
* A separate `franchise_network` subdomain for `sales_franchises`: rejected because the franchise table is a dimension, not a fact; its KPIs are store sales, which belong to `sales`.

## Owner decisions needed
* [ ] Create the domain and subdomains in UC (opt-in)

## Sources
1. [15 Retail KPIs Every Business Owner Should Know - Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/) — Lightspeed
2. [Customer Loyalty Analytics: 8 Key Metrics to Track (2026) - Shopify UK](https://www.shopify.com/uk/blog/loyalty-analytics) — Shopify, 2026
3. [What is a Franchise - International Franchise Association](https://www.franchise.org/franchising-overview/what-is-a-franchise/) — IFA
