# 04 Industry Benchmarks — bakehouse_retail_sales

## Summary
Published benchmarks exist for bakery-cafe and quick-service average check, bakery franchise average unit volume (AUV) and US consumer payment mix. No published benchmark was found for items per transaction at bakeries, or for repeat purchase or supplier metrics; those rows say `not found`. The source data is sample data, so benchmarks are context for sanity checks, not targets.

## Findings

| kpi | value_or_range | tier | as_of | source |
|---|---|---|---|---|
| Average Transaction Value (bakery-cafe average check) | $16.45 | segment average (Technomic, one chain comparison) | not stated | [In the bakery-cafe race, 85°C Bakery could be the brand to watch](https://www.restaurantbusinessonline.com/emerging-brands/bakery-cafe-race-85degc-bakery-could-be-brand-watch) |
| Average Transaction Value (bakery-cafe average check) | about $20 | single chain (Paris Baguette) | not stated | [Paris Baguette wants to be America's neighborhood bakery](https://www.restaurantbusinessonline.com/operations/paris-baguette-wants-be-americas-neighborhood-bakery) |
| Average Transaction Value (QSR average individual check) | $7.68 | industry estimate | not stated | [National Restaurant Association comment letter to the Federal Reserve](https://restaurant.org/getmedia/b3458b98-2030-4d5d-9a53-3354128c86cb/association-rlc-federal-reserve-debit-nprm-comments.pdf) |
| Average Transaction Value (coffee shop average check) | $6.42 | industry estimate | not stated | [National Restaurant Association comment letter to the Federal Reserve](https://restaurant.org/getmedia/b3458b98-2030-4d5d-9a53-3354128c86cb/association-rlc-federal-reserve-debit-nprm-comments.pdf) |
| Sales per Store (bakery franchise AUV) | $2.8 million | single chain (Paris Baguette, Technomic Top 500) | 2024 | [Paris Baguette wants to be America's neighborhood bakery](https://www.restaurantbusinessonline.com/operations/paris-baguette-wants-be-americas-neighborhood-bakery) |
| Sales per Store (bakery franchise AUV) | $720,264 | single franchise offering | 2024 | [The 16 Best Restaurant Franchising Deals for 2024 - QSR Magazine](https://www.qsrmagazine.com/slideshow/the-16-best-restaurant-franchising-deals-for-2024/) |
| Payment Method Mix (credit card share of payments, US consumers) | 32% | national survey | 2024 | [2024 Diary of Consumer Payment Choice | Federal Reserve Financial Services](https://www.frbservices.org/news/research/2024-diary-of-consumer-payment-choice/) |
| Payment Method Mix (debit card share of payments, US consumers) | 30% | national survey | 2024 | [2024 Diary of Consumer Payment Choice | Federal Reserve Financial Services](https://www.frbservices.org/news/research/2024-diary-of-consumer-payment-choice/) |
| Payment Method Mix (cash share of payments, US consumers) | 16% | national survey | 2024 | [2024 Diary of Consumer Payment Choice | Federal Reserve Financial Services](https://www.frbservices.org/news/research/2024-diary-of-consumer-payment-choice/) |
| Units per Transaction (bakery / QSR) | not found | - | - | not found |
| Repeat Purchase Rate (bakery) | not found | - | - | not found |
| Purchase Frequency (bakery) | not found | - | - | not found |
| Supplier Coverage / Approved Supplier Share | not found | - | - | not found |

## Relevance to the source tables
| Finding | Table / column | How it is used (measure, dimension, filter, page) |
|---|---|---|
| Average check ranges | `sales_transactions.totalPrice` / `transactionID` | sanity check for Average Transaction Value (currency unknown in data) |
| AUV | `sales_transactions.totalPrice` by `franchiseID` | sanity check for Sales per Store (annualize first) |
| Payment shares | `sales_transactions.paymentMethod` | context for Payment Method Mix page |

## Open questions
* Data currency and price units are undocumented, so dollar benchmarks may not be comparable.
* The Federal Reserve figures are all US consumer payments, not bakery-specific.

## Sources
1. [In the bakery-cafe race, 85°C Bakery could be the brand to watch](https://www.restaurantbusinessonline.com/emerging-brands/bakery-cafe-race-85degc-bakery-could-be-brand-watch) — Restaurant Business (Technomic data)
2. [Paris Baguette wants to be America's neighborhood bakery](https://www.restaurantbusinessonline.com/operations/paris-baguette-wants-be-americas-neighborhood-bakery) — Restaurant Business (Technomic data)
3. [National Restaurant Association comment letter to the Federal Reserve](https://restaurant.org/getmedia/b3458b98-2030-4d5d-9a53-3354128c86cb/association-rlc-federal-reserve-debit-nprm-comments.pdf) — National Restaurant Association
4. [The 16 Best Restaurant Franchising Deals for 2024 - QSR Magazine](https://www.qsrmagazine.com/slideshow/the-16-best-restaurant-franchising-deals-for-2024/) — QSR Magazine, 2024
5. [2024 Diary of Consumer Payment Choice | Federal Reserve Financial Services](https://www.frbservices.org/news/research/2024-diary-of-consumer-payment-choice/) — Federal Reserve, 2024
