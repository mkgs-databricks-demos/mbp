-- Ground truth for report r2 (Product Category Manager). Source tables only (samples.bakehouse.*). Read-only.
-- One statement per turn; each statement is preceded by its turn id and question.

-- r2-t01: Which product sold the most units?
SELECT product, SUM(quantity) AS units FROM samples.bakehouse.sales_transactions GROUP BY product ORDER BY units DESC LIMIT 1;

-- r2-t02: Rank all products by gross sales.
SELECT product, SUM(totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions GROUP BY product ORDER BY gross_sales DESC;

-- r2-t03: What share of total gross sales came from Golden Gate Ginger?
SELECT ROUND(100*SUM(CASE WHEN product='Golden Gate Ginger' THEN totalPrice END)/SUM(totalPrice),2) AS pct_share FROM samples.bakehouse.sales_transactions;

-- r2-t04: What are the average units per transaction for each product?
SELECT product, ROUND(SUM(quantity)/COUNT(DISTINCT transactionID),2) AS units_per_transaction FROM samples.bakehouse.sales_transactions GROUP BY product ORDER BY product;

-- r2-t05: How many units of Tokyo Tidbits were sold at franchises in Japan?
SELECT SUM(t.quantity) AS units FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID=f.franchiseID WHERE f.country='Japan' AND t.product='Tokyo Tidbits';

-- r2-t06: Which product had the highest gross sales at Australian franchises?
SELECT t.product, SUM(t.totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID=f.franchiseID WHERE f.country='Australia' GROUP BY t.product ORDER BY gross_sales DESC LIMIT 1;

-- r2-t07: How many units of Pearly Pies were sold on May 10, 2024?
SELECT SUM(quantity) AS units FROM samples.bakehouse.sales_transactions WHERE product='Pearly Pies' AND DATE(dateTime)=DATE'2024-05-10';

-- r2-t08: Which product had the most transactions paid with amex?
SELECT product, COUNT(DISTINCT transactionID) AS transactions FROM samples.bakehouse.sales_transactions WHERE paymentMethod='amex' GROUP BY product ORDER BY transactions DESC LIMIT 1;

-- r2-t09: What is the average selling price per unit across all products?
SELECT ROUND(SUM(totalPrice)/SUM(quantity),2) AS avg_selling_price FROM samples.bakehouse.sales_transactions;

-- r2-t10: Which product had the lowest gross sales from May 1 to May 7, 2024?
SELECT product, SUM(totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions WHERE DATE(dateTime) BETWEEN DATE'2024-05-01' AND DATE'2024-05-07' GROUP BY product ORDER BY gross_sales ASC LIMIT 1;
