-- Ground truth SQL, report B (field_consultant), session 18, build run 780404945425020.
-- Pre-registered before the Genie conversation for this report. Source tables only (samples.bakehouse.*), read-only.
-- One statement per turn; each is preceded by '-- turn <id>:' and its question.

-- turn B1: List the top 10 franchises by revenue in 2024-05, with franchise id, name and city.
SELECT f.franchiseID, f.name, f.city, SUM(t.totalPrice) AS revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' GROUP BY f.franchiseID, f.name, f.city ORDER BY revenue DESC LIMIT 10;

-- turn B2: Which city had the highest revenue among US franchises in 2024-Q2, and how much?
SELECT f.city, SUM(t.totalPrice) AS revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' AND f.country = 'US' GROUP BY f.city ORDER BY revenue DESC LIMIT 1;

-- turn B3: Show revenue by city for franchises in Japan in 2024-05.
SELECT f.city, SUM(t.totalPrice) AS revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' AND f.country = 'Japan' GROUP BY f.city ORDER BY revenue DESC;

-- turn B4: For the franchise with the highest revenue in 2024-05, show units sold by product.
WITH top AS (SELECT franchiseID FROM samples.bakehouse.sales_transactions t WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' GROUP BY franchiseID ORDER BY SUM(totalPrice) DESC LIMIT 1) SELECT t.product, SUM(t.quantity) AS units_sold FROM samples.bakehouse.sales_transactions t JOIN top ON t.franchiseID = top.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' GROUP BY t.product ORDER BY units_sold DESC;

-- turn B5: Now show that franchise's product mix as a share of revenue instead of units.
WITH top AS (SELECT franchiseID FROM samples.bakehouse.sales_transactions t WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' GROUP BY franchiseID ORDER BY SUM(totalPrice) DESC LIMIT 1) SELECT t.product, SUM(t.totalPrice) AS revenue, SUM(t.totalPrice) * 100.0 / SUM(SUM(t.totalPrice)) OVER () AS revenue_share_pct FROM samples.bakehouse.sales_transactions t JOIN top ON t.franchiseID = top.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' GROUP BY t.product ORDER BY revenue DESC;

-- turn B6: How many transactions did each franchise in Sydney have in 2024-Q2?
SELECT f.franchiseID, f.name, COUNT(DISTINCT t.transactionID) AS transactions FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' AND f.city = 'Sydney' GROUP BY f.franchiseID, f.name ORDER BY transactions DESC;

-- turn B7: What is the average transaction value at franchises in San Francisco in 2024-05?
SELECT SUM(t.totalPrice) / COUNT(DISTINCT t.transactionID) AS avg_transaction_value FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' AND f.city = 'San Francisco';

-- turn B8: Among US franchises, which franchise size has the highest revenue per franchise in 2024-Q2?
SELECT f.size, SUM(t.totalPrice) / COUNT(DISTINCT t.franchiseID) AS revenue_per_franchise FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' AND f.country = 'US' GROUP BY f.size ORDER BY revenue_per_franchise DESC LIMIT 1;

-- turn B9: For the top 5 franchises by revenue in 2024-05, which supplier supplies each one and what ingredient does that supplier provide?
WITH top AS (SELECT franchiseID, SUM(totalPrice) AS revenue FROM samples.bakehouse.sales_transactions t WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' GROUP BY franchiseID ORDER BY revenue DESC LIMIT 5) SELECT top.franchiseID, f.name AS franchise_name, top.revenue, s.name AS supplier_name, s.ingredient FROM top JOIN samples.bakehouse.sales_franchises f ON top.franchiseID = f.franchiseID LEFT JOIN samples.bakehouse.sales_suppliers s ON f.supplierID = s.supplierID ORDER BY top.revenue DESC;
