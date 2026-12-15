---
term: Return Flag
synonyms: [l_returnflag]
domain: tpch_supply_chain
subdomain: fulfillment
related_terms: [Return Rate]
sources: ['https://www.tpc.org/tpch/']
values_from_eda: true
---

## Definition

A one-character code on each line item that indicates its return status.

## Data usage

Source tables: `samples.tpch.lineitem`

Dimension `l_returnflag`.

## Values from EDA

values_from_eda: true

Column `l_returnflag`: observed values `A`, `N`, `R`. `R` = returned; meaning of `A` and `N`: not confirmed.
