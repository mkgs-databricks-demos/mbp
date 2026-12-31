# L200-U — Customer Path and Versioning (OUTLINE, DRAFT)

Matthew Giglia | Field Engineering
Version: 0.1-outline (DRAFT) | Date: 2026-12-31 | Status: outline for the small-builds review gate; full L200 after owner approval

**Parent:** [L100 v0.3 outline](L100-v0.3-outline.DRAFT.md) (current: [L100 v0.2](L100-genie-ontology-modeled-knowledge-sdk.md))
**Build:** 9 | **Size:** M | **Branch / PR:** one branch and one PR to `main` for this build
**Research:** [build 9 unknowns](../research/2026-12-31_build-9-customer-path-versioning-unknowns.md)

## 1. Overview

* Prove the release end to end on one pinned version and give customers cost and time expectations.

## 2. Dependencies

* Build 8

## 3. Design (outline)

* C1 regression run on one pinned version; C2 one SDK version per child build; C18 both customer-path roots
* Observation 42
* Job tags for per-run cost (project, domain, build, sdk_version)
* Run-time sizing guidance (minutes per table and per benchmark question)

## 4. Requests and observations closed

* C1, C2, C18; observation 42; field finding 8-14 hour runs

## 5. Non-functional requirements

* Gates fail on a version mismatch unless an owner re-pin decision exists

## 6. Testing

* Run kit test for version mismatch; regression child build

## 7. Deployment and release

* Released with build 9

## Open questions

1. Which public sample catalog for the regression child?
