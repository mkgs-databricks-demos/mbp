# genie-factory

Skills and workflows that scale Genie Ontology modeled knowledge from one domain to a whole Unity Catalog estate. Genie Factory invokes the [GOMK SDK](../genie-ontology-modeled-knowledge-sdk/README.md) the same way the SDK invokes [genie-build-waves](../genie-build-waves/README.md):

```
genie-build-waves  ->  genie-ontology-modeled-knowledge-sdk  ->  genie-factory
(orchestration)        (one domain per run)                      (many domains, estate and feedback)
```

**Status: design (pre-review gate).** Phase 1 research, glossary candidates, pitch narratives, Mermaid diagrams, an L100 outline and the backlog are drafted. SVG/HTML rendering, the full L100 and the L200s wait for the design review. No code, jobs or workspace resources exist yet.

Matthew Giglia | Field Engineering

## Tracks

| Track | What it does | Gate |
|---|---|---|
| 1. Estate to ontology | Inventory the estate, add supplemental context, propose domains and subdomains with evidence using Unity Ontology MCP tools in Genie One | Owner approves proposals; nothing is created |
| 2. Launch contract | Map an approved launch manifest deterministically to SDK inputs (sources, domain context, volumes, target, run options) and launch SDK runs per domain | Owner reviews rendered configs before builds start |
| 3. Feedback and tuning | A least-privilege collector reads production feedback and traces, normalizes findings and proposes modeled knowledge changes in feature branches with benchmark tests | Owner review and normal SDLC promotion; never direct production writes |
| 4. Upkeep | Scheduled detection of new and changed assets and schema evolution, refreshed research, proposed changes with a tuning plan | Same as track 3 |

## Documents

| Document | Description |
|---|---|
| [L100 outline (draft)](docs/design/L100-genie-factory-outline.md) | Principles, consumed contracts, components C1-C8, launch manifest mapping, gates, rollout, open questions |
| [Backlog](docs/plans/BACKLOG.md) | Spikes S1-S4 and items per track, sized S/M/L |
| [Session index](docs/sessions/INDEX.md) | Session logs, newest first |

## Research

| Document | Description |
|---|---|
| [01 Unity Ontology MCP functions](docs/research/01_unity_ontology_mcp_functions.md) | Tools, access, policies, unknowns, spike S1 |
| [02 Feedback and trace sources](docs/research/02_genie_feedback_and_trace_sources.md) | Audit events, unified trace table, Monitor tab, APIs, permissions, retention, spike S2 |
| [03 Estate inventory approaches](docs/research/03_estate_inventory_approaches.md) | information_schema, tags, lineage, usage, snapshot model |
| [04 Domain and subdomain recommendation](docs/research/04_domain_subdomain_recommendation_methods.md) | Methods M1-M6, recommended hybrid pipeline, proposal record |
| [05 Sub-agents for cross-domain routing](docs/research/05_genie_subagents_cross_domain_routing.md) | Limits and implications for an estate router |
| [06 Orchestrating many SDK runs](docs/research/06_orchestrating_many_sdk_runs.md) | Options A-C, limits, concurrency, cost |

## Semantics

| Document | Description |
|---|---|
| [Factory glossary](docs/semantics/factory-glossary.md) | Estate inventory, domain proposal, launch manifest, launch contract, feedback finding, tuning proposal, upkeep run and related terms |

## Pitch

| Document | Description |
|---|---|
| [Leadership narrative](docs/pitch/01_leadership_narrative.md) | Problem, insight, solution, value, rollout, ask |
| [Practitioner narrative](docs/pitch/02_practitioner_narrative.md) | What changes for SDK users, safety rules, a Factory cycle |

## Diagrams

| Diagram | Description |
|---|---|
| [01 Dependency chain and architecture](docs/diagrams/mermaid/01_dependency_chain_architecture.md) | Tracks, SDK and genie-build-waves contracts, owner gate |
| [02 Track 1 flow](docs/diagrams/mermaid/02_track1_estate_to_ontology_flow.md) | Inventory to domain proposal to manifest entry |
| [03 Launch contract sequence](docs/diagrams/mermaid/03_launch_contract_sequence.md) | Prepare, review, launch, report |
| [04 Feedback and tuning loop](docs/diagrams/mermaid/04_feedback_tuning_loop.md) | Read-only collection to feature branch to SDLC promotion |
| [05 Permissions and access model](docs/diagrams/mermaid/05_permissions_access_model.md) | Factory identities and grants |
| [06 Upkeep run](docs/diagrams/mermaid/06_upkeep_run_flow.md) | Snapshot diff to proposals |

## Examples

| Example | Description |
|---|---|
| _none yet_ | Planned after the review gate: a sample launch manifest rendered to `sdk_config.json` for the SDK TPC-H example |

## Cross-References

* **[genie-ontology-modeled-knowledge-sdk](../genie-ontology-modeled-knowledge-sdk/README.md)**: the SDK Factory launches, one domain per run
* **[genie-build-waves](../genie-build-waves/README.md)**: the orchestration engine the SDK runs on
* **[sdlc-best-practices](../sdlc-best-practices/README.md)**: promotion path for tuning proposals
* **[access-controls](../access-controls/README.md)**: RBAC and ABAC patterns for collector views
