---
term: Sales per Store
synonyms: [store sales, average unit volume, AUV, franchise sales]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Franchise, Same-Store Sales Growth]
sources: ['https://www.shopify.com/ph/blog/retail-metrics']
---
## Definition

Sales attributed to one store in a period, or total chain sales divided by the number of stores ([Shopify retail metrics](https://www.shopify.com/ph/blog/retail-metrics)).

## Business context

Compares franchise performance and network productivity; benchmarked as average unit volume.

## Data usage

Source tables: samples.bakehouse.sales_transactions, samples.bakehouse.sales_franchises

sum(totalPrice) grouped by franchiseID; chain average = sum(totalPrice) / count(distinct franchiseID).
