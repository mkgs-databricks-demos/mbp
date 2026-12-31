# L200-T — Benchmark and Tuning Integrity (OUTLINE, DRAFT)

Matthew Giglia | Field Engineering
Version: 0.1-outline (DRAFT) | Date: 2026-12-31 | Status: outline for the small-builds review gate; full L200 after owner approval

**Parent:** [L100 v0.3 outline](L100-v0.3-outline.DRAFT.md) (current: [L100 v0.2](L100-genie-ontology-modeled-knowledge-sdk.md))
**Build:** 8 | **Size:** M-L | **Branch / PR:** one branch and one PR to `main` for this build
**Research:** [build 8 unknowns](../research/2026-12-31_build-8-benchmark-integrity-unknowns.md)

## 1. Overview

* Benchmarks that measure what users experience and tuning that reports honestly.

## 2. Dependencies

* Builds 6 and 7

## 3. Design (outline)

* C7-C11 (plan outcomes, split integrity, unmodeled retag, copied benchmarks, authoring checks)
* Observations 20-23, 37, 38, 41; observation 25 spike (source-table ground truth)
* Customer success questions as a required input and a gate
* Benchmark size and stopping guidance
* Chat and Agent mode scored side by side (Agent when the API allows)
* Shared harness and rubric; test hand-off and business sign-off

## 4. Requests and observations closed

* C7-C11; observations listed; field finding Chat below Agent

## 5. Non-functional requirements

* Evaluation time budgeted (about one question per minute)

## 6. Testing

* Defect fixtures per check; mode matrix test

## 7. Deployment and release

* Released with build 8

## Open questions

1. Minimum success questions per domain?
2. Gate on Agent mode when available, or record only?
