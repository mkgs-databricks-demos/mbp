# L100 — Genie Factory (outline, draft)

Matthew Giglia | Field Engineering
Version: 0.1-outline | Date: 2026-12-31 | Status: Outline for the design review gate; the full L100 is written after approval

## 1. Executive summary
* Genie Factory is a wrapper set of skills and workflows that invokes the GOMK SDK the way the SDK invokes Genie Build Waves. Dependency direction: Genie Build Waves -> GOMK SDK -> Genie Factory.
* It scales modeled knowledge from one domain to an estate: find domains, launch approved SDK runs deterministically, improve from production feedback, keep current.
* Separate project with its own design and backlog; not an SDK build.

## 2. Principles and non-goals
* Proposals are recommendations; only an owner-approved launch manifest starts builds.
* Production is read-only for Factory; changes reach production only through feature branches, tests, review and normal promotion.
* Factory does not change SDK or genie-build-waves code; it consumes their public contracts and raises requests to them.
* Learned snippets are not edited; Factory changes modeled knowledge and source assets.
* Silver first; gold and lineage are evidence for joins.
* Industry KPIs are starting context, not fixed models.
* Prove certified domain agents in production before agents propose fixes from traces.
* Genie building for Genie: built with Genie Code, consumed by Genie One and Genie Agents.
* Customer-neutral artifacts.

## 3. Dependency chain and consumed contracts
> See [Diagram 01 — Dependency Chain and Architecture](../diagrams/mermaid/01_dependency_chain_architecture.md)

| Contract | Owner project | Factory use |
|---|---|---|
| `sdk_config.json` schema, `validate_config`, `check_access` | GOMK SDK | Launch contract output and validation |
| `scaffold_project` / `gos-scaffold`, run kit `waves.json` | GOMK SDK | Per-domain project creation |
| Run report, build observations, benchmark results | GOMK SDK | Factory run report, tuning baseline |
| `cross_domain_agents` | GOMK SDK | Estate router input (if R9 approves) |
| vars file, `deploy_instance.py`, setup job, build job, `validate_manifest` | Genie Build Waves | Launch and status |
| `build_ledger.json`, `build_verdict` | Genie Build Waves | Per-domain verdict in the Factory report |

## 4. Component inventory (C1-C8)
| # | Component | Track | Summary |
|---|---|---|---|
| C1 | Estate inventory | 1, 4 | Metadata-only snapshots (research 03) |
| C2 | Domain proposal engine | 1 | Seeds, graph clusters, Genie One naming, scoring (research 04) |
| C3 | Launch manifest and contract | 2 | Schema, renderer, validator (diagram 03) |
| C4 | Launcher and run report | 2 | Prepare and launch jobs, report, cost (research 06) |
| C5 | Collector and findings | 3 | Views, collector job, classifier (research 02) |
| C6 | Tuning proposer | 3 | Findings to SDK inputs, feature branches, benchmarks (diagram 04) |
| C7 | Upkeep scheduler | 4 | Snapshot diff, impact, proposals (diagram 06) |
| C8 | Factory skills | all | `factory-inventory`, `factory-domain-proposal`, `factory-launch`, `factory-feedback`, `factory-upkeep` (names draft) |

## 5. Interface contracts (sketches)
### 5.1 Launch manifest (v0 draft)
Top level: `version`, `snapshot_id` (optional until track 1), `approved_by`, `approved_at`, `review_ref`, `defaults`, `domains[]`.

| Manifest field (per domain) | Maps to | Notes |
|---|---|---|
| `domain_name` | `sdk_config.domain_name` | snake_case; unique per manifest |
| `domain_context` | `sdk_config.domain_context` | Owner-approved text from the proposal |
| `sources.catalogs` / `schemas` / `tables` | `source_catalogs` / `source_schemas` / `source_tables` | Silver first |
| `supplemental_volume_dirs`, `bi_import_dirs` | same names | `/Volumes/` paths |
| `target.catalog`, `target.schema` | `target_catalog`, `target_schema` | Catalog is the environment discriminator |
| `pages_domain_id`, `pages_status` | same names | One Pages domain per project |
| `regulated_domain`, `features` | same names | Defaults from `defaults` |
| `warehouse_id`, `max_metric_views_per_agent` | same names | Optional |
| `project.name`, `project.root`, `project.branch` | `project_root`, `repo_path`; vars `project_name`, `build_root`, `build_branch` | Unique name and folder per domain |
| `run.instance_suffix`, `run.skills_catalog`, `run.skills_schema` | genie-build-waves vars file | One instance per project |
| `run.only`, `run.priority`, `run.batch` | Factory launcher | Not passed to the SDK |
| `proposal_id` | Factory only | Link back to the domain proposal |

