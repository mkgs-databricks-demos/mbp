-- Ground truth for report R1 (Franchise Country Ops Review), session 18, wave 14.
-- Pre-registered before the report is run. Runs over the source tables only (not metric views).
-- One statement per turn; each statement is preceded by its `-- turn:` header.

-- turn: r1-t01 | What was our total gross sales revenue in 2024-Q2?
SELECT SUM(totalPrice) AS gross_sales_revenue FROM samples.bakehouse.sales_transactions WHERE dateTime >= '2024-04-01' AND dateTime < '2024-07-01';

-- turn: r1-t02 | Break that down by franchise country.
SELECT f.country AS franchise_country, SUM(t.totalPrice) AS gross_sales_revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= '2024-04-01' AND t.dateTime < '2024-07-01' GROUP BY f.country ORDER BY gross_sales_revenue DESC;

-- turn: r1-t03 | For franchises in Japan, what was the average transaction value?
SELECT SUM(t.totalPrice) / COUNT(DISTINCT t.transactionID) AS average_transaction_value FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE f.country = 'Japan' AND t.dateTime >= '2024-04-01' AND t.dateTime < '2024-07-01';

-- turn: r1-t04 | And what were the units per transaction for those Japan franchises?
SELECT SUM(t.quantity) / COUNT(DISTINCT t.transactionID) AS units_per_transaction FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE f.country = 'Japan' AND t.dateTime >= '2024-04-01' AND t.dateTime < '2024-07-01';

-- turn: r1-t05 | Which 3 Japan franchises had the highest gross sales revenue?
SELECT f.franchiseID, f.name AS franchise_name, SUM(t.totalPrice) AS gross_sales_revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE f.country = 'Japan' AND t.dateTime >= '2024-04-01' AND t.dateTime < '2024-07-01' GROUP BY f.franchiseID, f.name ORDER BY gross_sales_revenue DESC LIMIT 3;

-- turn: r1-t06 | Split Japan franchise revenue by customer gender.
SELECT c.gender, SUM(t.totalPrice) AS gross_sales_revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE f.country = 'Japan' AND t.dateTime >= '2024-04-01' AND t.dateTime < '2024-07-01' GROUP BY c.gender;

-- turn: r1-t07 | Show daily gross sales revenue for Japan franchises in 2024-05 (one row per yyyy-MM-dd day).
SELECT date_format(t.dateTime, 'yyyy-MM-dd') AS day, SUM(t.totalPrice) AS gross_sales_revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE f.country = 'Japan' AND t.dateTime >= '2024-05-01' AND t.dateTime < '2024-06-01' GROUP BY 1 ORDER BY 1;

-- turn: r1-t08 | What share of Japan franchise transactions were paid with amex?
SELECT COUNT(DISTINCT CASE WHEN t.paymentMethod = 'amex' THEN t.transactionID END) / COUNT(DISTINCT t.transactionID) AS amex_transaction_share FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE f.country = 'Japan' AND t.dateTime >= '2024-04-01' AND t.dateTime < '2024-07-01';
