-- Ground truth for report r4 (Customer and Supply Insights Analyst). Source tables only (samples.bakehouse.*). Read-only.
-- One statement per turn; each statement is preceded by its turn id and question.

-- r4-t01: How many distinct customers made at least one purchase?
SELECT COUNT(DISTINCT customerID) AS customers FROM samples.bakehouse.sales_transactions;

-- r4-t02: What is the revenue per customer?
SELECT ROUND(SUM(totalPrice)/COUNT(DISTINCT customerID),2) AS revenue_per_customer FROM samples.bakehouse.sales_transactions;

-- r4-t03: Which customer continent generated the highest gross sales?
SELECT c.continent, SUM(t.totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID=c.customerID GROUP BY c.continent ORDER BY gross_sales DESC LIMIT 1;

-- r4-t04: On average, how many transactions does each customer make?
SELECT ROUND(COUNT(DISTINCT transactionID)/COUNT(DISTINCT customerID),2) AS purchase_frequency FROM samples.bakehouse.sales_transactions;

-- r4-t05: How many customers made more than 15 transactions?
SELECT COUNT(*) AS customers FROM (SELECT customerID FROM samples.bakehouse.sales_transactions GROUP BY customerID HAVING COUNT(DISTINCT transactionID)>15);

-- r4-t06: Break down gross sales by customer gender.
SELECT c.gender, SUM(t.totalPrice) AS gross_sales FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_customers c ON t.customerID=c.customerID GROUP BY c.gender ORDER BY gross_sales DESC;

-- r4-t07: How many franchises have a supplier on record?
SELECT COUNT(DISTINCT f.franchiseID) AS franchises FROM samples.bakehouse.sales_franchises f JOIN samples.bakehouse.sales_suppliers s ON f.supplierID=s.supplierID;

-- r4-t08: Which supplier continent serves the most franchises?
SELECT s.continent, COUNT(DISTINCT f.franchiseID) AS franchises FROM samples.bakehouse.sales_franchises f JOIN samples.bakehouse.sales_suppliers s ON f.supplierID=s.supplierID GROUP BY s.continent ORDER BY franchises DESC LIMIT 1;

-- r4-t09: What share of transactions happened at franchises with no supplier on record?
SELECT ROUND(100*COUNT(DISTINCT CASE WHEN s.supplierID IS NULL THEN t.transactionID END)/COUNT(DISTINCT t.transactionID),2) AS pct FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID=f.franchiseID LEFT JOIN samples.bakehouse.sales_suppliers s ON f.supplierID=s.supplierID;

-- r4-t10: How many suppliers are approved?
SELECT COUNT(DISTINCT supplierID) AS suppliers FROM samples.bakehouse.sales_suppliers WHERE approved='Y';
