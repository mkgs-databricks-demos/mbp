# Research 04 — Domain and Subdomain Recommendation Methods

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: Phase 1 research (pre-review gate)

**Track:** 1 (estate-to-ontology)
**Question:** How should Factory turn an estate snapshot plus supplemental and industry context into **reviewable** domain and subdomain proposals that an owner can approve into a launch manifest?

## Summary

* Use a **hybrid, evidence-first** method: graph evidence (lineage, co-usage, joins) proposes clusters; platform signals (Genie-recommended domains, existing domains and tags) anchor them; Genie One with Unity Ontology MCP tools names, describes and challenges them; an owner decides.
* The output is a **domain proposal document plus a machine-readable proposal file**, never a build trigger. Only an owner-approved launch manifest (track 2) starts SDK runs.
* Domains in Unity Catalog are governed tags, nest up to **five levels**, start as drafts visible to curators, and are populated by tagging assets (catalog and schema tags inherit). [Domains and subdomains](https://learn.microsoft.com/en-us/azure/databricks/uc-semantics/domains/) Proposals must therefore map cleanly to a tag tree and to catalog or schema boundaries where possible.

## Candidate methods

| Method | How | Strengths | Weaknesses |
|---|---|---|---|
| M1 Platform recommendations | Read Genie-recommended domains from Discover / Ontology Manager (curator review and publish) | Native, already reviewed in product, uses org-wide asset patterns | Shape and API access unknown (research 01, U9); not tuned to SDK run sizing |
| M2 Structural | Group by catalog / schema naming and existing tags | Simple, explainable, matches inheritance of domain tags | Mirrors engineering layout, not business areas |
| M3 Graph clustering | Weighted table graph from lineage, query co-usage (PMI-weighted) and join frequency; community detection (Leiden or Louvain) at several resolutions for domains vs subdomains; down-weight bridge tables such as date, customer and product dimensions | Finds real business affinity; resolution gives a natural domain/subdomain split; confidence from cohesion and stability | Needs usage history; popular is not the same as important; shared dimensions can collapse clusters. [Community detection](https://neo4j.com/docs/graph-data-science/current/algorithms/community/), [Leiden](https://neo4j.com/docs/graph-data-science/current/algorithms/leiden/) |
| M4 Semantic | Embedding or LLM grouping over table and column names, comments, dashboard titles and supplemental glossaries | Works without usage; produces names and descriptions | Can invent plausible but wrong groupings; must be checked against M3 evidence |
| M5 Industry reference | Web research for the industry's KPI families and common domains (the SDK `ontology-domain-research` skill already does this per domain) | Gives owners familiar vocabulary and coverage checks | Starting context, not a fixed model; customer reality wins |
| M6 Demand-led | Start from the owner's prioritized use cases and failed or frequent production questions (track 3 findings) | Ties domains to value; the right first domain is a proven use case | Partial coverage of the estate |

## Recommended pipeline (v1)

1. **Snapshot** (research 03) with lineage, co-usage and existing semantics.
2. **Seed** from M1 (if readable) and M2: existing published domains are fixed; recommended and structural groups are candidates.
3. **Cluster** with M3 on silver and gold tables (gold as evidence), at two resolutions; mark bridge tables as shared.
4. **Name and describe** each candidate in a Genie One session with the Unity Ontology MCP tools: `ontology_list_domains` for overlap, `ontology_search` for existing definitions, web research for industry KPIs (M5).
5. **Size for the SDK**: estimate metric views per candidate (fact tables, grains) and split candidates above the per-agent source limit (50) into subdomains, matching the SDK's agent split rule and sub-agent router limits (research 05).
6. **Score** each proposal: cohesion, separation, stability across time windows, metadata coherence, owner agreement, readiness (silver coverage, comments, keys).
7. **Publish for review**: `docs/proposals/<snapshot_id>/domain_proposal.md` (narrative, evidence, open questions per domain) and `domain_proposal.json` (machine-readable), plus suggested domain tags. Nothing is created in Unity Catalog.
8. **Owner decision** per proposal: accept, modify, merge, split, defer or reject; accepted proposals become launch manifest entries (track 2).

## Proposal record (draft fields)

`proposal_id`, `snapshot_id`, `domain_name` (snake_case, as SDK `domain_name`), `display_name`, `parent` (for subdomains), `description`, `suggested_tag`, `tables` (with role: fact, dimension, bridge, evidence-only gold), `shared_tables`, `existing_assets` (metric views, agents, Pages, domains), `industry_kpis` (starting context), `evidence` (method scores, top edges, ontology search hits; final shape after spike S1), `readiness` (silver coverage, comment coverage, key coverage), `estimated_metric_views`, `estimated_agents`, `confidence`, `open_questions`, `status` (proposed, accepted, modified, deferred, rejected), `decided_by`, `decided_at`.

## Review guidance for owners

* Prefer **fewer, proven domains first**: certify one domain agent in production before scaling (strategy note).
* Accept a proposal only when an accountable **domain owner** is named; the SDK needs domain context and a Pages domain.
* Treat industry KPIs as prompts for questions, not as required metric views.
