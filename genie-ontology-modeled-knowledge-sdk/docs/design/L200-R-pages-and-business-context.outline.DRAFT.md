# L200-R — Pages and Business Context (OUTLINE, DRAFT)

Matthew Giglia | Field Engineering
Version: 0.1-outline (DRAFT) | Date: 2026-12-31 | Status: outline for the small-builds review gate; full L200 after owner approval

**Parent:** [L100 v0.3 outline](L100-v0.3-outline.DRAFT.md) (current: [L100 v0.2](L100-genie-ontology-modeled-knowledge-sdk.md))
**Build:** 6 | **Size:** M | **Branch / PR:** one branch and one PR to `main` for this build
**Research:** [build 6 unknowns](../research/2026-12-31_build-6-pages-context-unknowns.md)

## 1. Overview

* Pages that add process and impact context, reviewed by stewards in a development domain before publishing.

## 2. Dependencies

* Build 5 (CMK pre-check, domain readiness)
* Request C5

## 3. Design (outline)

* Page templates: process and impact context, not definitions; no fields duplicated from metric view comments; related-term Pages; local sources before web sources
* Multi-step Page and wiki tuning
* Steward review in a development domain; written review process (repository PR or Ontology Manager); note that drafts are visible early
* C5: wikis re-applied after every registration; wave 15 check lists every wiki
* Observations 39, 71, 73
* Structured business-process intake template (an input file)
* External metadata catalogs via MCP as optional context inputs
* Importing prior ontology or graph assets (CSV term lists first)

## 4. Requests and observations closed

* C5; observations 39, 71, 73; field findings on duplicated definitions and web dependence

## 5. Non-functional requirements

* Pages stay DRAFT by default (D8)

## 6. Testing

* Template lint; wiki survival integration check

## 7. Deployment and release

* Released with build 6

## Open questions

1. Default review path: repository PR or Ontology Manager?
2. Which external catalogs to support first?
