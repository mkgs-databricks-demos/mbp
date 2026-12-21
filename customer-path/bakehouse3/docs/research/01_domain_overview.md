# 01 Domain Overview — bakehouse_retail_sales

## Summary
The domain covers point-of-sale sales of baked goods at franchise bakery locations, the customers who buy them and the ingredient suppliers that serve each franchise. Core entities follow retail and franchise standards: a sales transaction at the point of sale ([GS1 Glossary](https://ref.gs1.org/glossary/)), a franchise relationship between franchisor and franchisee ([Franchise Rule - FTC](https://www.ftc.gov/legal-library/browse/rules/franchise-rule)), products, customers and suppliers. The source dataset is a simulated bakery dataset published as sample data ([Tutorial: 3 Free Databricks Analytics Projects - Databricks Blog](https://www.databricks.com/blog/tutorial-3-free-databricks-analytics-projects-you-can-do-afternoon)), so terms are mapped to standard definitions rather than an operator's internal glossary.

## Findings

### Core entities
* **Sales transaction**: retail selling is an activity at a point of sale that transfers ownership of goods to a customer in exchange for value; POS systems process and record sales transactions, payments and receipts ([GS1 Glossary](https://ref.gs1.org/glossary/); [2D Barcodes at Retail POS Guideline - GS1](https://ref.gs1.org/guidelines/2d-in-retail/1.2.0/)).
* **Product / SKU**: a product is any item that may be priced, ordered or invoiced ([Product - GS1 Web Vocabulary](https://ref.gs1.org/voc/Product)); SKU is a retailer's internal product code ([GS1 Glossary](https://ref.gs1.org/glossary/)).
* **Franchise, franchisor, franchisee**: a franchise is a continuing commercial relationship in which the franchisee operates under the franchisor's trademark, the franchisor exerts significant control or assistance, and the franchisee makes a required payment ([Franchise Rule - FTC](https://www.ftc.gov/legal-library/browse/rules/franchise-rule)).
* **Payment method**: POS sales reports break sales down by payment method, service type and guests ([Sales Reports Overview - Toast](https://support.toasttab.com/en/article/Sales-Reports-Overview)).
* **Supplier / ingredient**: product consumption and product mix feed ordering and procurement in restaurant franchises ([Data-Driven Growth - IFA](https://www.franchise.org/2019/07/data-driven-growth-dont-wing-it/)).

### Stakeholders (personas)
* **Franchisor executive**: system sales, financial KPIs and benchmarking across the system, monthly to annual ([IFA OnTrack Benchmarking - IFA](https://www.franchise.org/2011/02/ifa-launches-ontrack-performance-benchmarking-for-franchisors/); [KPIs: Are You Measuring the Right Things? - IFA](https://www.franchise.org/2019/05/kpis-are-you-measuring-the-right-things/)).
* **Field consultant / area manager**: location performance against plan, cross-unit and regional comparisons, YTD ([Moe's FranConnect Case Study](https://www.franconnect.com/wp-content/uploads/2022/07/Moes-FranConnect-Case-Study-July-2022.pdf)).
* **Franchisee / store owner**: number of transactions, average check, product mix and seasonality ([How to Recognize and Grow a Good Investment - IFA](https://www.franchise.org/2016/03/how-to-recognize-and-grow-a-good-investment/)).
* **Procurement / supply manager**: product consumption and sales mix ([15 Most Important Restaurant Franchise KPIs - FranConnect](https://www.franconnect.com/15-most-important-restaurant-franchise-kpis/)).
* **Marketing / loyalty manager**: customer counts, retention and behavior across locations ([Leveraging Data Analytics for Franchise Growth - Franchise Business Review](https://tour.franchisebusinessreview.com/posts/leveraging-data-analytics-for-franchise-growth/)).

### Standard data model
A retail POS star schema: a transaction fact (one row per sold line) with product, store (franchise), customer, payment method and time dimensions, and a supplier dimension reached through the store. This matches the POS transaction record described by GS1 ([2D Barcodes at Retail POS Guideline - GS1](https://ref.gs1.org/guidelines/2d-in-retail/1.2.0/)).

## Relevance to the source tables
| Finding | Table / column | How it is used (measure, dimension, filter, page) |
|---|---|---|
| Sales transaction | `samples.bakehouse.sales_transactions` (`transactionID`, `dateTime`, `quantity`, `unitPrice`, `totalPrice`) | fact; measures revenue, units, transactions; time dimension |
| Product | `sales_transactions.product` | dimension (product mix) |
| Payment method | `sales_transactions.paymentMethod` | dimension (payment mix) |
| Card number | `sales_transactions.cardNumber` | excluded (cardholder data) |
| Franchise | `samples.bakehouse.sales_franchises` (`franchiseID`, `name`, `city`, `district`, `country`, `size`, lat/long) | store dimension, geography |
| Customer | `samples.bakehouse.sales_customers` (`customerID`, `city`, `state`, `country`, `continent`, `gender`; PII columns) | customer dimension; PII not exposed |
| Supplier | `samples.bakehouse.sales_suppliers` (`supplierID`, `name`, `ingredient`, `continent`, `city`, `size`, `approved`) | supplier dimension via `sales_franchises.supplierID` |

## Open questions
* Is a `transactionID` one basket with one product, or can it repeat across products? (EDA, session 04)
* Currency of `totalPrice` / `unitPrice` and whether prices include tax.
* Time span of `dateTime` (drives which period-over-period KPIs are meaningful).

## Sources
1. [GS1 Glossary](https://ref.gs1.org/glossary/) — GS1
2. [2D Barcodes at Retail Point-of-Sale Implementation Guideline](https://ref.gs1.org/guidelines/2d-in-retail/1.2.0/) — GS1
3. [Product - GS1 Web Vocabulary](https://ref.gs1.org/voc/Product) — GS1
4. [Franchise Rule](https://www.ftc.gov/legal-library/browse/rules/franchise-rule) — US Federal Trade Commission
5. [Sales Reports Overview](https://support.toasttab.com/en/article/Sales-Reports-Overview) — Toast
6. [Data-Driven Growth: Don't 'Wing it'](https://www.franchise.org/2019/07/data-driven-growth-dont-wing-it/) — International Franchise Association, 2019
7. [IFA Launches OnTrack Performance Benchmarking for Franchisors](https://www.franchise.org/2011/02/ifa-launches-ontrack-performance-benchmarking-for-franchisors/) — IFA, 2011
8. [KPIs: Are You Measuring the Right Things?](https://www.franchise.org/2019/05/kpis-are-you-measuring-the-right-things/) — IFA, 2019
9. [How to Recognize and Grow a Good Investment](https://www.franchise.org/2016/03/how-to-recognize-and-grow-a-good-investment/) — IFA, 2016
10. [Moe's FranConnect Case Study](https://www.franconnect.com/wp-content/uploads/2022/07/Moes-FranConnect-Case-Study-July-2022.pdf) — FranConnect, 2022
11. [15 Most Important Restaurant Franchise KPIs](https://www.franconnect.com/15-most-important-restaurant-franchise-kpis/) — FranConnect
12. [Leveraging Data Analytics for Franchise Growth](https://tour.franchisebusinessreview.com/posts/leveraging-data-analytics-for-franchise-growth/) — Franchise Business Review
13. [Tutorial: 3 Free Databricks Analytics Projects You Can Do In An Afternoon](https://www.databricks.com/blog/tutorial-3-free-databricks-analytics-projects-you-can-do-afternoon) — Databricks
