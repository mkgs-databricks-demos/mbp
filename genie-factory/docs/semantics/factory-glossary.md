# Genie Factory — Glossary Candidates

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: Phase 1 research (pre-review gate)

Terms used across the Genie Factory design, structured for Unity Catalog Pages (definition, business context, data usage, related terms, source). Factory reuses SDK terms such as Genie Ontology, Metric View and Genie Agent without redefining them (see `genie-ontology-modeled-knowledge-sdk/docs/semantics/sdk-glossary.md`).

## Estate Inventory

**Definition:** A metadata-only, permission-scoped record of the Unity Catalog estate in scope: catalogs, schemas, tables, columns, tags, lineage, usage and existing semantic assets, captured by the Factory inventory principal.

**Business Context:** The starting point for recommending domains. Its coverage equals what the inventory principal can see, so the principal and its grants are part of the record.

**Data Usage:** Built from information_schema, lineage and query history system tables, workspace APIs and Unity Ontology MCP reads; stored as estate_* tables keyed by snapshot_id.

**Related Terms:** Estate Snapshot, Domain Proposal, Upkeep Run

**Source:** Research 03

## Estate Snapshot

**Definition:** One immutable, dated capture of the Estate Inventory, identified by snapshot_id and a content hash.

**Business Context:** Proposals and launch manifests cite a snapshot, so every decision can be traced to the estate as it was.

**Data Usage:** estate_snapshot row plus child rows; upkeep runs diff consecutive snapshots.

**Related Terms:** Estate Inventory, Upkeep Run

**Source:** Research 03

## Domain Proposal

**Definition:** A reviewable recommendation that a set of tables forms a business domain (or subdomain), with name, description, suggested tag, evidence, readiness and confidence. Not a build trigger.

**Business Context:** Lets data owners decide where to invest in modeled knowledge, using evidence instead of guesswork.

**Data Usage:** domain_proposal.md and domain_proposal.json per snapshot; status proposed, accepted, modified, deferred or rejected.

**Related Terms:** Proposal Evidence, Launch Manifest, Domain Owner

**Source:** Research 04

## Proposal Evidence

**Definition:** The facts behind a Domain Proposal: graph cohesion and separation, top lineage and co-usage edges, ontology search hits, existing assets, platform-recommended domains and industry KPI context.

**Business Context:** Makes a proposal explainable and challengeable in review.

**Data Usage:** evidence block of the proposal record; final shape fixed after spike S1.

**Related Terms:** Domain Proposal

**Source:** Research 01, 04

## Launch Manifest

**Definition:** The owner-approved, versioned file that lists the domains and subdomains to build and the inputs each needs: sources, domain context, supplemental volumes, target location and run options.

**Business Context:** The single human decision point between recommendation and build. Nothing runs without it.

**Data Usage:** factory_launch_manifest.json in the Factory project, committed on a branch and approved by review; validated against a JSON schema.

**Related Terms:** Launch Contract, Domain Run, Domain Proposal

**Source:** L100 outline, diagram 03

## Launch Contract

**Definition:** The deterministic mapping from one Launch Manifest entry to GOMK SDK inputs: one sdk_config.json, one genie-build-waves vars file and the scaffold parameters, with a recorded hash.

**Business Context:** Guarantees that the same approved manifest always produces the same SDK runs, so reviews mean something.

**Data Usage:** Factory renderer and validator; outputs checked with the SDK validate_config and check_access and genie-build-waves validate_manifest.

**Related Terms:** Launch Manifest, Domain Run

**Source:** Research 06, diagram 03

## Domain Run

**Definition:** One GOMK SDK build for one approved domain: its project, bundles, genie-build-waves instance, build job runs and run report.

**Business Context:** The unit of work, cost and status that Factory tracks and reports.

**Data Usage:** factory_domain_run table: run id, domain, manifest hash, SDK version, job ids, verdict, cost by tag.

**Related Terms:** Launch Contract, Upkeep Run

**Source:** Research 06

## Feedback Finding

**Definition:** A normalized, redacted record of a production quality signal for a domain agent or Genie One answer: what was asked, what went wrong, evidence pointers (trace, response and rating ids), cited context and a classification.

**Business Context:** Turns scattered ratings and traces into a prioritized, reviewable work list.

**Data Usage:** factory_feedback_finding table; built by the collector principal from audit events and trace views.

**Related Terms:** Tuning Proposal, Collector Principal

**Source:** Research 02, diagram 04

## Tuning Proposal

**Definition:** A proposed change to modeled knowledge (metric view, Page, relationship, agent instruction, example SQL or domain context) that addresses one or more Feedback Findings, delivered in a feature branch with benchmark evidence.

**Business Context:** The only way production feedback reaches production: through review, tests and normal promotion, never by direct writes.

**Data Usage:** Feature branch plus tuning_proposal.md; benchmark before and after; owner approval; promotion through CI/CD.

**Related Terms:** Feedback Finding, Domain Run

**Source:** Diagram 04

## Upkeep Run

**Definition:** A scheduled Factory run that takes a new Estate Snapshot, detects new or changed assets and schema evolution, refreshes industry research and proposes metric view or agent changes in feature branches with a tuning plan.

**Business Context:** Keeps the ontology current as the estate changes, without silent drift.

**Data Usage:** factory_upkeep_run table and per-run change report; proposals follow the Tuning Proposal path.

**Related Terms:** Estate Snapshot, Tuning Proposal

**Source:** Diagram 06

## Collector Principal

**Definition:** The least-privilege service principal (OAuth M2M) or user (OAuth U2M) that reads production feedback and traces for Factory through curated views.

**Business Context:** Production stays read-only for Factory; access is auditable and scoped per domain.

**Data Usage:** SELECT on per-scope trace and audit views with ABAC row filters; EXECUTE on the Genie One MCP for read-only ontology calls.

**Related Terms:** Feedback Finding

**Source:** Research 02, diagram 05

## Domain Owner

**Definition:** The accountable business or data owner who approves a Domain Proposal, the domain context and tuning proposals for one domain.

**Business Context:** Owner review gates every build start and every change to production knowledge.

**Data Usage:** Named in the proposal and launch manifest; approver of the review PR.

**Related Terms:** Domain Proposal, Launch Manifest

**Source:** L100 outline

## Tagging strategy

| Tag | Applied to | Purpose |
|---|---|---|
| `factory_snapshot_id` | inventory tables, proposal files | Trace decisions to a snapshot |
| `factory_run_id` | Factory jobs, SDK build jobs (job tags) | Cost attribution in `system.billing.usage` |
| `domain_name` | SDK build jobs, bundles | Per-domain cost and status |
| domain governed tags | catalogs, schemas, tables (owner applies after approval) | Domain membership, inherited from catalog and schema |

## Implementation priority

1. Launch Manifest, Launch Contract, Domain Run, Domain Owner (track 2 first: smallest, most deterministic).
2. Estate Inventory, Estate Snapshot, Domain Proposal, Proposal Evidence (track 1, after spike S1).
3. Feedback Finding, Tuning Proposal, Collector Principal (track 3, after spike S2).
4. Upkeep Run (track 4).
