# Tuning Plan 01

**Baseline:** tuning 69.3% (70/101), holdout 72.7% (24/33)

**Failures triaged:** 31 tuning-split questions

**Follow-up chains:** 0/8 correct (0/24 turns correct) — all chains failed at baseline

**Status:** planned


## Join issue (13 questions)


### Metric view(s): mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales


**Ladder step:** 7 (join fix)

**Question IDs:** x-011, x-013, x-035, x-010, x-032, x-012

**Expected effect:** Improve accuracy on these 6 question(s)

**Status:** planned


- `x-011`: "How many units did each buying customer take home per week on average?" (type: cross_view) missing views in actual SQL: ['mv_bakehouse_retail_sales_sales']

- `x-013`: "What are the average check and the average number of visits per customer across the whole chain?" (type: cross_view) missing views in actual SQL: ['mv_bakehouse_retail_sales_customer_activity']

- `x-035`: "Show units sold and customer transactions for each quarter start date." (type: cross_view) missing views in actual SQL: ['mv_bakehouse_retail_sales_customer_activity']

- `x-010`: "Week by week, how many items did we sell and how many different customers bought?" (type: cross_view) missing views in actual SQL: ['mv_bakehouse_retail_sales_customer_activity']

- `x-032`: "How did customer spend split by gender at stores in Japan?" (type: cross_view) missing views in actual SQL: ['mv_bakehouse_retail_sales_sales']

- `x-012`: "Give me the headline numbers for the network: total revenue, number of transactions and number of unique customers." (type: cross_view) missing views in actual SQL: ['mv_bakehouse_retail_sales_customer_activity']



### Metric view(s): mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_supplier_coverage


**Ladder step:** 7 (join fix)

**Question IDs:** x-048

**Expected effect:** Improve accuracy on these 1 question(s)

**Status:** planned


- `x-048`: "For each franchise size, how many unique customers shopped at the store with the most buyers?" (type: cross_view) missing views in actual SQL: ['mv_bakehouse_retail_sales_supplier_coverage']



### Metric view(s): mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage


**Ladder step:** 7 (join fix)

**Question IDs:** x-016, x-025, x-029, x-014, x-042, x-015

**Expected effect:** Improve accuracy on these 6 question(s)

**Status:** planned


- `x-016`: "For each store country, compare revenue with the share of franchises that have a supplier on file." (type: cross_view) missing views in actual SQL: ['mv_bakehouse_retail_sales_supplier_coverage']

- `x-025`: "By store country, how many franchises does each supplier serve on average, and what was the revenue?" (type: cross_view) missing views in actual SQL: ['mv_bakehouse_retail_sales_sales']

- `x-029`: "What were daily transactions at stores with no supplier on file?" (type: cross_view) missing views in actual SQL: ['mv_bakehouse_retail_sales_sales']

- `x-014`: "How many stores are in the franchise network, and how many of them recorded at least one sale?" (type: cross_view) missing views in actual SQL: ['mv_bakehouse_retail_sales_sales']

- `x-042`: "By store country, how many approved suppliers are there and what did those stores sell?" (type: cross_view) missing views in actual SQL: ['mv_bakehouse_retail_sales_sales']

- `x-015`: "By store country, how many franchises are there, how many sold something, and what did they sell?" (type: cross_view) missing views in actual SQL: ['mv_bakehouse_retail_sales_sales']



## Synonym gap (12 questions)


### Metric view(s): mv_bakehouse_retail_sales_customer_activity


**Ladder step:** 2 (synonyms)

**Question IDs:** a-008

**Expected effect:** Improve accuracy on these 1 question(s)

**Status:** planned


- `a-008`: "Which 5 customer states have the most active customers?" (type: breakdown) SQL ran, views present, wrong result



### Metric view(s): mv_bakehouse_retail_sales_customer_activity, mv_bakehouse_retail_sales_sales


**Ladder step:** 2 (synonyms)

**Question IDs:** x-008

**Expected effect:** Improve accuracy on these 1 question(s)

**Status:** planned


- `x-008`: "Which store had the most unique buyers, and in which city is it?" (type: cross_view) SQL ran, views present, wrong result



### Metric view(s): mv_bakehouse_retail_sales_sales


**Ladder step:** 2 (synonyms)

**Question IDs:** b-020, b-023

**Expected effect:** Improve accuracy on these 2 question(s)

**Status:** planned


- `b-020`: "What was the average ticket per quarter?" (type: time) SQL ran, views present, wrong result

- `b-023`: "Which 10 stores had the highest sales? Show store id and name." (type: breakdown) SQL ran, views present, wrong result



### Metric view(s): mv_bakehouse_retail_sales_sales, mv_bakehouse_retail_sales_supplier_coverage


**Ladder step:** 2 (synonyms)

**Question IDs:** x-047, x-005, x-054, x-004, x-031, x-021, x-039, x-043

**Expected effect:** Improve accuracy on these 8 question(s)

**Status:** planned


- `x-047`: "What's the average selling price at stores by supplier size?" (type: cross_view) SQL ran, views present, wrong result

- `x-005`: "What is the average ticket at stores grouped by the size of their supplier?" (type: cross_view) SQL ran, views present, wrong result

- `x-054`: "What was the single largest sale (transaction id and amount) at a store with no supplier on file?" (type: cross_view) SQL ran, views present, wrong result

- `x-004`: "How many baked goods were sold by stores, grouped by the continent their supplier is on?" (type: cross_view) SQL ran, views present, wrong result

- `x-031`: "What is the product mix by revenue at stores with and without a supplier record?" (type: cross_view) SQL ran, views present, wrong result

- `x-021`: "What share of transactions used each card type at stores with and without a supplier record?" (type: cross_view) SQL ran, views present, wrong result

- `x-039`: "Which ten cities have the most sales among stores that have a supplier on file?" (type: cross_view) SQL ran, views present, wrong result

- `x-043`: "What share of sales value was paid with each card type, grouped by the store's supplier continent?" (type: cross_view) SQL ran, views present, wrong result



## Filter / edge (6 questions)


### Metric view(s): mv_bakehouse_retail_sales_sales


**Ladder step:** 5 (expression/FILTER)

**Question IDs:** b-012, b-029, b-013, b-014, b-015, b-030

**Expected effect:** Improve accuracy on these 6 question(s)

**Status:** planned


- `b-012`: "What is the tender mix by number of transactions?" (type: ratio) SQL ran but wrong result; filter or expression issue

- `b-029`: "What were sales in US stores?" (type: filter) SQL ran but wrong result; filter or expression issue

- `b-013`: "What share of sales dollars was paid by each payment method?" (type: ratio) SQL ran but wrong result; filter or expression issue

- `b-014`: "What percentage of revenue comes from each product?" (type: ratio) SQL ran but wrong result; filter or expression issue

- `b-015`: "What share of units sold is each product?" (type: ratio) SQL ran but wrong result; filter or expression issue

- `b-030`: "How many transactions did XL-size stores record?" (type: filter) SQL ran but wrong result; filter or expression issue


