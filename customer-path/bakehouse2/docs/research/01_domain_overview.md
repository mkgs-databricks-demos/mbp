# 01 Domain Overview and Terminology — bakehouse_retail_sales

## Summary
The domain is retail point-of-sale (POS) sales for a franchised bakery chain: customers buy baked goods at franchise stores, and each franchise sources ingredients from one supplier. The core entities are the sales transaction, the customer, the franchise (store), the product and the supplier. Franchise vocabulary comes from US franchise regulation and the franchise industry association; retail vocabulary (POS, SKU, unit price, ticket/basket) comes from NIST and the National Retail Federation. The source data is the Databricks `samples.bakehouse` sample dataset, used in Databricks tutorials ([Build your first ETL pipeline](https://docs.databricks.com/aws/en/getting-started/starter-journey/build-first-pipeline)).

## Findings

### Franchise entities
* **Franchise**: the FTC Franchise Rule treats a franchise as a continuing commercial relationship in which the business is associated with the franchisor's trademark, the franchisor retains significant control or gives significant assistance, and the franchisee makes a required payment ([Advisory Opinion 95-8 | Federal Trade Commission](https://www.ftc.gov/legal-library/browse/advisory-opinions/advisory-opinion-95-8)).
* **Franchisee / franchisor**: the franchisee is the person or company granted the right to do business under the franchisor's trademark or trade name; the franchisor grants that right and its operating system ([What is a Franchise - International Franchise Association](https://www.franchise.org/franchising-overview/what-is-a-franchise/)).
* **Franchise Disclosure Document (FDD)**: franchisors must give prospective franchisees a disclosure document with 23 specified items ([Franchise Rule | Federal Trade Commission](https://www.ftc.gov/legal-library/browse/rules/franchise-rule)). In the source data a franchise row is a store location (`sales_franchises`), not a legal agreement.

### Retail / POS entities
* **Point of sale (POS) transaction**: a sale recorded at the checkout point where the price is read and recorded; NIST uses POS in its retail pricing and scanner materials ([2024 S&T Annual Analysis](https://www.nist.gov/system/files/documents/2024/06/25/2024%20OWM%20Annual%20S%26T%20Analysis-20240625.pdf)). One row of `sales_transactions` is one POS transaction.
* **SKU / product**: a stock keeping unit is a unique identifier for each product ([Inventory - NRF](https://cdn.nrf.com/sites/default/files/2018-10/Vend_Inventory_Management_Guide.pdf)). The source data identifies products by name (`product`), not by a SKU code.
* **Unit price**: NIST defines unit pricing as cost per unit of measure ([Unit Pricing Guide](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/1181e2025/NIST.SP.1181e2025.html)); in POS data, unit price is the price of one item sold, and line value = quantity x unit price.
* **Ticket / basket**: retail usage for one transaction or receipt; basket size is the number of units on it ([15 Retail KPIs Every Business Owner Should Know - Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/)).
* **Supplier / approved supplier**: franchise systems commonly require franchisees to buy from approved suppliers as part of brand standards ([What is a Franchise - International Franchise Association](https://www.franchise.org/franchising-overview/what-is-a-franchise/)). `sales_suppliers.approved` records an approval flag whose codes are confirmed by EDA.

### Data model
A star schema: `sales_transactions` is the fact (one row per transaction, with `quantity`, `unitPrice`, `totalPrice`, `paymentMethod`, `dateTime`, `product`), joined to `sales_customers` on `customerID` and to `sales_franchises` on `franchiseID`; `sales_franchises` joins to `sales_suppliers` on `supplierID` (one supplier per franchise, per `domain_context`). Cardinalities are verified by the deep EDA session, not here.

### Stakeholders
Franchisor leadership (network sales, product mix), franchise owners (store sales, ticket size), procurement (supplier coverage and approval) and marketing (customer reach, repeat purchases).

## Relevance to the source tables
| Finding | Table / column | How it is used (measure, dimension, filter, page) |
|---|---|---|
| POS transaction | `samples.bakehouse.sales_transactions` (`transactionID`) | grain of the sales fact; count measure |
| Unit price / line value | `sales_transactions.unitPrice`, `quantity`, `totalPrice` | revenue and price measures |
| Product (SKU) | `sales_transactions.product` | dimension; product mix |
| Franchise / store | `samples.bakehouse.sales_franchises` (`name`, `city`, `country`, `size`) | store and geography dimensions |
| Customer | `samples.bakehouse.sales_customers` (`city`, `state`, `country`, `continent`, `gender`) | customer dimensions; customer counts |
| Supplier / approved supplier | `samples.bakehouse.sales_suppliers` (`ingredient`, `approved`, `continent`) | supplier coverage; filter |
| Payment tender | `sales_transactions.paymentMethod` | payment mix dimension |

## Open questions
* Is `totalPrice` always `quantity * unitPrice` (no discounts or tax)? EDA to confirm.
* Currency of `unitPrice` / `totalPrice` is not documented; columns are integer typed.
* Does a transaction hold one product line only (one `product` column per row)? Then units per transaction equals `quantity`.

## Sources
1. [Advisory Opinion 95-8 | Federal Trade Commission](https://www.ftc.gov/legal-library/browse/advisory-opinions/advisory-opinion-95-8) — FTC
2. [Franchise Rule | Federal Trade Commission](https://www.ftc.gov/legal-library/browse/rules/franchise-rule) — FTC
3. [What is a Franchise - International Franchise Association](https://www.franchise.org/franchising-overview/what-is-a-franchise/) — IFA
4. [Inventory - NRF](https://cdn.nrf.com/sites/default/files/2018-10/Vend_Inventory_Management_Guide.pdf) — National Retail Federation, 2018
5. [Unit Pricing Guide](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/1181e2025/NIST.SP.1181e2025.html) — NIST SP 1181, 2025 edition
6. [2024 S&T Annual Analysis](https://www.nist.gov/system/files/documents/2024/06/25/2024%20OWM%20Annual%20S%26T%20Analysis-20240625.pdf) — NIST Office of Weights and Measures, 2024
7. [15 Retail KPIs Every Business Owner Should Know - Lightspeed](https://www.lightspeedhq.com/blog/retail-kpi/) — Lightspeed
8. [Build your first ETL pipeline](https://docs.databricks.com/aws/en/getting-started/starter-journey/build-first-pipeline) — Databricks documentation
