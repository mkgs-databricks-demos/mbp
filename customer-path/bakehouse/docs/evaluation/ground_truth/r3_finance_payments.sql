-- Ground truth for report r3 (Finance and Payments Analyst). Source tables only (samples.bakehouse.*). Read-only.
-- One statement per turn; each statement is preceded by its turn id and question.

-- r3-t01: What share of transactions used each payment method?
SELECT paymentMethod, ROUND(100*COUNT(DISTINCT transactionID)/SUM(COUNT(DISTINCT transactionID)) OVER (),2) AS pct_transactions FROM samples.bakehouse.sales_transactions GROUP BY paymentMethod ORDER BY pct_transactions DESC;

-- r3-t02: What were gross sales by payment method?
SELECT paymentMethod, SUM(totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions GROUP BY paymentMethod ORDER BY gross_sales DESC;

-- r3-t03: Which payment method has the highest average transaction value?
SELECT paymentMethod, ROUND(SUM(totalPrice)/COUNT(DISTINCT transactionID),2) AS atv FROM samples.bakehouse.sales_transactions GROUP BY paymentMethod ORDER BY atv DESC LIMIT 1;

-- r3-t04: Which day had the highest gross sales?
SELECT DATE(dateTime) AS day, SUM(totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions GROUP BY DATE(dateTime) ORDER BY gross_sales DESC LIMIT 1;

-- r3-t05: What were gross sales on May 17, 2024?
SELECT SUM(totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions WHERE DATE(dateTime)=DATE'2024-05-17';

-- r3-t06: What were total gross sales from May 1 through May 7, 2024?
SELECT SUM(totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions WHERE DATE(dateTime) BETWEEN DATE'2024-05-01' AND DATE'2024-05-07';

-- r3-t07: What were visa gross sales at US franchises?
SELECT SUM(t.totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID=f.franchiseID WHERE f.country='US' AND t.paymentMethod='visa';

-- r3-t08: How many transactions had a quantity greater than 20 units?
SELECT COUNT(DISTINCT transactionID) AS transactions FROM samples.bakehouse.sales_transactions WHERE quantity>20;

-- r3-t09: What were total gross sales on weekend days (Saturday and Sunday)?
SELECT SUM(totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions WHERE DAYOFWEEK(dateTime) IN (1,7);

-- r3-t10: What percentage of gross sales at Japanese franchises was paid with mastercard?
SELECT ROUND(100*SUM(CASE WHEN t.paymentMethod='mastercard' THEN t.totalPrice END)/SUM(t.totalPrice),2) AS pct FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID=f.franchiseID WHERE f.country='Japan';
