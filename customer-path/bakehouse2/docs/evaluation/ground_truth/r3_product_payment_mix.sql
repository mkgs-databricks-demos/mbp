-- Ground truth for report R3 (Product & Payment Mix), session 18, wave 14.
-- Pre-registered before the report is run. Runs over the source tables only (not metric views).

-- turn: r3-t01 | What is the product sales mix by revenue in 2024-05? Give each product's share of gross sales revenue.
SELECT product, SUM(totalPrice) AS gross_sales_revenue, SUM(totalPrice) / SUM(SUM(totalPrice)) OVER () AS revenue_share FROM samples.bakehouse.sales_transactions WHERE dateTime >= '2024-05-01' AND dateTime < '2024-06-01' GROUP BY product ORDER BY gross_sales_revenue DESC;

-- turn: r3-t02 | Show units sold by product.
SELECT product, SUM(quantity) AS units_sold FROM samples.bakehouse.sales_transactions WHERE dateTime >= '2024-05-01' AND dateTime < '2024-06-01' GROUP BY product ORDER BY units_sold DESC;

-- turn: r3-t03 | At franchises located in the US, which product had the highest gross sales revenue?
SELECT t.product, SUM(t.totalPrice) AS gross_sales_revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE f.country = 'US' AND t.dateTime >= '2024-05-01' AND t.dateTime < '2024-06-01' GROUP BY t.product ORDER BY gross_sales_revenue DESC LIMIT 1;

-- turn: r3-t04 | What is the payment method mix by transaction count?
SELECT paymentMethod, COUNT(DISTINCT transactionID) AS transactions, COUNT(DISTINCT transactionID) / SUM(COUNT(DISTINCT transactionID)) OVER () AS transaction_share FROM samples.bakehouse.sales_transactions WHERE dateTime >= '2024-05-01' AND dateTime < '2024-06-01' GROUP BY paymentMethod ORDER BY transactions DESC;

-- turn: r3-t05 | And the payment method mix by revenue value instead?
SELECT paymentMethod, SUM(totalPrice) AS gross_sales_revenue, SUM(totalPrice) / SUM(SUM(totalPrice)) OVER () AS revenue_share FROM samples.bakehouse.sales_transactions WHERE dateTime >= '2024-05-01' AND dateTime < '2024-06-01' GROUP BY paymentMethod ORDER BY gross_sales_revenue DESC;

-- turn: r3-t06 | For customers from Australia, show gross sales revenue by product.
SELECT t.product, SUM(t.totalPrice) AS gross_sales_revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE c.country = 'Australia' AND t.dateTime >= '2024-05-01' AND t.dateTime < '2024-06-01' GROUP BY t.product ORDER BY gross_sales_revenue DESC;

-- turn: r3-t07 | What is the average unit price for each product?
SELECT product, SUM(totalPrice) / SUM(quantity) AS average_unit_price FROM samples.bakehouse.sales_transactions WHERE dateTime >= '2024-05-01' AND dateTime < '2024-06-01' GROUP BY product ORDER BY product;

-- turn: r3-t08 | Show daily gross sales revenue for Tokyo Tidbits from 2024-05-01 to 2024-05-07 (one row per yyyy-MM-dd day).
SELECT date_format(dateTime, 'yyyy-MM-dd') AS day, SUM(totalPrice) AS gross_sales_revenue FROM samples.bakehouse.sales_transactions WHERE product = 'Tokyo Tidbits' AND dateTime >= '2024-05-01' AND dateTime < '2024-05-08' GROUP BY 1 ORDER BY 1;
