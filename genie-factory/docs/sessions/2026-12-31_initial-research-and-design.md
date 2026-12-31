# 2026-12-31 — Initial Research and Design

## Context
* New top-level mbp project, decided by the owner on 2026-12-30: Genie Factory is a wrapper set of skills and workflows that invokes the GOMK SDK the way the SDK invokes Genie Build Waves. Separate project with its own design and backlog, not an SDK build.
* Written in the builder repo Git folder on branch `mg-gomk-small-builds-plan`, under `genie-factory/` only. No commit or push (the owner commits).
* The Git folder is a sparse checkout whose patterns list only `genie-ontology-modeled-knowledge-sdk`. Before files under `genie-factory/` can be committed, add the folder to the sparse checkout (`git sparse-checkout add genie-factory`, or through the Git folder UI).
* Scope: design only (discovery-and-design process, phases 1-4, stopping at the review gate).

## Inputs read
* GOMK SDK `README.md`, `docs/design/L100-genie-ontology-modeled-knowledge-sdk.md`, `L200-M-genie-subagent-router.md`, `sdk_config.schema.json`, run kit `templates/run/README.md`, session index format.
* genie-build-waves `README.md` and `docs/manifest-schema.md` on GitHub `main`.
* mbp root `README.md` (topic table convention).
* Databricks documentation on Unity Ontology and its MCP tools, the Genie One MCP server and API, Genie Agent monitoring, audit logs, the unified trace table (Genie One, Genie Code, Genie Agent spans), domains and subdomains, lineage and information schema, Lakeflow Jobs limits and `for_each`, Genie Agent subagents; public material on community detection for domain discovery. URLs are cited in each research document.

## Changes
* `README.md` with Tracks, Documents, Research, Semantics, Pitch, Diagrams, Examples and Cross-References tables.
* Research 01-06, glossary candidates, two pitch narratives, Mermaid diagrams 01-06, `svg/` and `html/` placeholders, L100 outline, backlog, this log and the index.
* Review artifact "Genie Factory Design Review" in the shared Genie artifacts folder (rendered diagrams, L100 outline, backlog summary, review questions R1-R15).

## Key findings
* Unity Ontology tools (`ontology_search`, `ontology_get_asset_info`, `ontology_list_domains`, `ontology_create_page`, `ontology_submit_feedback`) run on the Genie One MCP server as the caller; parameters and output schemas are not documented (spike S1).
* The platform already generates Genie-recommended domains for curator review; Factory should seed from them, not compete.
* Ratings are not in traces; join audit feedback events to traces. Genie One API lists only the caller's conversations.
* `SELECT` on the trace table exposes all traced content, including data the reader cannot open: Factory reads per-scope views only.
* SDK launch today needs owner steps (scaffold commit, instance deploy from the web terminal), so v1 automates preparation and reporting first.

## Decisions
None yet. Proposed decisions are review questions R1-R15 in the L100 outline.

## Root README row (proposed, not edited)
`| [genie-factory](genie-factory/README.md) | Skills and workflows that scale Genie Ontology modeled knowledge across a Unity Catalog estate: estate inventory and domain proposals, a deterministic launch contract for GOMK SDK runs, production feedback and tuning proposals through normal SDLC, and continuous upkeep |`

## Next
Owner review of the artifact. After approval: render SVG and HTML, write the full L100, start spikes S1-S4 and track 2 items F2-1 to F2-3.
