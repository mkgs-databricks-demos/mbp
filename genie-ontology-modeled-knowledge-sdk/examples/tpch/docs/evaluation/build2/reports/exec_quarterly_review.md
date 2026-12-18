# Report: Executive 1997 quarterly review (as produced by Genie, build 2)

Persona: VP Supply Chain. Build 2, wave 2-16, session 78, job run 178094543742064. One Genie conversation (`01f1fb07818b14019a7f35931223d211`) on space `01f1e8a428241105b01bbc2f4e355e30`, started 2026-12-18T17:21:48Z. Ground truth (unchanged file, md5 `4a8813aa35d07df61ddb9bac68a2c59f`) ran 17:20:49Z-17:20:59Z the same day, before the conversation. Text below is Genie's reply per turn (cut at about 260 characters).

| Turn | Question | Metric view used | Genie answer | Grade |
|---|---|---|---|---|
| 1 | What was total revenue for orders placed in 1997? | revenue | Total revenue for orders placed in 1997 was USD 165.25B. | correct |
| 2 | How does that compare with 1996? Show both years and the percent change. | revenue | Revenue was 165967723990.4606 in 1996 and 165246449758.4782 in 1997. That means 1997 was 0.43% lower than 1996, a decrease of about 721274231.98. | correct (long format: one row per year, pct change on the 1997 row) |
| 3 | Break the 1997 revenue down by customer region. | revenue | In 1997, revenue was spread fairly evenly across the five customer regions, with ASIA highest at $33.22B and AMERICA lowest at $32.90B. - ASIA: $33.22B - EUROPE: $33.10B - MIDDLE EAST: $33.07B - AFRICA: $32.95B - AMERICA: $32.90B ... | correct |
| 4 | Which of those regions grew the most in revenue from 1996 to 1997, in percent? | revenue | AFRICA grew the most in revenue from 1996 to 1997, with 0.020100% growth. Based on the result shown, AFRICA was the top-performing region on this measure. | correct (matches ground truth pct_change 0.020100) |
| 5 | How many orders were placed in 1997? | orders | There were 1,137,325 orders placed in 1997. | correct |
| 6 | What was the average order value in 1997, as revenue per order? | revenue | The average order value in 1997, measured as revenue per order, was $145,293.96. | correct |
| 7 | Show 1997 revenue by quarter. | revenue | 1997 revenue by quarter was $40.79B in 1997-Q1, $41.30B in 1997-Q2, $41.61B in 1997-Q3, and $41.55B in 1997-Q4. Revenue rose each quarter through Q3, then dipped slightly in Q4 ... | correct (quarters labelled 1997-Q1..Q4) |
| 8 | Which quarter was the strongest? | revenue | The strongest quarter in 1997 was 1997-Q3, with total revenue of 41.61B. | correct (1997-Q3 label) |
| 9 | What was the on-time shipping rate for line items on orders placed in 1997? | fulfillment | The on-time shipping rate for line items on orders placed in 1997 was 49.63%. | correct |
| 10 | And the same rate for 1996? | fulfillment | The on-time shipping rate for line items on orders placed in 1996 was 49.59%. | correct |

Score: 10 correct, 0 partial, 0 wrong, 0 no_answer = **100.0%** (build 1: 75.0%). Every message reached `COMPLETED` with a query result.

Completeness: 10 of 10 sections answered. **Send as-is: yes**: the shipping reliability section (turns 9-10) is now answered from the fulfillment view by order year, and quarters read as 1997-Q1..Q4.
