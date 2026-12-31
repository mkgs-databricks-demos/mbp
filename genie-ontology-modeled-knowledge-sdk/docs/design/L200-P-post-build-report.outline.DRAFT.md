# L200-P — Post-build Report and Next-build Loop (OUTLINE, DRAFT)

Matthew Giglia | Field Engineering
Version: 0.1-outline (DRAFT) | Date: 2026-12-31 | Status: outline for the small-builds review gate; full L200 after owner approval

**Parent:** [L100 v0.3 outline](L100-v0.3-outline.DRAFT.md) (current: [L100 v0.2](L100-genie-ontology-modeled-knowledge-sdk.md))
**Build:** 4 | **Size:** M-L | **Branch / PR:** one branch and one PR to `main` for this build
**Research:** [post-build report research](../research/2026-12-31_post-build-report-and-next-build-loop.md)

## 1. Overview

* Every build ends with a next-steps report and a business-facing open-questions document; answers come back as an input and drive the next build plan.
* Diagram [09](../diagrams/mermaid/09_post_build_report_loop.md).

## 2. Dependencies

* Build 3 (release and customer-facing docs)
* Optional inputs from builds 5, 7, 8 (degrades gracefully)
* Framework: Build Waves planner for the plan request; `rerun_sessions` after the Level 5 PR

## 3. Design (outline)

* New report wave (proposed wave 17) with a report session using a new `ontology-next-steps` skill
* `docs/report/next_steps.md`: open questions, data quality findings with proving queries, governance advice (column comments, tags, certification), silver suggestions, likely subject experts (Unity Ontology functions, roles by default), MCPs to add, sub-agents, test plans and SDLC; each item with suggested owner role and order
* `docs/report/open_questions.md` with stable ids; answers in `docs/inputs/answers/<build>.md` (`answers_files` setting); wave 0 reports answered and open ids
* Next-build planner skill: answers plus report become a Build Waves plan request (which waves to re-run, inputs changed, decisions)
* Restart-vs-follow-up guidance with rules (scope or model change means re-run the initial build)
* Run-vs-run comparison `docs/report/run_comparison.md` (like-for-like on shared ids and splits, SDK versions)

## 4. Requests and observations closed

* Field asks: one open-questions document per build, answers as an input; restart guidance
* Request C10 (like-for-like comparison) partly

## 5. Non-functional requirements

* Proving queries are read-only, bounded and never return sensitive values
* Report readable by a business owner without SDK knowledge

## 6. Testing

* Fixture project with all inputs, and one with inputs missing; answer parsing; comparison on two fixture builds

## 7. Deployment and release

* New skill published with the release; run kit gets the report wave; scaffold copies templates

## Open questions

1. Report wave placement: after preview recommendations or last?
2. Name individuals as subject experts, or roles and groups only by default?
3. Answers format: markdown with ids or a sheet?
