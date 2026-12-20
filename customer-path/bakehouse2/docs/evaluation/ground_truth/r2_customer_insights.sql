-- Ground truth for report R2 (Customer Insights), session 18, wave 14.
-- Pre-registered before the report is run. Runs over the source tables only (not metric views).

-- turn: r2-t01 | How many active customers did we have in 2024-05?
SELECT COUNT(DISTINCT customerID) AS active_customers FROM samples.bakehouse.sales_transactions WHERE dateTime >= '2024-05-01' AND dateTime < '2024-06-01';

-- turn: r2-t02 | Break active customers down by customer country.
SELECT c.country AS customer_country, COUNT(DISTINCT t.customerID) AS active_customers FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE t.dateTime >= '2024-05-01' AND t.dateTime < '2024-06-01' GROUP BY c.country ORDER BY active_customers DESC;

-- turn: r2-t03 | What was revenue per customer by customer country in 2024-05?
SELECT c.country AS customer_country, SUM(t.totalPrice) / COUNT(DISTINCT t.customerID) AS revenue_per_customer FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE t.dateTime >= '2024-05-01' AND t.dateTime < '2024-06-01' GROUP BY c.country ORDER BY revenue_per_customer DESC;

-- turn: r2-t04 | What was the purchase frequency (transactions per customer) for female customers in the USA?
SELECT COUNT(DISTINCT t.transactionID) / COUNT(DISTINCT t.customerID) AS purchase_frequency FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE c.gender = 'female' AND c.country = 'USA' AND t.dateTime >= '2024-05-01' AND t.dateTime < '2024-06-01';

-- turn: r2-t05 | What was the repeat purchase rate in 2024-05 (share of purchasing customers with 2 or more transactions)?
WITH per_customer AS (SELECT customerID, COUNT(DISTINCT transactionID) AS n FROM samples.bakehouse.sales_transactions WHERE dateTime >= '2024-05-01' AND dateTime < '2024-06-01' GROUP BY customerID) SELECT SUM(CASE WHEN n >= 2 THEN 1 ELSE 0 END) / COUNT(*) AS repeat_purchase_rate FROM per_customer;

-- turn: r2-t06 | Show revenue per customer by customer gender.
SELECT c.gender, SUM(t.totalPrice) / COUNT(DISTINCT t.customerID) AS revenue_per_customer FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE t.dateTime >= '2024-05-01' AND t.dateTime < '2024-06-01' GROUP BY c.gender;

-- turn: r2-t07 | Now show it on a units basis: units sold per customer by gender.
SELECT c.gender, SUM(t.quantity) / COUNT(DISTINCT t.customerID) AS units_per_customer FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE t.dateTime >= '2024-05-01' AND t.dateTime < '2024-06-01' GROUP BY c.gender;

-- turn: r2-t08 | Which US customer state had the most gross sales revenue?
SELECT c.state AS customer_state, SUM(t.totalPrice) AS gross_sales_revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE c.country = 'USA' AND t.dateTime >= '2024-05-01' AND t.dateTime < '2024-06-01' GROUP BY c.state ORDER BY gross_sales_revenue DESC LIMIT 1;
