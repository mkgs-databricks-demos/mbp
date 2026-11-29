-- Ground truth for report r1 (Regional Operations Director). Source tables only (samples.bakehouse.*). Read-only.
-- One statement per turn; each statement is preceded by its turn id and question.

-- r1-t01: What were total gross sales across all franchises?
SELECT SUM(totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions;

-- r1-t02: And how many transactions was that?
SELECT COUNT(DISTINCT transactionID) AS transactions FROM samples.bakehouse.sales_transactions;

-- r1-t03: What was the average transaction value?
SELECT ROUND(SUM(totalPrice)/COUNT(DISTINCT transactionID),2) AS avg_transaction_value FROM samples.bakehouse.sales_transactions;

-- r1-t04: Which 5 franchises had the highest gross sales?
SELECT f.franchiseID, f.name, SUM(t.totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID=f.franchiseID GROUP BY f.franchiseID, f.name ORDER BY gross_sales DESC LIMIT 5;

-- r1-t05: How many units did the top one sell?
SELECT f.name, SUM(t.quantity) AS units FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID=f.franchiseID GROUP BY f.franchiseID, f.name ORDER BY SUM(t.totalPrice) DESC LIMIT 1;

-- r1-t06: Which store country had the highest gross sales?
SELECT f.country, SUM(t.totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID=f.franchiseID GROUP BY f.country ORDER BY gross_sales DESC LIMIT 1;

-- r1-t07: Break down gross sales by franchise size.
SELECT f.size, SUM(t.totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID=f.franchiseID GROUP BY f.size ORDER BY gross_sales DESC;

-- r1-t08: What is the average gross sales per franchise in Japan?
SELECT ROUND(SUM(t.totalPrice)/COUNT(DISTINCT t.franchiseID),2) AS sales_per_franchise FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID=f.franchiseID WHERE f.country='Japan';

-- r1-t09: Which franchise city had the lowest gross sales?
SELECT f.city, SUM(t.totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID=f.franchiseID GROUP BY f.city ORDER BY gross_sales ASC LIMIT 1;

-- r1-t10: How many franchises are there in the US?
SELECT COUNT(DISTINCT franchiseID) AS franchises FROM samples.bakehouse.sales_franchises WHERE country='US';
