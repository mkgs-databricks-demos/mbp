# Unity Ontology MCP Tools: Snippet Retrieval for Build 3b

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: research; input and output schemas unverified (spike 3b-S6 to S9)

## Why this research

Build 3b adds a step after context extraction and EDA: ask Unity Ontology which knowledge already exists for this use case (learned snippets and curated Pages), and turn it into extra candidate paths for the first metric views, Pages and wikis. A workspace that has run dashboards, Genie Agents and SQL for years already holds metric definitions, trusted sources and business rules the SDK otherwise re-derives from scratch or misses.

## What the platform offers

The Unity Ontology tools are served by the **Genie One MCP server**, a Databricks-provided MCP in Unity Gateway (`https://<workspace-host>/ai-gateway/mcp-services/system.ai.genie_one_mcp?o=<workspace-id>`), alongside the Genie tools. They retrieve context without running Genie.

| Tool | What it returns or does | SDK use |
|---|---|---|
| `ontology_search` | The snippets most relevant to a question, plus the title, description and synonyms of the most relevant pages | Main retrieval call, one per probe question |
| `ontology_get_asset_info` | Details of a page or asset: a page's full content, a table's details, a notebook's content | Read the full page or source asset behind a hit |
| `ontology_list_domains` | Domains the caller can access | Map hits to the target domain; detect an existing domain for the use case |
| `ontology_create_page` | Saves a draft page for a person to review and publish | **Not used** in a build (Pages stay in the SDK's own draft flow, D8) |
| `ontology_submit_feedback` | Reports which results the agent used and how useful they were | **Not used** in v1 (open question Q3) |

Learned knowledge snippets cover metric definitions, authoritative sources and business rules. Each has an authority score (source, usage, freshness). Modeled knowledge (metric views, domains, Pages, certification) outranks learned snippets.

## Permission filtering

* Every call runs as the calling user or service principal. A snippet is visible only when the caller can access the asset it was learned from.
* Consequence for builds: the run-as identity decides what the step sees. A service principal with narrow grants sees fewer snippets than the owner did interactively. The output records the identity and says results are identity-scoped.
* Unity Gateway checks `EXECUTE` on the MCP before each call and logs usage to system tables; admins can restrict tools or apply read-only policies (which remove the two write tools, not the read tools).
* Usage limits apply to the tools; the step must back off on HTTP 429.

## Limitations that shape the design

* **Ontology snippets do not support customer-managed keys (CMK).** On a CMK workspace the step has nothing to retrieve and must report `not triggered: ontology snippets unavailable (CMK)`. This is the same workspace class where Pages fail (build 5 pre-check), so the pre-flight probe should cover both.
* Snippets cannot be edited; to change one, change the source asset or define the concept as modeled knowledge. The SDK never "fixes" a snippet; it records conflicts as owner questions.
* Snippets reflect usage, including usage of stale or experimental assets. A snippet is a **candidate**, never ground truth: every candidate path must be verified against EDA (columns exist, join cardinality verified) before synthesis uses it.

## Unknowns (spike before building the step)

| # | Unknown | Spike method |
|---|---|---|
| 3b-S6 | Can a Genie Code job task call the Genie One MCP tools? The task inherits the identity's Genie Code settings and MCP connections | In a one-session job, list tools and call `ontology_list_domains` |
| 3b-S7 | Exact input schema of `ontology_search` (query text only, or domain / asset filters, result count) | `tools/list` from a Python MCP client; record the JSON schema in the L300 |
| 3b-S8 | Output shape: snippet text, source asset, authority score, ids, page ids | Three probe questions on a workspace with known dashboards; save raw responses as test fixtures (identifiers redacted) |
| 3b-S9 | Fallback when the task cannot use MCP: call the MCP endpoint over HTTP with the workspace token from a notebook cell (`databricks-mcp` client) | Same probe from serverless Python |

## Proposed step (input to L200-O and L300-O2)

1. **Probe questions** from three inputs: the `domain_context` input description, KPI and rule candidates from `docs/context/` (merged by `03m`), and table and column names plus the join model from `docs/data_profiles/data_model_summary.md` (merged by `04m`). Bounded: at most 40 questions (`snippets_max_questions`).
2. `ontology_list_domains` once; `ontology_search` per question; `ontology_get_asset_info` for each distinct page or asset behind a hit, bounded (at most 25 reads).
3. Classify each hit: metric definition, business rule, trusted source, data caveat, term or synonym.
4. Write `docs/context/ontology_snippets.md`: a table of candidate paths, each with the snippet text (no row-level data), source asset, the in-scope tables and columns it touches, verification state against EDA (`verified`, `column_missing`, `out_of_scope`, `conflict`), and the consumer (wave 2 metric view synthesis, wave 4 Pages, wave 4 wikis). Conflicts between a snippet and a supplied document become open questions for the build 4 report.
5. Sessions 05 (synthesis), 07 (Pages) and 07b (wikis) read the file as an optional input; synthesis may add a measure or dimension only from a `verified` row and cites it.

## Open questions

1. Q1: run the step as its own wave (`1c`, after the merges) or fold it into `04m`?
2. Q2: should a hit on an existing **certified** metric view or Genie Agent stop the SDK from generating a competing metric view (reuse instead)?
3. Q3: call `ontology_submit_feedback` for the hits synthesis used (helps the ontology learn, but writes usage signals from an automated build)?
4. Q4: may the step also read `ontology_snippets.md` from a previous build (next-build loop, build 4)?

## Sources

* Unity Ontology MCP tools: https://learn.microsoft.com/en-us/azure/databricks/agents/mcp-tools/unity-ontology/
* Genie One MCP server: https://learn.microsoft.com/en-us/azure/databricks/agents/mcp-tools/genie-mcp/
* Unity Ontology (learned knowledge, limitations): https://learn.microsoft.com/en-us/azure/databricks/unity-ontology/index/
* Connect Genie One to external applications with MCP (gateway checks): https://learn.microsoft.com/en-us/azure/databricks/genie-one/external-sources/
* Genie Code task for jobs (inherits MCP connections): https://learn.microsoft.com/en-us/azure/databricks/jobs/tasks/genie-code/
