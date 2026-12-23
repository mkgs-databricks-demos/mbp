-- Ground truth SQL, report D (marketing), session 18, build run 780404945425020.
-- Pre-registered before the Genie conversation for this report. Source tables only (samples.bakehouse.*), read-only.
-- One statement per turn; each is preceded by '-- turn <id>:' and its question.

-- turn D1: How many active customers did we have by customer country in 2024-Q2?
SELECT c.country AS customer_country, COUNT(DISTINCT t.customerID) AS active_customers FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' GROUP BY c.country ORDER BY active_customers DESC;

-- turn D2: Break that down by customer gender as well.
SELECT c.country AS customer_country, c.gender, COUNT(DISTINCT t.customerID) AS active_customers FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' GROUP BY c.country, c.gender ORDER BY customer_country, c.gender;

-- turn D3: What is the purchase frequency (transactions per customer) by customer country in 2024-Q2?
SELECT c.country AS customer_country, COUNT(DISTINCT t.transactionID) / COUNT(DISTINCT t.customerID) AS purchase_frequency FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' GROUP BY c.country ORDER BY purchase_frequency DESC;

-- turn D4: What is the repeat customer rate by customer country in 2024-Q2?
WITH pc AS (SELECT t.customerID, COUNT(DISTINCT t.transactionID) AS n FROM samples.bakehouse.sales_transactions t WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' GROUP BY t.customerID) SELECT c.country AS customer_country, SUM(CASE WHEN pc.n > 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS repeat_customer_rate_pct FROM pc JOIN samples.bakehouse.sales_customers c ON pc.customerID = c.customerID GROUP BY c.country ORDER BY repeat_customer_rate_pct DESC;

-- turn D5: How many female customers from Japan were active in 2024-05?
SELECT COUNT(DISTINCT t.customerID) AS active_customers FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' AND c.country = 'Japan' AND c.gender = 'female';

-- turn D6: Which 4 franchises had the most unique customers in 2024-05?
SELECT f.franchiseID, f.name, COUNT(DISTINCT t.customerID) AS unique_customers FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' GROUP BY f.franchiseID, f.name ORDER BY unique_customers DESC, f.franchiseID LIMIT 4;

-- turn D7: What is revenue per active customer by customer country in 2024-Q2?
SELECT c.country AS customer_country, SUM(t.totalPrice) / COUNT(DISTINCT t.customerID) AS revenue_per_customer FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' GROUP BY c.country ORDER BY revenue_per_customer DESC;

-- turn D8: Now give it per transaction instead of per customer.
SELECT c.country AS customer_country, SUM(t.totalPrice) / COUNT(DISTINCT t.transactionID) AS revenue_per_transaction FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' GROUP BY c.country ORDER BY revenue_per_transaction DESC;

-- turn D9: How many active customers were there by month in 2024 (as yyyy-MM)?
SELECT date_format(t.dateTime, 'yyyy-MM') AS month, COUNT(DISTINCT t.customerID) AS active_customers FROM samples.bakehouse.sales_transactions t WHERE t.dateTime >= TIMESTAMP'2024-01-01' AND t.dateTime < TIMESTAMP'2025-01-01' GROUP BY month ORDER BY month;
