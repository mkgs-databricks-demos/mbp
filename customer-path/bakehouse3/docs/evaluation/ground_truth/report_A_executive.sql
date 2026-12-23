-- Ground truth SQL, report A (executive), session 18, build run 780404945425020.
-- Pre-registered before the Genie conversation for this report. Source tables only (samples.bakehouse.*), read-only.
-- One statement per turn; each is preceded by '-- turn <id>:' and its question.

-- turn A1: What was total revenue by franchise country in 2024-Q2?
SELECT f.country, SUM(t.totalPrice) AS revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' GROUP BY f.country ORDER BY revenue DESC;

-- turn A2: Which three franchise countries had the most revenue in 2024-05?
SELECT f.country, SUM(t.totalPrice) AS revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' GROUP BY f.country ORDER BY revenue DESC LIMIT 3;

-- turn A3: Show revenue by franchise size for 2024-Q2.
SELECT f.size, SUM(t.totalPrice) AS revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' GROUP BY f.size ORDER BY revenue DESC;

-- turn A4: What is the average revenue per franchise location by franchise size in 2024-Q2?
SELECT f.size, SUM(t.totalPrice) / COUNT(DISTINCT t.franchiseID) AS revenue_per_location, COUNT(DISTINCT t.franchiseID) AS locations FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' GROUP BY f.size ORDER BY revenue_per_location DESC;

-- turn A5: How many transactions did franchises in Japan have in 2024-05?
SELECT COUNT(DISTINCT t.transactionID) AS transactions FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' AND f.country = 'Japan';

-- turn A6: What was the average transaction value for Japan franchises in that month?
SELECT SUM(t.totalPrice) / COUNT(DISTINCT t.transactionID) AS avg_transaction_value FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' AND f.country = 'Japan';

-- turn A7: Now give it as units per transaction instead of revenue per transaction.
SELECT SUM(t.quantity) / COUNT(DISTINCT t.transactionID) AS units_per_transaction FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' AND f.country = 'Japan';

-- turn A8: What was system-wide revenue growth on 2024-05-16 compared with 2024-05-15, as a percentage?
SELECT d16.rev AS rev_2024_05_16, d15.rev AS rev_2024_05_15, (d16.rev - d15.rev) * 100.0 / d15.rev AS growth_pct FROM (SELECT SUM(totalPrice) rev FROM samples.bakehouse.sales_transactions WHERE DATE(dateTime) = DATE'2024-05-16') d16 CROSS JOIN (SELECT SUM(totalPrice) rev FROM samples.bakehouse.sales_transactions WHERE DATE(dateTime) = DATE'2024-05-15') d15;

-- turn A9: In 2024-Q2, how much revenue came from franchises whose supplier is in Asia, and how many franchises do those Asian suppliers serve?
SELECT SUM(t.totalPrice) AS revenue, COUNT(DISTINCT f.franchiseID) AS franchises FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID JOIN samples.bakehouse.sales_suppliers s ON f.supplierID = s.supplierID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' AND s.continent = 'Asia';
