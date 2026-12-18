# Report: Fulfillment and quality (as produced by Genie, build 2)

Persona: Fulfillment and quality lead. Build 2, wave 2-16, session 78, job run 178094543742064. One Genie conversation (`01f1fb08c82d1458a2b9f137c0c4c6f5`) on space `01f1e8a428241105b01bbc2f4e355e30`, started 2026-12-18T17:30:56Z. Ground truth (unchanged file, md5 `2572b3c32538f64037e78fc3e054a158`) ran 17:21:22Z-17:21:30Z the same day, before the conversation. Text below is Genie's reply per turn (cut at about 260 characters).

| Turn | Question | Metric view used | Genie answer | Grade |
|---|---|---|---|---|
| 1 | What is the overall on-time shipping rate across all line items? | fulfillment | The overall on-time shipping rate across all line items is 49.59%. | correct |
| 2 | Break that down by ship mode. | fulfillment | Ranging from 49.54% to 49.62% across 7 ship modes: AIR 49.54%, FOB 49.62%, MAIL 49.60%, RAIL 49.57%, REG AIR 49.58% ... SHIP highest at 49.62%. | correct |
| 3 | Which ship mode performs worst? | fulfillment | The worst-performing ship mode is AIR, with an on-time shipping rate of 49.54%. | correct |
| 4 | How many line items were received after their commit date? | fulfillment | There were 18,968,104 line items received after their commit date. | correct |
| 5 | Show those late receipts by ship mode for line items received in 1994. | fulfillment | For line items received in 1994: AIR 412,427, RAIL 411,772, REG AIR 411,686, FOB 411,123, SHIP 410,984 ... MAIL lowest at 410,393. | correct |
| 6 | What is the overall return rate as the share of quantity returned? | returns | The overall return rate as the share of quantity returned is 24.70%. | correct |
| 7 | Break the return rate down by order priority. | returns | 1-URGENT 24.70%, 2-HIGH 24.71%, 3-MEDIUM 24.68%, 4-NOT SPECIFIED 24.67%, 5-LOW 24.73%. | correct |
| 8 | Same breakdown, but only for orders placed in 1993. | returns | For orders placed in 1993: 1-URGENT 50.07%, 2-HIGH 50.03%, 3-MEDIUM 49.87%, 4-NOT SPECIFIED 50.10%, 5-LOW 50.05%. | correct (quantity basis kept from turn 7) |
| 9 | What is the average order fulfillment cycle time in days, from order date to receipt date, per line item? | fulfillment | The average order fulfillment cycle time per line item is 76.49805303669575 days. | correct |
| 10 | Break the cycle time down by order priority. | fulfillment | 2-HIGH 76.509, 1-URGENT 76.505, 3-MEDIUM 76.504, 4-NOT SPECIFIED 76.487, 5-LOW 76.485 days. | correct |

Score: 10 correct, 0 partial, 0 wrong, 0 no_answer = **100.0%** (build 1: 90.0%). Every message reached `COMPLETED` with a query result.

Completeness: 10 of 10 sections answered. **Send as-is: yes**: the 1993 return rate now uses the quantity basis from the returns view.
