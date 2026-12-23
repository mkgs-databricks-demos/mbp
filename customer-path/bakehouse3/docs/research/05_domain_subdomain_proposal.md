# 05 Domain / Subdomain Proposal — bakehouse_retail_sales

## Proposed domain
* Name: bakehouse_retail_sales
* Description: Point-of-sale sales of baked goods at franchise locations, with the customers who buy and the suppliers who serve each franchise.

## Subdomains
| subdomain | description | source tables | candidate metric views | glossary terms |
|---|---|---|---|---|
| sales | Transaction revenue, units, ticket, basket, price, product and payment mix, location productivity and growth | samples.bakehouse.sales_transactions, samples.bakehouse.sales_franchises (shared) | mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_franchise_performance | Sales Transaction, Revenue, Units Sold, Unit Price, Average Transaction Value, Units per Transaction, Average Unit Price, Product Mix, Payment Method, Payment Mix Share, Payment Card Number, Franchise, Franchise Size, Franchise Sales per Location, Revenue Growth, Same-Store Sales Growth |
| customer | Customer counts, frequency, repeat behavior and customer geography | samples.bakehouse.sales_customers | mv_bakehouse_retail_sales_customer_activity | Customer, Active Customers, Purchase Frequency, Repeat Customer Rate |
| supply | Supplier attributes, ingredient, approval and franchise coverage, sales attributed to suppliers | samples.bakehouse.sales_suppliers, samples.bakehouse.sales_franchises (shared) | mv_bakehouse_retail_sales_supplier_coverage | Supplier, Ingredient, Approved Supplier, Supplier Coverage |

## Shared dimensions
| table | used by subdomains | home subdomain (tie-break) |
|---|---|---|
| samples.bakehouse.sales_franchises | sales, supply | sales |

Tie-break: 13 of the 16 KPIs in `02_kpi_definitions.md` that slice by franchise belong to sales; supply uses it for Supplier Coverage and Sales by Supplier.

## Rationale
The split follows the stakeholder groups in [01 Domain Overview](01_domain_overview.md): franchisor, field and franchisee sales reporting; marketing customer analysis ([Leveraging Data Analytics for Franchise Growth - Franchise Business Review](https://tour.franchisebusinessreview.com/posts/leveraging-data-analytics-for-franchise-growth/)); and procurement use of product consumption and supplier data ([Data-Driven Growth - IFA](https://www.franchise.org/2019/07/data-driven-growth-dont-wing-it/)). `sales_transactions` is the only fact table; customer KPIs aggregate it by `customerID` and supply KPIs reach it through `sales_franchises.supplierID`. With about 4 candidate metric views the domain is far below `max_metric_views_per_agent` (50), so one Genie Agent covers all subdomains.

## Alternatives considered
* Single `sales` subdomain: simpler, but hides the supplier and customer personas and their glossary pages.
* Separate `franchise` subdomain for locations: rejected because location is a dimension of sales KPIs, not its own business process.

## Owner decisions needed
* [ ] Create the domain and subdomains in UC (opt-in)
* [x] Confirm `customer` subdomain may use `gender` as a dimension (see 03): approved by the owner on 2026-12-23 (Customer Gender, `docs/tuning/tuning_plan_07.md`)

## Sources
1. [Leveraging Data Analytics for Franchise Growth](https://tour.franchisebusinessreview.com/posts/leveraging-data-analytics-for-franchise-growth/) — Franchise Business Review
2. [Data-Driven Growth: Don't 'Wing it'](https://www.franchise.org/2019/07/data-driven-growth-dont-wing-it/) — International Franchise Association, 2019
3. [15 Most Important Restaurant Franchise KPIs](https://www.franconnect.com/15-most-important-restaurant-franchise-kpis/) — FranConnect
