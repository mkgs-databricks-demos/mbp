# Report simulation personas (session 18, wave 14)

Four personas from the "Persona slice list" in `docs/research/02_kpi_definitions.md`. Each report is asked as ONE Genie conversation on the SDK's own agent (space `01f1fd09fe151831b3c5692dc3371949`, Chat mode), never the dashboard-created space. Every report uses a time grain (yyyy-Qn and/or yyyy-MM), a geography slice and a party slice, and includes a KPI follow-up that changes basis. Ground truth: `docs/evaluation/ground_truth/report_<id>_*.sql` over the source tables `samples.bakehouse.*`.

Data caveat (from `docs/data_profiles/data_model_summary.md`): transactions span 2024-05-01 to 2024-05-17 only, so 2024-Q2 and 2024-05 cover the same rows; franchise country uses `US`, customer country uses `USA`.

Cross-view turns (need two of the three metric views: sales, customer_activity, supplier_coverage) are marked `[cross-view]`.

## A. Executive (franchisor leadership)
* Time: 2024-Q2, 2024-05, day. Geography: franchise country. Party: franchise size.
* KPIs: Revenue, Franchise Sales per Location, Transaction Count, ATV, Units per Transaction, Revenue Growth, Sales by Supplier.
1. A1 What was total revenue by franchise country in 2024-Q2?
2. A2 Which three franchise countries had the most revenue in 2024-05?
3. A3 Show revenue by franchise size for 2024-Q2.
4. A4 What is the average revenue per franchise location by franchise size in 2024-Q2?
5. A5 How many transactions did franchises in Japan have in 2024-05?
6. A6 What was the average transaction value for Japan franchises in that month?
7. A7 Now give it as units per transaction instead of revenue per transaction. (KPI follow-up, basis change: revenue to units)
8. A8 What was system-wide revenue growth on 2024-05-16 compared with 2024-05-15, as a percentage?
9. A9 In 2024-Q2, how much revenue came from franchises whose supplier is in Asia, and how many franchises do those Asian suppliers serve? [cross-view]

## B. Field consultant (franchise business coach)
* Time: 2024-05, 2024-Q2. Geography: franchise city (Sydney, San Francisco, Japan cities), US. Party: franchise.
* KPIs: Revenue, top franchises, Product Mix Share, Transaction Count, ATV, Franchise Sales per Location.
1. B1 List the top 10 franchises by revenue in 2024-05, with franchise id, name and city.
2. B2 Which city had the highest revenue among US franchises in 2024-Q2, and how much?
3. B3 Show revenue by city for franchises in Japan in 2024-05.
4. B4 For the franchise with the highest revenue in 2024-05, show units sold by product.
5. B5 Now show that franchise's product mix as a share of revenue instead of units. (KPI follow-up, basis change: units to revenue)
6. B6 How many transactions did each franchise in Sydney have in 2024-Q2?
7. B7 What is the average transaction value at franchises in San Francisco in 2024-05?
8. B8 Among US franchises, which franchise size has the highest revenue per franchise in 2024-Q2?
9. B9 For the top 5 franchises by revenue in 2024-05, which supplier supplies each one and what ingredient does that supplier provide? [cross-view]

## C. Finance / operations and franchisee
* Time: 2024-05, 2024-Q2, day of week, hour. Geography: franchise country. Party: payment method, product.
* KPIs: Payment Mix Share, Transaction Count, Average Unit Price, ATV, Units Sold, Revenue.
1. C1 What share of transactions used each payment method in 2024-05, by franchise country? Use transaction count as the basis.
2. C2 For US franchises only, show the payment mix by revenue instead of by transaction count. (KPI follow-up, basis change: transactions to revenue)
3. C3 How many transactions happened on each day of the week across all franchises in 2024-05?
4. C4 Which hour of the day had the most transactions in 2024-05, and how many?
5. C5 What is the average price per unit by product in 2024-Q2?
6. C6 Which payment method has the highest average transaction value at Australian franchises in 2024-Q2?
7. C7 How many units of Golden Gate Ginger were sold at franchises in Japan in 2024-05?
8. C8 Show revenue and units sold for Outback Oatmeal by franchise country in 2024-Q2.
9. C9 How many transactions were paid with visa at franchises in Canada in 2024-05?

## D. Marketing (customer and loyalty)
* Time: 2024-Q2, 2024-05, yyyy-MM. Geography: customer country. Party: customer gender, franchise.
* KPIs: Active Customers, Purchase Frequency, Repeat Customer Rate, revenue per customer, ATV.
1. D1 How many active customers did we have by customer country in 2024-Q2?
2. D2 Break that down by customer gender as well.
3. D3 What is the purchase frequency (transactions per customer) by customer country in 2024-Q2?
4. D4 What is the repeat customer rate by customer country in 2024-Q2?
5. D5 How many female customers from Japan were active in 2024-05?
6. D6 Which 4 franchises had the most unique customers in 2024-05?
7. D7 What is revenue per active customer by customer country in 2024-Q2? [cross-view]
8. D8 Now give it per transaction instead of per customer. (KPI follow-up, basis change: customers to transactions)
9. D9 How many active customers were there by month in 2024 (as yyyy-MM)?
