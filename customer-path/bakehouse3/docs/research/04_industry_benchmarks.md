# 04 Industry Benchmarks — bakehouse_retail_sales

## Summary
Published benchmarks exist for bakery-cafe average unit volume and average check, and for national payment mix; no benchmark was found for units per transaction, repeat rate in bakeries, or bakery same-store sales. Values are brand-level or national figures, not medians across all bakeries, so they serve as context, not targets. The source data is simulated, so its values need not fall in these ranges.

## Findings

| kpi | value_or_range | tier | as_of | source |
|---|---|---|---|---|
| Franchise Sales per Location (AUV), bakery-cafe | $1.81M (Tous les Jours) to $3.3M (85°C Bakery Cafe) | brand-level | 2025 | [In the bakery-cafe race, 85°C Bakery could be the brand to watch - Restaurant Business](https://www.restaurantbusinessonline.com/emerging-brands/bakery-cafe-race-85degc-bakery-could-be-brand-watch) |
| Franchise Sales per Location (AUV), bakery-cafe | $2.8M (Paris Baguette) | brand-level | 2024 | [Paris Baguette wants to be America's neighborhood bakery - Restaurant Business](https://www.restaurantbusinessonline.com/operations/paris-baguette-wants-be-americas-neighborhood-bakery) |
| Franchise Sales per Location (AUV), QSR | $4.088M (McDonald's) to $6.58M (Raising Cane's) | top QSR chains | 2025 | [These 20 Fast-Food Chains Earn the Most Per Restaurant - QSR Magazine](https://www.qsrmagazine.com/story/these-20-fast-food-chains-earn-the-most-per-restaurant/) |
| Average Transaction Value, bakery-cafe | $15.80 (Tous les Jours) to $16.45 (85°C) | brand-level | 2025 | [In the bakery-cafe race - Restaurant Business](https://www.restaurantbusinessonline.com/emerging-brands/bakery-cafe-race-85degc-bakery-could-be-brand-watch) |
| Average Transaction Value, bakery-cafe | about $20 (Paris Baguette) | brand-level | 2024 | [Paris Baguette wants to be America's neighborhood bakery - Restaurant Business](https://www.restaurantbusinessonline.com/operations/paris-baguette-wants-be-americas-neighborhood-bakery) |
| Average Transaction Value, quick serve (per person) | about $5-$6 (quick serve), $7-$15 (fast casual) | segment typical range | not stated | [Value Grows Up - QSR Magazine](https://www.qsrmagazine.com/reports/value-grows/) |
| Payment Mix Share (US, all payments) | cash 14%, credit 35%, debit 30% | national | 2024 data | [2025 Findings from the Diary of Consumer Payment Choice - Federal Reserve](https://www.frbservices.org/wp-content/uploads/2025-diary-of-consumer-payment-choice.pdf) |
| Payment Mix Share (US, in-person cash) | about 20% of in-person transactions | national | 2025 | [2026 Findings from the Diary of Consumer Payment Choice - Federal Reserve](https://www.frbservices.org/wp-content/uploads/2026-diary-consumer-payments-choice.pdf) |
| Same-Store Sales Growth, QSR | +3% (Taco Bell) | brand-level | fiscal 2025 | [The 2026 QSR 50 - QSR Magazine](https://www.qsrmagazine.com/story/the-2026-qsr-50-fast-foods-leading-annual-report/) |
| Same-Store Sales Growth, bakery | not found | - | - | - |
| Units per Transaction, bakery | not found | - | - | - |
| Repeat Customer Rate, bakery | not found | - | - | - |
| Supplier Coverage | not found | - | - | - |

The Federal Reserve also reports that most in-person payments take place at grocery stores, restaurants, gas stations and general merchandise stores, with cash use at grocery, convenience stores and restaurants higher than at gas stations and general merchandise ([2025 Findings from the Diary of Consumer Payment Choice](https://www.frbservices.org/wp-content/uploads/2025-diary-of-consumer-payment-choice.pdf)).

## Relevance to the source tables
| Finding | Table / column | How it is used (measure, dimension, filter, page) |
|---|---|---|
| AUV ranges | `sales_transactions.totalPrice` by `franchiseID` | context for Franchise Sales per Location page |
| Average check ranges | `totalPrice`, `transactionID` | context for Average Transaction Value page |
| Payment mix | `sales_transactions.paymentMethod` | context for Payment Mix Share page |

## Open questions
* Currency of the source prices (benchmarks are USD).
* Whether the observed period is long enough to compare with annual AUV.

## Sources
1. [In the bakery-cafe race, 85°C Bakery could be the brand to watch](https://www.restaurantbusinessonline.com/emerging-brands/bakery-cafe-race-85degc-bakery-could-be-brand-watch) — Restaurant Business, 2026
2. [Paris Baguette wants to be America's neighborhood bakery](https://www.restaurantbusinessonline.com/operations/paris-baguette-wants-be-americas-neighborhood-bakery) — Restaurant Business, 2025
3. [These 20 Fast-Food Chains Earn the Most Per Restaurant](https://www.qsrmagazine.com/story/these-20-fast-food-chains-earn-the-most-per-restaurant/) — QSR Magazine
4. [Value Grows Up](https://www.qsrmagazine.com/reports/value-grows/) — QSR Magazine
5. [2025 Findings from the Diary of Consumer Payment Choice](https://www.frbservices.org/wp-content/uploads/2025-diary-of-consumer-payment-choice.pdf) — Federal Reserve Financial Services, 2025
6. [2026 Findings from the Diary of Consumer Payment Choice](https://www.frbservices.org/wp-content/uploads/2026-diary-consumer-payments-choice.pdf) — Federal Reserve Financial Services, 2026
7. [The 2026 QSR 50: Fast Food's Leading Annual Report](https://www.qsrmagazine.com/story/the-2026-qsr-50-fast-foods-leading-annual-report/) — QSR Magazine, 2026
