---
term: Revenue
synonyms: [sales, gross sales, total sales, sales revenue, net sales]
domain: bakehouse_retail_sales
subdomain: sales
related_terms: [Sales Transaction, Average Transaction Value, Revenue Growth]
sources: ['https://www.shopify.com/blog/average-order-value', 'https://www.franchise.org/2016/03/how-to-recognize-and-grow-a-good-investment/']
---
## Definition

Total value of goods sold in a period; the numerator of average-order-value style KPIs ([Average Order Value (AOV) - Shopify](https://www.shopify.com/blog/average-order-value)).

## Business context

Headline KPI for franchisor executives and franchisees, tracked by store, product, geography and period ([How to Recognize and Grow a Good Investment - IFA](https://www.franchise.org/2016/03/how-to-recognize-and-grow-a-good-investment/)).

## Data usage

Source tables: samples.bakehouse.sales_transactions

sum(totalPrice) over transactions. No discount, tax or refund columns exist, so revenue equals gross sales.
