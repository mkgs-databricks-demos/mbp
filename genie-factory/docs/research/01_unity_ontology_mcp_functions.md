# Research 01 — Unity Ontology MCP Functions

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: Phase 1 research (pre-review gate)

**Track:** 1 (estate-to-ontology), 3 (feedback and tuning)
**Question:** Which Unity Ontology functions can Genie Factory call from Genie One (or from a Factory agent), what do they take and return, who may call them, and what must a spike confirm before the domain proposal and launch manifest schemas are fixed?

## Summary

* The Unity Ontology tools are served by the **Genie One MCP server** (`system.ai.genie_one_mcp`) alongside the Genie tools. They let any MCP client retrieve business context from Unity Ontology and contribute to it, without running Genie. [Unity Ontology MCP tools](https://learn.microsoft.com/en-us/azure/databricks/agents/mcp-tools/unity-ontology/), [Genie One MCP server](https://learn.microsoft.com/en-us/azure/databricks/agents/mcp-tools/genie-mcp/)
* Every call runs **as the calling user or service principal**, so results are permission-filtered. Ontology search is therefore a governed retrieval surface, **not a full export** of the ontology. [Unity Ontology MCP tools](https://learn.microsoft.com/en-us/azure/databricks/agents/mcp-tools/unity-ontology/)
* Learned snippets **cannot be edited directly**: the ontology changes only when the source assets change or when the concept is defined as modeled knowledge (metric views, domains, Pages, certification, curated Genie Agents), which the ontology treats as more authoritative. [Unity Ontology](https://learn.microsoft.com/en-us/azure/databricks/unity-ontology/index/)
* The platform already produces **Genie-recommended domains** on the Discover page, which a curator must review and publish. Factory track 1 should consume and compare these recommendations rather than compete with them. [Discover page](https://learn.microsoft.com/en-us/azure/databricks/discover/discover-page/), [Ontology Manager](https://learn.microsoft.com/en-us/azure/databricks/unity-ontology/ontology-manager/)
* Public docs list tool names and purposes but **not input parameters or output schemas**. Those are the subject of spike S1.

## Tools (documented)

| Tool | Documented purpose | Factory use | Write? |
|---|---|---|---|
| `ontology_search` | Returns the snippets most relevant to a question, plus title, description and synonyms of the most relevant pages | Track 1: probe what the ontology already knows about a candidate domain (coverage, conflicts). Track 3: replay failed questions to see which context Genie would retrieve | No |
| `ontology_get_asset_info` | Details of a page or asset: a page's full content, a table's details, a notebook's content | Track 1: enrich inventory rows with ontology-side descriptions. Track 3: resolve a cited snippet or page to its source asset | No |
| `ontology_list_domains` | Lists the domains the caller can access | Track 1: existing domain map to diff proposals against. Track 2: validate `pages_domain_id` targets | No |
| `ontology_create_page` | Saves something the agent learned as a **draft page** for a person to review and publish; checks for an existing page first | Track 3 candidate path for a context tuning proposal (draft only, owner publishes). Needs draft permission in the target domain | Yes (draft) |
| `ontology_submit_feedback` | Reports which search results the agent used and how useful they were | Track 3: Factory agents report usefulness of retrieved snippets during replay | Yes (feedback) |

Source: [Unity Ontology MCP tools](https://learn.microsoft.com/en-us/azure/databricks/agents/mcp-tools/unity-ontology/).

## Access and policy

| Requirement | Detail | Source |
|---|---|---|
| Call the server | `EXECUTE` on `system.ai.genie_one_mcp` (securable type `mcp_service`), `USE CATALOG` on `system`, `USE SCHEMA` on `system.ai`, workspace assignment | [Genie One MCP server](https://learn.microsoft.com/en-us/azure/databricks/agents/mcp-tools/genie-mcp/) |
| Grant | A metastore admin first grants themselves `MANAGE` on `system.ai`, then grants `EXECUTE` (`databricks grants update mcp_service system.ai.genie_one_mcp ...`) | same |
| Create pages | Permission to create drafts in the target domain | [Unity Ontology MCP tools](https://learn.microsoft.com/en-us/azure/databricks/agents/mcp-tools/unity-ontology/) |
| Read-only policy | When a read-only policy applies to the MCP, `ontology_create_page` and `ontology_submit_feedback` are not available | same |
| Usage limits | Usage limits apply to the Unity Ontology tools | same |
| Gateway | Databricks-provided MCPs run through Unity Gateway, which checks `EXECUTE` before each tool call and records usage and audit logs | [Connect Genie One to external applications with MCP](https://learn.microsoft.com/en-us/azure/databricks/genie-one/external-sources/) |
| Audit | Genie One logs `mcpToolInvocation` (one per tool call) and `submitGenieChatOntologyFeedback` under service `genieChat` | [Diagnostic log reference](https://learn.microsoft.com/en-us/azure/databricks/admin/account-settings/audit-logs/) |

**Design consequence:** the Factory read path should run under a **read-only MCP policy** (no draft pages, no feedback) by default; the write tools are enabled only for an explicitly approved tuning or curation session.

## What the ontology knows (inputs to track 1)

* **Modeled knowledge:** metric views, domains and subdomains, Pages, certification and deprecation, curated Genie Agents.
* **Learned knowledge:** snippets built from metric views, dashboards and SQL query history (including queries that external tools such as dbt run), and external knowledge sources such as BI tools. Each snippet has an **authority score** from its origin, usage and freshness; snippets are gated by Unity Catalog permissions. [Unity Ontology](https://learn.microsoft.com/en-us/azure/databricks/unity-ontology/index/)
* **Ontology Manager** shows the ontology by domain and subdomain, health metrics, most referenced pages and snippets in Genie One conversations, and suggestions to review, including Genie-recommended domains. Genie Code in Ontology Manager can create domains and pages **without a separate confirmation and without undo**, so Factory must never drive it unattended. [Ontology Manager](https://learn.microsoft.com/en-us/azure/databricks/unity-ontology/ontology-manager/)
* Snippets do not support customer-managed keys. [Unity Ontology](https://learn.microsoft.com/en-us/azure/databricks/unity-ontology/index/)

## Unknowns (spike S1)

| # | Question | Why it matters |
|---|---|---|
| U1 | Input parameters of each tool (query text, domain filter, page size, asset type) | Decides whether Factory can scope search to one candidate domain |
| U2 | Output shape of `ontology_search`: snippet id, text, authority score, source asset, domain, page ids? | The domain proposal evidence block and the feedback finding schema reference these fields |
| U3 | Does `ontology_list_domains` return subdomains, draft domains and Genie-recommended domains, with tag names and owners? | Proposal diff against the existing map; mapping proposals to governed tags |
| U4 | Pagination and result caps | Whether a permission-filtered sweep can approximate coverage for a domain |
| U5 | Behavior for a service principal (OAuth M2M) vs a user (OAuth U2M) with different grants | Confirms that two principals see different snippets; sizes least privilege for the collector |
| U6 | Do snippet ids from search match ids in Genie One citations (`databricks.genie.citations`) | Joins track 3 trace citations to ontology objects |
| U7 | `ontology_create_page` payload: domain, title, body, status; does it return a page id and a review link? | Track 3 context proposals as draft pages |
| U8 | Usage limits (calls per minute, per day) | Sizes upkeep sweeps and replay batches |
| U9 | Is there an API (not MCP) for recommended domains and their accept/publish flow? | Whether Factory can read platform recommendations as data |

### Spike plan (S1, size S, 1-2 days)

1. Grant a test service principal and a test user the minimum access above in a non-production workspace with at least one published domain, one draft domain and Pages.
2. Call each read tool from a Python MCP client (as the SP) and from Genie One (as the user) with the same inputs; save the raw JSON responses under `docs/research/spikes/s1/` (redacted, customer-neutral).
3. Repeat with a principal that lacks access to one domain's assets; diff the outputs (U5).
4. With a read-only policy on, confirm the two write tools are hidden; with it off, create one draft page in a sandbox domain and record the response (U7).
5. Ask Genie One three questions in the sandbox domain and compare trace citations with `ontology_search` ids (U6).
6. Write `docs/research/01a_unity_ontology_mcp_spike_results.md` with the observed schemas, then freeze the `evidence` fields of the domain proposal schema and the `cited_context` field of the feedback finding schema.
