---
term: Franchise Sales per Location
synonyms: [sales per store, average unit volume, AUV, sales per franchise]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Revenue, Franchise]
sources: ['https://www.lightspeedhq.com/blog/retail-kpi/', 'https://www.qsrmagazine.com/story/these-20-fast-food-chains-earn-the-most-per-restaurant/']
---
## Definition

Total sales divided by the number of locations for the same period; average unit volume (AUV) is the annual form used in restaurants ([These 20 Fast-Food Chains Earn the Most Per Restaurant - QSR Magazine](https://www.qsrmagazine.com/story/these-20-fast-food-chains-earn-the-most-per-restaurant/)).

## Business context

Primary productivity KPI for franchisors, and the subject of Item 19 financial performance representations.

## Data usage

Source tables: samples.bakehouse.sales_transactions, samples.bakehouse.sales_franchises

Proxy: computed over the observed transaction period, not annualized, and only for franchises with transactions.

sum(totalPrice) / count(distinct franchiseID).
