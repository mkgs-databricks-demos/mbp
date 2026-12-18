# Report: Procurement supplier profit and stock value (as produced by Genie, build 2)

Persona: Procurement lead. Build 2, wave 2-16, session 78, job run 178094543742064. One Genie conversation (`01f1fb085d8714829d6c0544a3b645d1`) on space `01f1e8a428241105b01bbc2f4e355e30`, started 2026-12-18T17:27:57Z. Ground truth (unchanged file, md5 `b251ceab9ec9adaf288ad293c2bba5a1`) ran 17:21:11Z-17:21:22Z the same day, before the conversation. Text below is Genie's reply per turn (cut at about 260 characters).

| Turn | Question | Metric view used | Genie answer | Grade |
|---|---|---|---|---|
| 1 | What is total profit across all years, where profit is revenue minus supply cost? | profit | Total profit across all years is $706.87B USD, based on the `Profit` measure defined as revenue minus supply cost. | correct |
| 2 | Break profit down by supplier region. | profit | ASIA $142.03B, AMERICA $141.98B, EUROPE $141.38B, MIDDLE EAST $141.25B, AFRICA $140.23B. | correct |
| 3 | For the most profitable region, show profit by supplier nation. | profit | For ASIA: INDIA $29.17B, INDONESIA $28.82B, CHINA $28.11B, VIETNAM $27.99B, JAPAN $27.94B. | correct |
| 4 | Show profit for suppliers in Germany by order year. | profit | Germany supplier profit by order year, 1992-1998: 1992 $4.31B, 1993 $4.30B, 1994 $4.31B, 1995 $4.28B, 1996 $4.30B ... dropped to $2.52B in 1998. | correct |
| 5 | What is the total inventory value, supply cost times available quantity, across all part suppliers? | supply_cost | The total inventory value across all part suppliers is USD 10.01T. | correct |
| 6 | Break inventory value down by supplier region. | supply_cost | ASIA $2.01T, AMERICA $2.01T, EUROPE $2.01T, MIDDLE EAST $2.00T, AFRICA $1.99T. | correct |
| 7 | Now only suppliers in Germany: which 10 parts have the highest inventory value? | supply_cost | Part 197009 (ECONOMY BRUSHED STEEL) $20.33M, Part 309586 (STANDARD BRUSHED STEEL) $19.52M, Part 631741 (LARGE POLISHED BRASS) $19.16M, ... (10 rows) | correct |
| 8 | How many suppliers are based in Germany? | supply_cost | There are 2,003 suppliers with `Supplier Nation = GERMANY`. | correct |
| 9 | What is the average unit supply cost for those German suppliers compared with all suppliers? | supply_cost | The average unit supply cost is 500.515406 for Germany and 500.555561 for all suppliers. | correct (one row per scope) |
| 10 | What was profit by order year for parts whose name contains 'green'? | profit | Profit for parts with names containing "green", 1992-1998: 1992 USD 5.85B, 1993 USD 5.84B, 1994 USD 5.85B, 1995 USD 5.80B, 1996 USD 5.84B ... | correct |

Score: 10 correct, 0 partial, 0 wrong, 0 no_answer = **100.0%** (build 1: 90.0%). Every message reached `COMPLETED` with a query result.

Completeness: 10 of 10 sections answered. **Send as-is: yes**: profit by supplier region (turn 2) is now answered.
