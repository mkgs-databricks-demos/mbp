# 02 KPI Definitions — bakehouse_retail_sales

## Summary
Standard retail and franchise sales KPIs with formulas, mapped to the bakehouse source columns. Ticket, basket and price KPIs come from retail POS guides ([Shopify](https://www.shopify.com/sg/blog/average-transaction-value); [Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/)), customer KPIs from retention guides ([Shopify](https://www.shopify.com/id/blog/customer-retention-strategies)), and growth KPIs from finance definitions and SEC filings ([CFI](https://corporatefinanceinstitute.com/resources/accounting/same-store-sales/)). Three KPIs are proxies because the data has no store open date, no annualization window and no published supplier-coverage standard.

## Findings

| kpi | formula | numerator | denominator | grain | time_period | source | candidate_tables | proxy |
|---|---|---|---|---|---|---|---|---|
| Revenue | sum(totalPrice) | sum(totalPrice) | - | any slice | day/month/quarter/year (dateTime) | [Shopify AOV](https://www.shopify.com/blog/average-order-value) | samples.bakehouse.sales_transactions | no |
| Units Sold | sum(quantity) | sum(quantity) | - | any slice | day/month/quarter/year | [Lightspeed Retail KPIs](https://www.lightspeedhq.com/blog/retail-kpi/) | samples.bakehouse.sales_transactions | no |
| Transaction Count | count(distinct transactionID) | count(distinct transactionID) | - | any slice | day/month/quarter/year | [Toast Sales Reports](https://support.toasttab.com/en/article/Sales-Reports-Overview) | samples.bakehouse.sales_transactions | no |
| Average Transaction Value | revenue / transactions | sum(totalPrice) | count(distinct transactionID) | franchise, product, city, country | same period for both | [Shopify ATV](https://www.shopify.com/sg/blog/average-transaction-value) | samples.bakehouse.sales_transactions | no |
| Units per Transaction | units / transactions | sum(quantity) | count(distinct transactionID) | franchise, city, country | same period | [Lightspeed Retail KPIs](https://www.lightspeedhq.com/blog/retail-kpi/) | samples.bakehouse.sales_transactions | no |
| Average Unit Price | revenue / units | sum(totalPrice) | sum(quantity) | product, franchise | same period | [Lightspeed Retail KPIs](https://www.lightspeedhq.com/blog/retail-kpi/) | samples.bakehouse.sales_transactions | no |
| Product Mix Share | product revenue / total revenue | sum(totalPrice) for product | sum(totalPrice) all products in slice | product x franchise/geo | same period | [FranConnect Franchise KPIs](https://www.franconnect.com/15-most-important-restaurant-franchise-kpis/) | samples.bakehouse.sales_transactions | no |
| Payment Mix Share | transactions by method / all transactions | count(distinct transactionID) where paymentMethod = m | count(distinct transactionID) | paymentMethod x franchise/geo | same period | [Toast Sales Reports](https://support.toasttab.com/en/article/Sales-Reports-Overview) | samples.bakehouse.sales_transactions | no |
| Franchise Sales per Location | revenue / locations | sum(totalPrice) | count(distinct franchiseID) | system, country, city, size | observed period | [QSR Magazine AUV](https://www.qsrmagazine.com/story/these-20-fast-food-chains-earn-the-most-per-restaurant/) | samples.bakehouse.sales_transactions, samples.bakehouse.sales_franchises | yes: over the observed period, not annualized AUV; only franchises with sales |
| Revenue Growth | (rev_p - rev_p-1) / rev_p-1 | rev_p - rev_p-1 | rev_p-1 | any slice | month/quarter/year over prior | [CFI Same-Store Sales](https://corporatefinanceinstitute.com/resources/accounting/same-store-sales/) | samples.bakehouse.sales_transactions | no |
| Same-Store Sales Growth | (comp rev_p / comp rev_p-1) - 1 | revenue of comparable franchises, period p | same franchises, period p-1 | system, country | year/quarter over prior | [CFI Same-Store Sales](https://corporatefinanceinstitute.com/resources/accounting/same-store-sales/); [SEC restaurant filing](https://www.sec.gov/Archives/edgar/data/63908/000006390817000046/exhibit992-9302017.htm) | samples.bakehouse.sales_transactions, samples.bakehouse.sales_franchises | yes: comparable = franchises with sales in both periods (no store open date for the 12-13 month rule) |
| Active Customers | count(distinct customerID) | count(distinct customerID) | - | franchise, geography | month/quarter/year | [Shopify Retention](https://www.shopify.com/id/blog/customer-retention-strategies) | samples.bakehouse.sales_transactions, samples.bakehouse.sales_customers | no |
| Purchase Frequency | transactions / unique customers | count(distinct transactionID) | count(distinct customerID) | franchise, customer geography | same period | [Shopify Retention](https://www.shopify.com/id/blog/customer-retention-strategies) | samples.bakehouse.sales_transactions | no |
| Repeat Customer Rate | repeat customers / unique customers | customers with > 1 transaction | count(distinct customerID) | franchise, customer geography | same period | [Shopify Retention](https://www.shopify.com/id/blog/customer-retention-strategies); [Shopify Repeat Customers](https://www.shopify.com/za/blog/repeat-customers) | samples.bakehouse.sales_transactions | no |
| Supplier Coverage | franchises per supplier | count(distinct franchiseID) | - (per supplierID) | supplier, ingredient | snapshot | [FranConnect Franchise KPIs](https://www.franconnect.com/15-most-important-restaurant-franchise-kpis/) | samples.bakehouse.sales_franchises, samples.bakehouse.sales_suppliers | yes: derived coverage view, not a published standard KPI |
| Sales by Supplier | revenue of franchises served by a supplier | sum(totalPrice) via franchise.supplierID | - | supplier, ingredient, approved | month/quarter/year | [IFA Data-Driven Growth](https://www.franchise.org/2019/07/data-driven-growth-dont-wing-it/) | samples.bakehouse.sales_transactions, samples.bakehouse.sales_franchises, samples.bakehouse.sales_suppliers | yes: attributes all franchise sales to its one supplier (no ingredient-level purchase data) |

Basis notes: Average Transaction Value and Units per Transaction use transaction (header) count as denominator; Product Mix defaults to revenue basis (unit basis = sum(quantity)); Payment Mix defaults to transaction-count basis (value basis = sum(totalPrice)).

## Persona slice list

| persona | kpi | time grain (date) | geography | party | example question | source |
|---|---|---|---|---|---|---|
| executive | Revenue | month, quarter, year (transaction date) | franchise country | - | "Revenue by country by quarter?" | [IFA OnTrack](https://www.franchise.org/2011/02/ifa-launches-ontrack-performance-benchmarking-for-franchisors/) |
| executive | Revenue Growth | month, quarter (transaction date) | franchise country | - | "Month-over-month revenue growth?" | [CFI](https://corporatefinanceinstitute.com/resources/accounting/same-store-sales/) |
| executive | Same-Store Sales Growth | quarter, year (transaction date) | franchise country | franchise | "Comparable sales growth vs prior period?" | [CFI](https://corporatefinanceinstitute.com/resources/accounting/same-store-sales/) |
| executive | Franchise Sales per Location | year (transaction date) | franchise country, city | franchise size | "Average sales per franchise by size?" | [QSR Magazine](https://www.qsrmagazine.com/story/these-20-fast-food-chains-earn-the-most-per-restaurant/) |
| field consultant | Revenue | week, month (transaction date) | franchise city, district | top franchises | "Top 10 franchises by revenue this month?" | [FranConnect case study](https://www.franconnect.com/wp-content/uploads/2022/07/Moes-FranConnect-Case-Study-July-2022.pdf) |
| franchisee | Transaction Count | day, week (transaction date; hour of day) | franchise | - | "Transactions by day of week at my store?" | [IFA Good Investment](https://www.franchise.org/2016/03/how-to-recognize-and-grow-a-good-investment/) |
| franchisee | Average Transaction Value | day, month (transaction date) | franchise | - | "Average ticket by month for my franchise?" | [IFA Good Investment](https://www.franchise.org/2016/03/how-to-recognize-and-grow-a-good-investment/) |
| franchisee | Units per Transaction | month (transaction date) | franchise | - | "Units per basket by franchise?" | [Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/) |
| franchisee | Product Mix Share | month (transaction date) | franchise, city | product | "Which products drive most revenue at each franchise?" (revenue basis) | [FranConnect KPIs](https://www.franconnect.com/15-most-important-restaurant-franchise-kpis/) |
| franchisee | Average Unit Price | month (transaction date) | franchise | product | "Average price per unit by product?" | [Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/) |
| franchisee | Units Sold | day, week (transaction date) | franchise | product | "Units sold per product per day?" | [IFA Data-Driven Growth](https://www.franchise.org/2019/07/data-driven-growth-dont-wing-it/) |
| finance / ops | Payment Mix Share | month (transaction date) | franchise country | payment method | "Share of transactions by payment method by country?" (transaction basis) | [Toast](https://support.toasttab.com/en/article/Sales-Reports-Overview) |
| marketing | Active Customers | month, quarter (transaction date) | customer country, state, city | - | "Unique customers by customer country per month?" | [Franchise Business Review](https://tour.franchisebusinessreview.com/posts/leveraging-data-analytics-for-franchise-growth/) |
| marketing | Purchase Frequency | quarter (transaction date) | customer country | customer gender | "Transactions per customer by quarter?" | [Shopify Retention](https://www.shopify.com/id/blog/customer-retention-strategies) |
| marketing | Repeat Customer Rate | quarter, year (transaction date) | franchise city; customer country | franchise | "Repeat customer rate by franchise?" | [Shopify Repeat Customers](https://www.shopify.com/za/blog/repeat-customers) |
| procurement | Supplier Coverage | snapshot | supplier continent, city | supplier, ingredient | "How many franchises does each supplier serve?" | [FranConnect KPIs](https://www.franconnect.com/15-most-important-restaurant-franchise-kpis/) |
| procurement | Sales by Supplier | month, quarter (transaction date) | supplier continent | supplier, approved flag | "Revenue of franchises served by approved suppliers?" | [IFA Data-Driven Growth](https://www.franchise.org/2019/07/data-driven-growth-dont-wing-it/) |

## Relevance to the source tables
| Finding | Table / column | How it is used (measure, dimension, filter, page) |
|---|---|---|
| Revenue, ticket, basket, price KPIs | `sales_transactions.totalPrice`, `quantity`, `transactionID` | measures |
| Time grains | `sales_transactions.dateTime` | time dimension (day, week, month, quarter, year, hour) |
| Product and payment mix | `sales_transactions.product`, `paymentMethod` | dimensions |
| Location KPIs | `sales_franchises.franchiseID`, `city`, `district`, `country`, `size` | dimensions |
| Customer KPIs | `sales_transactions.customerID`, `sales_customers` geography, `gender` | measures (distinct counts), dimensions |
| Supplier KPIs | `sales_franchises.supplierID`, `sales_suppliers.name`, `ingredient`, `approved` | dimensions |

## Open questions
* Whether `totalPrice` = `quantity * unitPrice` on every row (EDA).
* Whether one `transactionID` can hold several products; if so Units per Transaction and Product Mix differ in basis.
* Date span long enough for year-over-year growth; otherwise use month-over-month.

## Sources
1. [What Is Average Transaction Value? How to Measure ATV](https://www.shopify.com/sg/blog/average-transaction-value) — Shopify
2. [Average Order Value (AOV): Formula & Tips](https://www.shopify.com/blog/average-order-value) — Shopify, 2026
3. [20+ Essential Retail KPIs & Metrics (with Formulas)](https://www.lightspeedhq.com/blog/retail-kpi/) — Lightspeed
4. [Customer Retention Strategies for Ecommerce](https://www.shopify.com/id/blog/customer-retention-strategies) — Shopify, 2026
5. [What are Repeat Customers and How to Increase Them](https://www.shopify.com/za/blog/repeat-customers) — Shopify
6. [Same-Store Sales - Definition, Importance, Formula](https://corporatefinanceinstitute.com/resources/accounting/same-store-sales/) — Corporate Finance Institute
7. [Restaurant company SEC filing exhibit 99.2 (comparable sales, 13 months)](https://www.sec.gov/Archives/edgar/data/63908/000006390817000046/exhibit992-9302017.htm) — US SEC EDGAR, 2017
8. [Sales Reports Overview](https://support.toasttab.com/en/article/Sales-Reports-Overview) — Toast
9. [15 Most Important Restaurant Franchise KPIs](https://www.franconnect.com/15-most-important-restaurant-franchise-kpis/) — FranConnect
10. [These 20 Fast-Food Chains Earn the Most Per Restaurant](https://www.qsrmagazine.com/story/these-20-fast-food-chains-earn-the-most-per-restaurant/) — QSR Magazine
11. [IFA Launches OnTrack Performance Benchmarking for Franchisors](https://www.franchise.org/2011/02/ifa-launches-ontrack-performance-benchmarking-for-franchisors/) — IFA
12. [How to Recognize and Grow a Good Investment](https://www.franchise.org/2016/03/how-to-recognize-and-grow-a-good-investment/) — IFA
13. [Data-Driven Growth: Don't 'Wing it'](https://www.franchise.org/2019/07/data-driven-growth-dont-wing-it/) — IFA
14. [Moe's FranConnect Case Study](https://www.franconnect.com/wp-content/uploads/2022/07/Moes-FranConnect-Case-Study-July-2022.pdf) — FranConnect
15. [Leveraging Data Analytics for Franchise Growth](https://tour.franchisebusinessreview.com/posts/leveraging-data-analytics-for-franchise-growth/) — Franchise Business Review
