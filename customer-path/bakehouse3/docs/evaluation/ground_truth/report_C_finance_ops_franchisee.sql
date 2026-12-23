-- Ground truth SQL, report C (finance_ops_franchisee), session 18, build run 780404945425020.
-- Pre-registered before the Genie conversation for this report. Source tables only (samples.bakehouse.*), read-only.
-- One statement per turn; each is preceded by '-- turn <id>:' and its question.

-- turn C1: What share of transactions used each payment method in 2024-05, by franchise country? Use transaction count as the basis.
SELECT f.country, t.paymentMethod, COUNT(DISTINCT t.transactionID) AS transactions, COUNT(DISTINCT t.transactionID) * 100.0 / SUM(COUNT(DISTINCT t.transactionID)) OVER (PARTITION BY f.country) AS share_pct FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' GROUP BY f.country, t.paymentMethod ORDER BY f.country, t.paymentMethod;

-- turn C2: For US franchises only, show the payment mix by revenue instead of by transaction count.
SELECT t.paymentMethod, SUM(t.totalPrice) AS revenue, SUM(t.totalPrice) * 100.0 / SUM(SUM(t.totalPrice)) OVER () AS revenue_share_pct FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' AND f.country = 'US' GROUP BY t.paymentMethod ORDER BY revenue DESC;

-- turn C3: How many transactions happened on each day of the week across all franchises in 2024-05?
SELECT date_format(t.dateTime, 'EEEE') AS day_of_week, COUNT(DISTINCT t.transactionID) AS transactions FROM samples.bakehouse.sales_transactions t WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' GROUP BY day_of_week ORDER BY transactions DESC;

-- turn C4: Which hour of the day had the most transactions in 2024-05, and how many?
SELECT HOUR(t.dateTime) AS hour_of_day, COUNT(DISTINCT t.transactionID) AS transactions FROM samples.bakehouse.sales_transactions t WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' GROUP BY hour_of_day ORDER BY transactions DESC LIMIT 1;

-- turn C5: What is the average price per unit by product in 2024-Q2?
SELECT t.product, SUM(t.totalPrice) / SUM(t.quantity) AS avg_unit_price FROM samples.bakehouse.sales_transactions t WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' GROUP BY t.product ORDER BY t.product;

-- turn C6: Which payment method has the highest average transaction value at Australian franchises in 2024-Q2?
SELECT t.paymentMethod, SUM(t.totalPrice) / COUNT(DISTINCT t.transactionID) AS avg_transaction_value FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' AND f.country = 'Australia' GROUP BY t.paymentMethod ORDER BY avg_transaction_value DESC LIMIT 1;

-- turn C7: How many units of Golden Gate Ginger were sold at franchises in Japan in 2024-05?
SELECT SUM(t.quantity) AS units_sold FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' AND f.country = 'Japan' AND t.product = 'Golden Gate Ginger';

-- turn C8: Show revenue and units sold for Outback Oatmeal by franchise country in 2024-Q2.
SELECT f.country, SUM(t.totalPrice) AS revenue, SUM(t.quantity) AS units_sold FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-04-01' AND t.dateTime < TIMESTAMP'2024-07-01' AND t.product = 'Outback Oatmeal' GROUP BY f.country ORDER BY revenue DESC;

-- turn C9: How many transactions were paid with visa at franchises in Canada in 2024-05?
SELECT COUNT(DISTINCT t.transactionID) AS transactions FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= TIMESTAMP'2024-05-01' AND t.dateTime < TIMESTAMP'2024-06-01' AND f.country = 'Canada' AND t.paymentMethod = 'visa';
