# L200-S — Silver-first Modeling and Agent Composition (OUTLINE, DRAFT)

Matthew Giglia | Field Engineering
Version: 0.1-outline (DRAFT) | Date: 2026-12-31 | Status: outline for the small-builds review gate; full L200 after owner approval

**Parent:** [L100 v0.3 outline](L100-v0.3-outline.DRAFT.md) (current: [L100 v0.2](L100-genie-ontology-modeled-knowledge-sdk.md))
**Build:** 7 | **Size:** M | **Branch / PR:** one branch and one PR to `main` for this build
**Research:** [agent composition](../research/2026-12-31_agent-composition-tables-vs-metric-views.md), [build 7 unknowns](../research/2026-12-31_build-7-silver-first-unknowns.md)

## 1. Overview

* Model on silver by default; gold and lineage are join and measure evidence; decide per table how it is exposed to Genie.
* Diagram [10](../diagrams/mermaid/10_agent_composition_decision.md).

## 2. Dependencies

* Build 5 (scope filter, row-filter and twin detection)
* Requests C3, C12, C13; framework scratch-DDL authorization for C3

## 3. Design (outline)

* Silver default (`layer_preference`), gold evidence materialized at gold grain where useful
* Row-filter artifacts separated from real data quality issues in EDA
* C12 local keys and hierarchies; C3 DDL probe in wave 0; C13 `mv_first` self-check
* Agent composition session 05b writes `docs/research/agent_composition.md` per source table (metric views only, alongside, table sub-agent, exclude) with evidence; rules R1-R5
* Respects the 50-source limit with a reserve, no cross-sub-agent joins, `subagents_mode` default suggest, `regulated_domain` forces off
* Read by sessions 08 and 08c; the routing benchmark tests table sub-agents
* Placement: deploy waves are single-session, so 05b cannot share wave 3 with registration; proposed wave 2 next to 05, or a new wave after registration

## 4. Requests and observations closed

* C3, C12, C13; observation 24; field findings on lost dimensions and orphan joins

## 5. Non-functional requirements

* No extra warehouse load beyond one bounded evidence query per gold table

## 6. Testing

* Fixtures: gold aggregate equality, row-filtered orphan join, local key; composition rules on a fixture agent near 50 sources

## 7. Deployment and release

* Released with build 7

## Open questions

1. Placement of 05b (wave 2 or new wave)?
2. One table sub-agent per domain or per subdomain?
3. Source reserve size?