Determinism: same manifest and same SDK version produce byte-identical outputs (sorted keys, no timestamps in rendered files); hashes recorded in the prepare report.

### 5.2 Other records
Estate snapshot (research 03), domain proposal (research 04), domain run, feedback finding and tuning proposal (glossary). Fields freeze after spikes S1 and S2.

## 6. Cross-cutting patterns
* **Review gates:** G1 proposal approval, G2 prepare review before launch, G3 tuning proposal merge, G4 promotion. > See [Diagram 04](../diagrams/mermaid/04_feedback_tuning_loop.md)
* **Identities and access:** inventory, collector, build and reviewer identities; read-only views; no base trace table access. > See [Diagram 05](../diagrams/mermaid/05_permissions_access_model.md)
* **Observability:** Factory jobs tagged with `factory_run_id`, `domain_name`, `snapshot_id`; Factory's own Genie sessions visible in the trace table.
* **Cost governance:** per-batch cap from billing tags (R6).
* **Error handling:** a failed domain run never blocks others; SDK owner stops surface in the Factory report.
* **Data protection:** metadata-only inventory; redacted findings; regulated domains excluded from routers.

## 7. Technology decisions (draft)
| Decision | Choice | Rationale |
|---|---|---|
| Orchestration | Lakeflow Jobs `for_each` over domain keys plus a lookup file | Platform limits on inputs; bounded concurrency |
| Proposal reasoning | Genie One with Unity Ontology MCP and web research | Governed context, permission-filtered |
| Feedback sources | Audit system table plus unified trace table through views | Repeatable, cross-user, least privilege |
| Packaging | Skills plus one bundle of jobs (R12) | Reuse SDK patterns |
| Schemas | JSON Schema for manifest, proposal, finding | Same approach as `sdk_config.schema.json` |

## 8. Operational standards (to define)
Upkeep cadence (R13), findings retention (R11), review SLAs, spike environment (R14).

## 9. Rollout
Phase 0 spikes S1-S4 -> Phase 1 track 2 -> Phase 2 track 1 -> Phase 3 track 3 (certified production agents only, R10) -> Phase 4 track 4.

## 10. Diagrams
01 dependency chain and architecture, 02 track 1 flow, 03 launch contract sequence, 04 feedback and tuning loop, 05 permissions and access model, 06 upkeep run.

## 11. Open questions
| # | Topic | Question |
|---|---|---|
| R1 | Track order | Build track 2 (launch contract) first, then track 1 after spikes S1 and S3, then track 3 after S2, then track 4? |
| R2 | Launch automation in v1 | Keep scaffold commit and genie-build-waves instance deploy as owner steps (option B1) until spike S4 proves they can run from a job identity? |
| R3 | Proposal authority | When platform Genie-recommended domains and Factory graph proposals disagree, which is the default seed, and does an existing published domain always win? |
| R4 | Launch manifest home | Keep the launch manifest in the Factory project of the customer repo (one file per snapshot, approved by PR), or elsewhere? |
| R5 | Project layout | One SDK project folder and one build Git folder per domain (SDK rule), with Factory holding only the manifest, reports and links: confirm? |
| R6 | Concurrency and cost | Default 2-3 concurrent domain runs per batch, a per-batch cost cap read from billing tags, and a hard stop when the cap is reached? |
| R7 | Collector identity | Service principal with OAuth M2M as the default collector; user OAuth U2M only for interactive review with CAN MANAGE on the agents under review? |
| R8 | Context tuning path | For Page and context proposals, files in the feature branch only (SDK `pages.py` upserts after merge), or also draft Pages through `ontology_create_page` in a development domain? |
| R9 | Estate router | Build an estate-level sub-agent router in v1, or rely on Genie One over certified domain agents and keep routers per domain only? |
| R10 | Track 3 entry criterion | Collect feedback only for domains with a certified production agent and tracing enabled (prove certified agents in production first)? |
| R11 | Findings retention and redaction | Store only redacted excerpts plus pointers (trace, response and rating ids), with a retention period; what period? |
| R12 | Packaging | Factory as skills plus one bundle of jobs (no new wheel), reusing the SDK wheel and skills publish pattern: confirm? |
| R13 | Upkeep cadence | Weekly upkeep by default; upkeep may create feature branches but never opens or merges PRs on its own? |
| R14 | Spike environment | Which non-production workspace hosts spikes S1-S4, and who enables the tracing and subagent previews there (owner decision)? |
| R15 | Manifest schema timing | Freeze launch manifest v0 now for the fields that map to `sdk_config.json`, and add the proposal evidence link fields after S1? |
