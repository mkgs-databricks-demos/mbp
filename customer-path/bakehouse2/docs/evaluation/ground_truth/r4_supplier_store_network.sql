-- Ground truth for report R4 (Supplier & Store Network), session 18, wave 14.
-- Pre-registered before the report is run. Runs over the source tables only (not metric views).
-- Cross-view turns (need sales and supplier data together): r4-t03, r4-t06, r4-t08.
-- Supplier joins are INNER: 21 of 48 franchises reference no listed supplier (data_model_summary.md); a Genie answer may add a null/unknown group, which is not graded against.

-- turn: r4-t01 | How many franchises are served by a supplier on our supplier list?
SELECT COUNT(DISTINCT f.franchiseID) AS franchises_served FROM samples.bakehouse.sales_franchises f JOIN samples.bakehouse.sales_suppliers s ON f.supplierID = s.supplierID;

-- turn: r4-t02 | How many franchises does each supplier continent serve?
SELECT s.continent AS supplier_continent, COUNT(DISTINCT f.franchiseID) AS franchises_served FROM samples.bakehouse.sales_franchises f JOIN samples.bakehouse.sales_suppliers s ON f.supplierID = s.supplierID GROUP BY s.continent ORDER BY franchises_served DESC;

-- turn: r4-t03 | What was 2024-Q2 gross sales revenue for franchises by their supplier's continent? (cross-view)
SELECT s.continent AS supplier_continent, SUM(t.totalPrice) AS gross_sales_revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID JOIN samples.bakehouse.sales_suppliers s ON f.supplierID = s.supplierID WHERE t.dateTime >= '2024-04-01' AND t.dateTime < '2024-07-01' GROUP BY s.continent ORDER BY gross_sales_revenue DESC;

-- turn: r4-t04 | What was average sales per store (gross sales revenue per franchise) by franchise size in 2024-Q2?
SELECT f.size AS franchise_size, SUM(t.totalPrice) / COUNT(DISTINCT t.franchiseID) AS sales_per_store FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE t.dateTime >= '2024-04-01' AND t.dateTime < '2024-07-01' GROUP BY f.size ORDER BY f.size;

-- turn: r4-t05 | Same, but only for US franchises.
SELECT f.size AS franchise_size, SUM(t.totalPrice) / COUNT(DISTINCT t.franchiseID) AS sales_per_store FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID WHERE f.country = 'US' AND t.dateTime >= '2024-04-01' AND t.dateTime < '2024-07-01' GROUP BY f.size ORDER BY f.size;

-- turn: r4-t06 | Show 2024-Q2 gross sales revenue by supplier ingredient. (cross-view)
SELECT s.ingredient AS supplier_ingredient, SUM(t.totalPrice) AS gross_sales_revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID JOIN samples.bakehouse.sales_suppliers s ON f.supplierID = s.supplierID WHERE t.dateTime >= '2024-04-01' AND t.dateTime < '2024-07-01' GROUP BY s.ingredient ORDER BY gross_sales_revenue DESC;

-- turn: r4-t07 | How much revenue did female customers generate at XL-size franchises?
SELECT SUM(t.totalPrice) AS gross_sales_revenue FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID JOIN samples.bakehouse.sales_customers c ON t.customerID = c.customerID WHERE c.gender = 'female' AND f.size = 'XL' AND t.dateTime >= '2024-04-01' AND t.dateTime < '2024-07-01';

-- turn: r4-t08 | Now count transactions instead of revenue by supplier continent. (cross-view)
SELECT s.continent AS supplier_continent, COUNT(DISTINCT t.transactionID) AS transactions FROM samples.bakehouse.sales_transactions t JOIN samples.bakehouse.sales_franchises f ON t.franchiseID = f.franchiseID JOIN samples.bakehouse.sales_suppliers s ON f.supplierID = s.supplierID WHERE t.dateTime >= '2024-04-01' AND t.dateTime < '2024-07-01' GROUP BY s.continent ORDER BY transactions DESC;
