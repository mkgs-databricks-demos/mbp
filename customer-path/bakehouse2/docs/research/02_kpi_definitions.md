# 02 KPI Definitions — bakehouse_retail_sales

## Summary
Standard retail POS KPIs cover revenue, ticket size, basket size, store productivity, customer reach and frequency, and payment mix. Formulas below come from POS vendors (Lightspeed, Shopify), a finance training publisher (Wall Street Prep) and a retail measurement firm (Circana). Each KPI lists numerator, denominator, grain and period; KPIs that need data the source tables lack are marked as proxy or not computable.

## Findings

| kpi | formula | numerator | denominator | grain | time_period | source | candidate_tables | proxy |
|---|---|---|---|---|---|---|---|---|
| Gross Sales Revenue | sum of transaction value | sum(`totalPrice`) | none | transaction | any period | [Lightspeed retail KPIs](https://www.lightspeedhq.com/blog/retail-kpi/) | sales_transactions | no |
| Transaction Count | count of POS transactions | count(distinct `transactionID`) | none | transaction | any period | [Lightspeed retail KPIs](https://www.lightspeedhq.com/blog/retail-kpi/) | sales_transactions | no |
| Units Sold | sum of quantity | sum(`quantity`) | none | transaction | any period | [Lightspeed glossary](https://shopkeep-support.lightspeedhq.com/hc/en-us/articles/47479996641563-Reporting-and-Analytics-Glossary) | sales_transactions | no |
| Average Transaction Value | total transaction value / number of transactions | sum(`totalPrice`) | count(distinct `transactionID`) | transaction | same period for both | [Lightspeed retail KPIs](https://www.lightspeedhq.com/blog/retail-kpi/), [Shopify ecommerce metrics](https://www.shopify.com/blog/basic-ecommerce-metrics) | sales_transactions | no (no discounts in data, so gross = net) |
| Units per Transaction | total units sold / total transactions | sum(`quantity`) | count(distinct `transactionID`) | transaction | same period for both | [Lightspeed retail KPIs](https://www.lightspeedhq.com/blog/retail-kpi/) | sales_transactions | no |
| Average Unit Price | revenue / units sold | sum(`totalPrice`) | sum(`quantity`) | transaction | same period | [Unit Pricing Guide (NIST)](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/1181e2025/NIST.SP.1181e2025.html) | sales_transactions | no |
| Sales per Store | store sales in period; chain average = total sales / number of stores | sum(`totalPrice`) | count(distinct `franchiseID`) | franchise | defined reporting window | [Shopify retail metrics](https://www.shopify.com/ph/blog/retail-metrics) | sales_transactions, sales_franchises | no |
| Sales per Square Foot | net sales / store square footage | sum(`totalPrice`) | store square footage | franchise | period | [Shopify retail metrics](https://www.shopify.com/ph/blog/retail-metrics) | none | not computable (`size` is a category, not square footage) |
| Same-Store Sales Growth | (current period same-store sales / prior period same-store sales) - 1 | current-period sales of comparable stores | prior-period sales of the same stores | franchise | current vs prior period | [Wall Street Prep](https://www.wallstreetprep.com/knowledge/same-store-sales/) | sales_transactions, sales_franchises | yes: comparable = franchises with sales in both periods (no store open dates in data) |
| Revenue per Customer | total revenue / customers who purchased in the period | sum(`totalPrice`) | count(distinct `customerID`) | customer | same period | [Shopify ecommerce metrics](https://www.shopify.com/blog/basic-ecommerce-metrics) | sales_transactions | no |
| Purchase Frequency | total orders / unique customers | count(distinct `transactionID`) | count(distinct `customerID`) | customer | fixed window, same for both | [Circana](https://www.circana.com/liquid-data-go/cpg-dictionary/purchase-frequency), [Geckoboard](https://www.geckoboard.com/resources/kpi-examples/purchase-frequency/) | sales_transactions | no |
| Repeat Purchase Rate | customers with 2+ purchases / total customers who purchased | count of customers with >= 2 transactions | count(distinct `customerID`) | customer | stated window | [Shopify UK loyalty analytics](https://www.shopify.com/uk/blog/loyalty-analytics) | sales_transactions | no |
| Customer Retention Rate | (customers at end - new customers) / customers at start | retained customers | customers at period start | customer | stated window | [Shopify UK loyalty analytics](https://www.shopify.com/uk/blog/loyalty-analytics) | sales_transactions | yes: customers active in both of two consecutive windows / customers active in the first (no customer start dates) |
| Payment Method Mix | method transactions / total transactions (or method value / total value) | count or sum(`totalPrice`) where `paymentMethod` = m | all transactions or sum(`totalPrice`) | transaction | same period | [Adyen Index: Retail 2024 (NRF)](https://cdn.nrf.com/sites/default/files/2024-05/Adyen%20Index%20_%20Retail%202024%20_%20US.pdf) | sales_transactions | no |
| Product Sales Mix | product revenue / total revenue | sum(`totalPrice`) where `product` = p | sum(`totalPrice`) | product | same period | [Lightspeed retail KPIs](https://www.lightspeedhq.com/blog/retail-kpi/) | sales_transactions | no |
| Active Customers | customers with at least one transaction | count(distinct `customerID`) | none | customer | period | [Shopify ecommerce metrics](https://www.shopify.com/blog/basic-ecommerce-metrics) | sales_transactions, sales_customers | no |
| Supplier Coverage | franchises served per supplier | count(distinct `franchiseID`) | count(distinct `supplierID`) | supplier | snapshot | [What is a Franchise - IFA](https://www.franchise.org/franchising-overview/what-is-a-franchise/) | sales_franchises, sales_suppliers | yes: domain convention (one supplier per franchise), not a published formula |
| Approved Supplier Share | approved suppliers / all suppliers | count of suppliers with approval flag set | count(distinct `supplierID`) | supplier | snapshot | [What is a Franchise - IFA](https://www.franchise.org/franchising-overview/what-is-a-franchise/) | sales_suppliers | yes: approval code meaning set by EDA |

## Relevance to the source tables
| Finding | Table / column | How it is used (measure, dimension, filter, page) |
|---|---|---|
| Revenue, ticket and basket KPIs | `sales_transactions.totalPrice`, `quantity`, `transactionID` | measures |
| Store KPIs | `sales_transactions.franchiseID` -> `sales_franchises` | measures by store, city, country, size |
| Customer KPIs | `sales_transactions.customerID` -> `sales_customers` | measures by customer geography and gender |
| Payment mix | `sales_transactions.paymentMethod` | dimension and ratio measure |
| Supplier KPIs | `sales_franchises.supplierID` -> `sales_suppliers` | coverage measures, approval filter |

## Open questions
* Confirm `totalPrice = quantity * unitPrice` (EDA); if not, revenue should use `totalPrice` and the difference noted.
* The time window for repeat purchase and retention (month or quarter) is an owner choice.
* Same-store sales needs two comparable periods inside the data's date range (EDA reports the range).

## Sources
1. [15 Retail KPIs Every Business Owner Should Know - Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/) — Lightspeed
2. [Reporting and Analytics Glossary - Lightspeed Retail POS](https://shopkeep-support.lightspeedhq.com/hc/en-us/articles/47479996641563-Reporting-and-Analytics-Glossary) — Lightspeed
3. [25 Key Ecommerce Metrics to Track in 2026 - Shopify](https://www.shopify.com/blog/basic-ecommerce-metrics) — Shopify, 2026
4. [Retail Metrics: 16 Key Metrics for Your Store (2026) - Shopify](https://www.shopify.com/ph/blog/retail-metrics) — Shopify, 2026
5. [Same Store Sales | Formula + Calculator](https://www.wallstreetprep.com/knowledge/same-store-sales/) — Wall Street Prep
6. [Purchase Frequency | Circana CPG Dictionary](https://www.circana.com/liquid-data-go/cpg-dictionary/purchase-frequency) — Circana
7. [Purchase Frequency | KPI examples | Geckoboard](https://www.geckoboard.com/resources/kpi-examples/purchase-frequency/) — Geckoboard
8. [Customer Loyalty Analytics: 8 Key Metrics to Track (2026) - Shopify UK](https://www.shopify.com/uk/blog/loyalty-analytics) — Shopify, 2026
9. [Adyen Index: Retail 2024](https://cdn.nrf.com/sites/default/files/2024-05/Adyen%20Index%20_%20Retail%202024%20_%20US.pdf) — Adyen / NRF, 2024
10. [Unit Pricing Guide](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/1181e2025/NIST.SP.1181e2025.html) — NIST, 2025
11. [What is a Franchise - International Franchise Association](https://www.franchise.org/franchising-overview/what-is-a-franchise/) — IFA
