# Genie Factory — Backlog

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: Phase 1 research (pre-review gate)

Sizes: **S** up to 2 days, **M** 3-5 days, **L** 1-2 weeks. Spikes come first; track 2 is proposed as the first build because it is the smallest and most deterministic (review question R1). Items are proposals until the review gate is approved.

| Track | ID | Item | Size | Depends on | Ref |
|---|---|---|---|---|---|
| Spikes | S1 | Unity Ontology MCP spike: tool inputs, output schemas, permission filtering (SP vs user), read-only policy, draft page payload, citation id match, usage limits | S | — | Research 01 |
| Spikes | S2 | Feedback and trace spike: Genie One vs Genie Agent audit and trace fields, join keys to ratings, retention, delivery lag, citations content, per-scope view with ABAC row filter, preview enablement per level | M | — | Research 02 |
| Spikes | S3 | Estate inventory spike: minimal metadata-only privilege set, lineage and co-usage coverage on a real estate, readability of platform-recommended domains | M | — | Research 03, 04 |
| Spikes | S4 | Launch automation spike: instance deploy from a job identity, run-job task per for_each iteration, Genie Code task throughput and rate limits, cost baseline per domain run by tag | M | — | Research 06 |
| Track 2 | F2-1 | Launch manifest JSON schema v0, every field mapped to an `sdk_config.json` field or a genie-build-waves vars field | S | — | L100 §5 |
| Track 2 | F2-2 | Renderer: manifest entry to `sdk_config.json`, vars file and scaffold arguments; sorted keys, stable output, sha256 per file; pytest with SDK `validate_config` | M | F2-1 | Diagram 03 |
| Track 2 | F2-3 | Validator: SDK `validate_config` and `check_access`, genie-build-waves `validate_manifest`; collision checks for project names, instance suffixes, build roots and Pages domains | M | F2-2 |  |
| Track 2 | F2-4 | Prepare job: `for_each` over domain keys read from the manifest file (lookup pattern), scaffold on feature branches, prepare report | M | F2-3 |  |
| Track 2 | F2-5 | Factory run report: per-domain status from each build ledger, verdicts, owner stops, cost by tag | M | F2-4 |  |
| Track 2 | F2-6 | Launch job (B2): bounded-concurrency `for_each` that runs setup and build jobs per domain | L | S4, F2-5 |  |
| Track 2 | F2-7 | `factory-launch` skill for Genie Code and Genie One: guide owner from approved manifest to launch | S | F2-4 |  |
| Track 1 | F1-1 | Inventory job and `estate_*` snapshot tables (metadata only, layer inference, scope rules) | M | S3 |  |
| Track 1 | F1-2 | Edge builder: lineage, co-usage (PMI weighted) and join edges from a daily rollup | M | F1-1 |  |
| Track 1 | F1-3 | Candidate builder: structural seeds plus community detection at two resolutions, bridge-table handling | L | F1-2 | Research 04 |
| Track 1 | F1-4 | `factory-domain-proposal` skill: Genie One session with Unity Ontology MCP and web research to name, describe and challenge candidates | M | S1, F1-3 |  |
| Track 1 | F1-5 | Proposal schema, markdown template and owner review checklist | S | S1 |  |
| Track 1 | F1-6 | Sizing against SDK limits: metric views per agent (50), router limits, split into subdomains | S | F1-3 | Research 05 |
| Track 1 | F1-7 | Compare proposals with platform-recommended and existing domains; conflict report | S | S1, S3 |  |
| Track 3 | F3-1 | Per-scope trace and audit views with ABAC row filter templates; grants script for owners | M | S2 |  |
| Track 3 | F3-2 | Collector job and `factory_feedback_finding` table (redacted excerpts plus pointers) | M | F3-1 |  |
| Track 3 | F3-3 | Finding classifier: wrong measure, missing dimension, join, routing, ambiguous term, data gap, permission, platform error | M | F3-2 |  |
| Track 3 | F3-4 | Map findings to SDK inputs (metric view, Page, relationship, instruction, example SQL, domain context) using the SDK tuning protocol | M | F3-3 |  |
| Track 3 | F3-5 | Tuning proposal generator: feature branch, new benchmark questions from failed questions, SDK benchmark before and after with holdout | L | F3-4 |  |
| Track 3 | F3-6 | Promotion path aligned with sdlc-best-practices (dev, test, UAT, production through CI/CD only) | S | F3-5 |  |
| Track 3 | F3-7 | Interactive review runbook for Genie Agent managers (Monitor tab, CAN MANAGE, Private conversations) | S | S2 |  |
| Track 4 | F4-1 | Snapshot diff: new, changed and dropped tables and columns; schema evolution report | M | F1-1 |  |
| Track 4 | F4-2 | Impact analysis to built domains (metric view sources, Pages data usage, agent data sources) | M | F4-1 |  |
| Track 4 | F4-3 | Scheduled upkeep job and report; proposals through the tuning path | M | F4-2, F3-5 |  |
| Track 4 | F4-4 | Industry research refresh per domain (starting context only) | S | F4-3 |  |
| Cross-cutting | X-1 | Project skeleton, research, glossary, pitch, diagrams, L100 outline, backlog, review artifact (this session) | S | — | done 2026-12-31 |
| Cross-cutting | X-2 | Render diagrams to SVG and HTML; Databricks-themed HTML of L100 and pitch | S | Review gate |  |
| Cross-cutting | X-3 | Full L100 | M | Review gate |  |
| Cross-cutting | X-4 | L200s per track (C1-C8) | L | X-3 |  |
| Cross-cutting | X-5 | Factory skills packaging and Unity Catalog publish (reuse SDK `skills_publish` pattern) | S | F2-7 |  |
| Cross-cutting | X-6 | Customer-neutral lint for docs and outputs (no names, hosts, ids) | S | — |  |
| Cross-cutting | X-7 | Root README topic row (owner edit) | S | Review gate |  |

## Summary

| Group | Items |
|---|---|
| Spikes | 4 |
| Track 2 | 7 |
| Track 1 | 7 |
| Track 3 | 7 |
| Track 4 | 4 |
| Cross-cutting | 7 |

Sizes: 14 S, 18 M, 4 L.

## Parallel work

* S1, S2, S3 and S4 can run in parallel (different owners or sessions).
* F2-1 to F2-3 need no spike and can start right after the review gate.
* Track 3 views (F3-1) wait only for S2; track 1 waits for S1 and S3.
