# L200-Q — Pre-flight and Setup (OUTLINE, DRAFT)

Matthew Giglia | Field Engineering
Version: 0.1-outline (DRAFT) | Date: 2026-12-31 | Status: outline for the small-builds review gate; full L200 after owner approval

**Parent:** [L100 v0.3 outline](L100-v0.3-outline.DRAFT.md) (current: [L100 v0.2](L100-genie-ontology-modeled-knowledge-sdk.md))
**Build:** 5 | **Size:** M | **Branch / PR:** one branch and one PR to `main` for this build
**Research:** [build 5 unknowns](../research/2026-12-31_build-5-preflight-unknowns.md)

## 1. Overview

* Fail fast before discovery: access, inputs, workspace readiness, scope hygiene and naming.

## 2. Dependencies

* Build 4 (findings feed the report)
* Request C14, C15

## 3. Design (outline)

* Column readability: run-as identity reads every in-scope column; null-rate sample per column; masked or unreadable columns listed; block on unreadable required columns
* System-catalog access check (`system.access`, `system.query`, `information_schema`) with graceful fallback
* Declared inputs exist up front (supplemental dirs, ERD and dictionary files, BI import dirs, answers files)
* Workspace readiness probe: previews, Genie Code budget and concurrency (3b-S1), dev catalog grants, warehouse max clusters
* Scope filter for dev/temp/backup tables (`scope_filter.exclude_patterns`), view dedupe and masked-twin warning
* CMK and missing-domain pre-check for Pages and snippets, with a repo-only Pages fallback
* Per-target `name_prefix` and tags when targets share a workspace
* C14 (monitor CAN_READ, ignored status dir), C15 (skill defaults, release wheel path, scratch schema, UC skill ids)
* Guides: run-as (owner, service principal, ABAC) and shared production install

## 4. Requests and observations closed

* C14, C15; observations 61, 72; field findings on column access, late inputs, twins, dev tables, CMK, shared workspaces

## 5. Non-functional requirements

* Pre-flight under 10 minutes for 600 assets (sampled checks)
* Read-only

## 6. Testing

* Unit tests per probe with fixtures; a fixture with a masked twin and a row-filtered table

## 7. Deployment and release

* Released with build 5; inputs report gains sections

## Open questions

1. Block or warn when some in-scope columns are unreadable?
2. CMK detection method if no read-only signal exists?
