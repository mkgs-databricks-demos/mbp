# Research 02 — Genie One and Genie Agent Feedback and Trace Sources

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: Phase 1 research (pre-review gate)

**Track:** 3 (production feedback and tuning), prerequisite spike S2
**Question:** Where do production prompts, responses, SQL, tool calls, ratings and cited context live, who can read them, how long do they last, and which sources support a repeatable cross-user collection?

## Summary

* **Repeatable cross-user collection** should read two governed sources: the **audit log system table** (`system.access.audit`, ratings and request events) and the **Unity Gateway unified trace table** (prompts, responses, SQL, tool calls, citations), each through least-privilege views with ABAC row filters.
* **Interactive review** of one Genie Agent uses its Monitor tab, which needs at least **CAN MANAGE** on that agent; for conversations set to Private, managers see prompts but not the full conversation. [Test and monitor a Genie Agent](https://learn.microsoft.com/en-us/azure/databricks/genie-agents/monitor/)
* The **Genie One API** lists only the **caller's own** Genie One conversations and excludes Genie Agent conversations, so it is not an estate-wide harvest path. [Use the Genie One API](https://learn.microsoft.com/en-us/azure/databricks/genie-one/api/)
* **Ratings are not in traces.** Thumbs up/down and review requests are not saved with Genie Agent traces; join audit feedback events to traces by conversation and message ids. [Monitor Genie Agents with the unified trace table](https://learn.microsoft.com/en-us/azure/databricks/ai-gateway/genie-agent-traces/)
* Genie One tracing, Genie Code tracing and Genie Agent tracing are **separate previews**, each turned on per workspace, on top of account-level Enhanced Unity Gateway beta features and a metastore-level trace table. Nothing is backfilled. [Monitor Genie Code and Genie One with the unified trace table](https://learn.microsoft.com/en-us/azure/databricks/ai-gateway/genie-traces/)

## Source comparison

| Source | Covers | Content | Who can read | Retention | Factory role |
|---|---|---|---|---|---|
| Audit `aibiGenie` service | Genie Agents | `updateConversationMessageFeedback` (`space_id`, `feedback_rating`), `genieStartConversationMessage`, `genieCreateConversationMessage`, response codes | Admins by default; system tables need explicit grants | System table retention (verify in S2) | Ratings, review requests, API error rates, volume. [Audit](https://learn.microsoft.com/en-us/azure/databricks/genie-agents/audits-alerts/) |
| Audit `genieChat` service | Genie One | `createGenieChatResponse` (`conversation_id`, `source`, `scope`, `model_selection`), `mcpToolInvocation`, `submitGenieChatOntologyFeedback` (no params), `listGenieChatConversations` | as above | as above | Volume by channel, MCP tool usage, ontology feedback events. [Diagnostic log reference](https://learn.microsoft.com/en-us/azure/databricks/admin/account-settings/audit-logs/) |
| Unified trace table, Genie Agent spans | Chat and Agent mode, workspace and API | Who asked, which agent, prompt, response, outcome, duration, SQL and MCP tool calls with arguments and results | Table owner (metastore admin who set it up), plus explicit `USE CATALOG`/`USE SCHEMA`/`SELECT` | Customer-owned: Auto-TTL or scheduled `DELETE` + `VACUUM`; grows indefinitely without one | Primary source for failed-question triage, SQL review, latency. [Genie Agent traces](https://learn.microsoft.com/en-us/azure/databricks/ai-gateway/genie-agent-traces/) |
| Unified trace table, Genie One spans | Genie One turns | Root span `invoke_agent GenieOne`: `gen_ai.conversation.id`, `databricks.genie.response_id`, `gen_ai.input.messages`, `gen_ai.output.messages`, `databricks.genie.citations` (data assets cited), `databricks.genie.status`, `databricks.genie.channel`; tool spans `execute_tool <name>` with arguments and results | as above | as above | Cross-domain questions, citations, tool failures. [Genie traces](https://learn.microsoft.com/en-us/azure/databricks/ai-gateway/genie-traces/) |
| Genie Agent Monitor tab | One agent | Questions, responses, ratings, review flags; **Analyze Agent Usage** launches Genie Code over the last six months | CAN MANAGE on the agent | Product-managed | Human review and owner sign-off on findings |
| Genie Agents conversation API / CLI | One agent | `list-conversation-messages SPACE_ID CONVERSATION_ID` | Per agent permissions (verify) | Product-managed | Fallback for a single agent when tracing is off. [genie command group](https://learn.microsoft.com/en-us/azure/databricks/dev-tools/cli/reference/genie-commands/) |
| Genie One API | Caller's own Genie One conversations | Conversations and items | Caller only | Product-managed | Not a harvest path; useful for Factory's own replay conversations |
| Unity Ontology MCP | Permission-filtered context | Snippets and pages relevant to a question | Caller | n/a | Replay: what context would be retrieved for a failed question (see research 01) |
| SDK benchmark history | SDK-built agents | Benchmark questions, expected SQL, accuracy history | Project repo | Git | Regression baseline for every tuning proposal |

## Trace limitations that shape the design

* Delivery is **best-effort**; audit logs are the system of record for compliance. New tables can take up to an hour to receive spans. Traces are not guaranteed for 401, 403, 429 or 500 errors. [Unified trace table](https://learn.microsoft.com/en-us/azure/databricks/ai-gateway/unified-trace-table/)
* **Benchmark runs are not traced**, and agents auto-created for dashboards are not traced. Factory benchmark evidence comes from SDK benchmark results, not the trace table.
* A regenerated Chat-mode response yields one root span per attempt with the same `databricks.genie.response_id`; count turns by response id.
* In Agent mode a failed or cancelled SQL query does **not** set an error status on its tool span; detect failures from the tool result text.
* Internal retrieval and planning steps (searching for tables, reading metadata, Genie memory) are **not traced**. Retrieved ontology snippets may be visible only through citations; whether `databricks.genie.citations` includes snippet ids is spike item S2-4.
* Deleting a conversation does not delete its traces. Attribute size is capped at 3 MiB (truncation is flagged with `databricks.trace.payload_truncated`).
* Changing the schema of, renaming or deleting the trace table can stop delivery or corrupt it: Factory must read it through **views only**.

## Access model for collection

* `SELECT` on the trace table exposes every traced prompt, response, generated SQL, query result and tool output, **including data the reader cannot open** in the agent or its source tables. Grant it only to identities allowed to see every conversation in scope. [Genie Agent traces](https://learn.microsoft.com/en-us/azure/databricks/ai-gateway/genie-agent-traces/)
* Databricks recommends an **ABAC row filter** (for example on `attributes:workspace_id`) so each workspace's admins see only their traces; every span carries `workspace_id`, so root and tool spans stay together. To share one agent's turns, create a **view filtered on the agent id** and grant `SELECT` on the view only.
* Read dotted attribute names with bracket syntax, for example `attributes:['enduser.id']`.
* Factory pattern: one **collector principal** (service principal, OAuth M2M) with `SELECT` on per-scope views (one per production domain agent set), never on the base table; findings tables hold **redacted** excerpts plus pointers (trace id, response id), not full payloads.

## Prerequisites per environment

| Level | Setting | Owner |
|---|---|---|
| Account | Unity Gateway enabled; Enhanced Unity Gateway beta features (or Unity Gateway Tracing) on | Account admin |
| Metastore | Unified trace table set up on a catalog bound read-write to each sending workspace; Zerobus Ingest available | Metastore admin |
| Workspace | Genie Agents Tracing preview; Genie One Tracing preview (separately) | Workspace admin |
| Table | Retention policy (Auto-TTL) **before** turning tracing on; ABAC row filter; per-scope views | Table owner |
| Audit | Grant collector `SELECT` on `system.access` (system tables are admin-only by default) or on a curated view of it | Account or metastore admin |

## Spike S2 (size M, 3-5 days)

1. S2-1: In a non-production workspace with tracing on, run 20 scripted turns (Genie One and one SDK-built Genie Agent; Chat and Agent mode; one regenerate; one failed SQL; one sub-agent question) and capture the spans.
2. S2-2: Join `aibiGenie` feedback events to Genie Agent spans; confirm the join keys (conversation id, message id, response id) and document the column paths.
3. S2-3: Confirm audit and trace retention defaults and the earliest usable date for a baseline.
4. S2-4: Inspect `databricks.genie.citations` for Genie One turns: data assets only, or also Pages and snippets? Map to `ontology_search` ids (research 01, U6).
5. S2-5: Measure delivery lag and completeness (spans vs audit events) over one day.
6. S2-6: Build and test the per-scope view and ABAC row filter with a collector service principal; verify it sees no other workspace or agent.
7. S2-7: Document Genie One vs Genie Agent differences (fields, preview flags, what is missing) in `docs/research/02a_trace_spike_results.md`.
