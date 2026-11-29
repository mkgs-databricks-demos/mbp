# Report Personas — bakehouse_retail_sales (wave 14, session 18)

Independent report simulation. Personas and turns were written from `docs/research/**`, `docs/data_profiles/**` and the source tables in `docs/inputs_report.md` only. No file under `docs/tuning/` and no Genie Agent instructions were read. Each report runs as one Genie conversation on space `01f1eaeeac87195fa93d5b083cc91e84` (`docs/deployment/deployment_results.md`); later turns may rely on earlier context (for example "the top one"). Ground truth per turn is in `ground_truth/<report>.sql` (one labelled statement per turn), over `samples.bakehouse.*`, not the metric views.

Conventions used by the ground truth: gross sales = `SUM(totalPrice)`; transactions = `COUNT(DISTINCT transactionID)`; franchise geography = `sales_franchises` (store) columns; customer geography = `sales_customers`; franchises are grouped by `franchiseID` (two store names are reused); supplier joins are on `supplierID` (21 of 48 franchises have no supplier).

## r1 — Regional Operations Director
Monitors franchise network performance by store, country, city and size.

1. What were total gross sales across all franchises?
2. And how many transactions was that?
3. What was the average transaction value?
4. Which 5 franchises had the highest gross sales?
5. How many units did the top one sell?
6. Which store country had the highest gross sales?
7. Break down gross sales by franchise size.
8. What is the average gross sales per franchise in Japan?
9. Which franchise city had the lowest gross sales?
10. How many franchises are there in the US?

## r2 — Product Category Manager
Owns the six-product assortment; wants units, sales, share and basket by product and market.

1. Which product sold the most units?
2. Rank all products by gross sales.
3. What share of total gross sales came from Golden Gate Ginger?
4. What are the average units per transaction for each product?
5. How many units of Tokyo Tidbits were sold at franchises in Japan?
6. Which product had the highest gross sales at Australian franchises?
7. How many units of Pearly Pies were sold on May 10, 2024?
8. Which product had the most transactions paid with amex?
9. What is the average selling price per unit across all products?
10. Which product had the lowest gross sales from May 1 to May 7, 2024?

## r3 — Finance and Payments Analyst
Reconciles revenue by payment method and by day, including the partial last day.

1. What share of transactions used each payment method?
2. What were gross sales by payment method?
3. Which payment method has the highest average transaction value?
4. Which day had the highest gross sales?
5. What were gross sales on May 17, 2024?
6. What were total gross sales from May 1 through May 7, 2024?
7. What were visa gross sales at US franchises?
8. How many transactions had a quantity greater than 20 units?
9. What were total gross sales on weekend days (Saturday and Sunday)?
10. What percentage of gross sales at Japanese franchises was paid with mastercard?

## r4 — Customer and Supply Insights Analyst
Tracks customer reach and frequency, and supplier coverage of the franchise network.

1. How many distinct customers made at least one purchase?
2. What is the revenue per customer?
3. Which customer continent generated the highest gross sales?
4. On average, how many transactions does each customer make?
5. How many customers made more than 15 transactions?
6. Break down gross sales by customer gender.
7. How many franchises have a supplier on record?
8. Which supplier continent serves the most franchises?
9. What share of transactions happened at franchises with no supplier on record?
10. How many suppliers are approved?
