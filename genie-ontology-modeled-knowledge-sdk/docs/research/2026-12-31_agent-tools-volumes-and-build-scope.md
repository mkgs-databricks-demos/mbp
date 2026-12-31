# Agent Tools, Volumes and Build Scope

Matthew Giglia | Field Engineering
Version: 0.1 | Date: 2026-12-31 | Status: research (input to the build 7 agent composition step and the L100 v0.3)

## Why

Review decision R15 widened two things:

1. **Build scope.** The SDK is not only run for a whole domain. A build can target a **domain**, a **subdomain**, or a **use case**, for example a single Genie Agent that will itself become a tool for another agent.
2. **Agent sources beyond tables and metric views.** Customers want their Genie Agents to use **MCP tools** and **files in Unity Catalog volumes**. Those become optional build inputs, and the build has to explore them (which MCP tools exist and are allowed, what the files contain) the same way it explores tables.

## Findings (public documentation, 2026-12-31)

| Capability | What the docs say | Impact on the SDK |
|---|---|---|
| MCP tools on a Genie Agent | An agent author attaches Databricks-provided connectors or external MCP servers registered in Unity Gateway; users use them in Agent mode. Auth is per-user OAuth or shared credentials. | New optional input: MCP services to attach. Agent mode only, like sub-agents. |
| MCP tools as code | `serialized_space.data_sources.mcp_connections[]`: `connection_name` (full MCP service name), optional `guidance` (how and when to use it) and optional `disabled_tools`. Tool names are not validated on save; unknown names are ignored. | Bundle-deployable through the existing `.geniespace.json` path. The SDK must validate tool names itself against `tools/list`. |
| Unity Gateway governance | `tools/list` omits tools excluded by tool selection; calls to them return "Tool not allowed by MCP service configuration". Service policies (Beta) can allow, block or require approval per call; approvals need a client that supports URL-mode elicitation. Exposed tools are chosen at registration (manual, prefix patterns, optional auto-include of new tools). | Exploration step: call `tools/list` as the run-as identity to see exactly which tools are allowed, record policies that require approval, and only offer allowed, read-only-by-default tools to the agent. |
| Files in volumes | A Genie Agent can analyze PDFs, Word documents, slide decks and images in attached volumes, alongside structured data, in Agent mode. Chat mode is structured data only. Files are parsed by the platform (billed document parsing). | New optional input: volumes to attach. Exploration: inventory and sample the files (types, sizes, topics) with the context-extraction fan-out. Cost note for parsing. Whether volumes can be set in `serialized_space` (bundle) is not confirmed in the docs read: spike. |
| An agent as a tool | Every Genie Agent has a pre-configured MCP URL (Genie Agent MCP server; Managed MCP Servers preview). Other agents and clients can call it. | "Use case" scope: the build's agent is the deliverable, and its description, sample questions and routing guidance must be written for an agent caller, not only for people. |

Sources:
* Connect a Genie Agent to MCP tools and sources: https://learn.microsoft.com/en-us/azure/databricks/genie-agents/external-tools/
* Use the Genie Agents API (`serialized_space`): https://learn.microsoft.com/en-us/azure/databricks/genie-agents/conversation-api/
* Analyze files in volumes with a Genie Agent: https://learn.microsoft.com/en-us/azure/databricks/genie-agents/volumes/
* Genie Agents concepts: https://learn.microsoft.com/en-us/azure/databricks/genie-agents/concepts/
* Govern an MCP: https://learn.microsoft.com/en-us/azure/databricks/ai-gateway/govern-mcp-service/
* MCP protocol support: https://learn.microsoft.com/en-us/azure/databricks/ai-gateway/mcp-protocol-support/
* Genie Agent MCP server: https://learn.microsoft.com/en-us/azure/databricks/agents/mcp-tools/genie-agent/

## Proposed design (to confirm in the L200s)

* **Scope setting** `build_scope: domain | subdomain | use_case` in `sdk_config.json`. `use_case` builds one agent with a caller-facing description and routing guidance and may skip the domain router; `subdomain` builds inside an existing domain's naming and router.
* **New optional inputs**: `agent_mcp_services` (full MCP service names, optional guidance) and `agent_volumes` (volume paths).
* **Exploration**:
  * MCP: `tools/list` as the run-as identity through Unity Gateway; record allowed tools, tools excluded by tool selection, and policies that ask for approval; propose `disabled_tools` for write tools by default; write `docs/data_profiles/mcp_services.md`.
  * Volumes: file inventory and sampled content through the context-extraction fan-out; write `docs/data_profiles/volumes.md` (types, counts, topics, parsing cost estimate).
* **Agent composition (05b)** gains decisions for MCP services and volumes (attach to the domain agent, attach to a sub-agent, or leave out), with the same evidence rules, and the benchmark gets Agent-mode questions that need them.
* **Settings** default to `suggest` (D4 pattern); `regulated_domain` forces off.

## Spikes

| # | Question | Pass rule |
|---|---|---|
| T1 | Can volumes be set in `serialized_space` and deployed through the bundle `genie_spaces` resource? | Deployed agent shows the volume; or documented as a manual attach step |
| T2 | `tools/list` through Unity Gateway as a build identity (service principal and user): shape of results, excluded tools, per-user OAuth behaviour | Results recorded for one Databricks-provided and one external MCP |
| T3 | Do `mcp_connections` with per-user OAuth work for benchmark runs (Agent mode) | Benchmark questions that use a connector run, or the limit is documented |
| T4 | Calling a built agent through its Genie Agent MCP URL from another agent | One call returns an answer; caller-facing description checked |
