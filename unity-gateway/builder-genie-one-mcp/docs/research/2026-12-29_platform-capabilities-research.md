# Research 01: Platform capabilities for a cross-workspace builder path

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.1
**Date:** 2026-12-29
**Question:** What do Databricks Genie One, Unity Gateway and Unity Catalog connections offer today that lets a Genie One conversation in one workspace (control) send work to Genie One in another workspace (target), and what is still unknown?
**Method:** Databricks public documentation review (2026-12-29). No live tests yet; each unknown becomes a spike in [section 7](#7-spikes).

## 1. Summary

* **The destination already exists.** Every workspace offers Genie One over MCP as the Databricks-provided service `system.ai.genie_one_mcp`, called at `https://<workspace-host>/ai-gateway/mcp-services/system.ai.genie_one_mcp?o=<workspace-id>` (F1).
* **The control side is ordinary Unity Gateway registration.** An external MCP server is registered as an MCP service on a Unity Catalog HTTP connection, both in a schema. Schema-level HTTP connections are generally available, so the owner of a schema can do it without metastore privileges (F4, F5).
* **Identity is chosen per connection.** Per-user OAuth (each caller is themselves in the target), Dynamic Client Registration, a shared bearer token, shared user-to-machine or machine-to-machine (F6).
* **Governance is layered and deterministic.** Tool selection, `EXECUTE` grants, service policies (Beta) that can ALLOW, DENY or ASK, usage tables and audit logs, on both sides (F7, F8, F9).
* **The protocol fits.** Genie One MCP is asynchronous (ask, then poll), which suits Unity Gateway's behaviour of returning server messages only when a request completes (F2, F10).
* **Main unknowns:** gateway-to-gateway forwarding (S1), tool parity of MCP-started Genie One turns (S2), approvals surfaced in Genie One (S3), DCR against a Databricks workspace (S4).

## 2. Genie One MCP server (the target endpoint)

| # | Finding | Source |
| --- | --- | --- |
| F1 | Databricks-provided MCP `system.ai.genie_one_mcp`, governed through Unity Gateway; URL `https://<workspace-hostname>/ai-gateway/mcp-services/system.ai.genie_one_mcp?o=<workspace-id>`. The earlier Beta endpoint `/api/2.0/mcp/genie` reached end of life on 2026-11-30. | Genie One MCP server |
| F2 | Tools: `genie_ask` (start a response; returns `conversation_id`, `response_id`, `status`; pass `conversation_id` to continue), `genie_poll_response`, `genie_get_query_result`, `genie_cancel_response`, `view_ask` (MCP Apps clients). Separate **Unity Ontology tools** give an agent governed business context directly. | Genie One MCP server |
| F3 | Caller needs `EXECUTE` on `system.ai.genie_one_mcp` (securable type `mcp_service`), `USE CATALOG` on `system`, `USE SCHEMA` on `system.ai`, and assignment to the workspace. A metastore admin first grants themselves `MANAGE` on `system.ai` to grant it. On-behalf-of user OAuth needs the `ai-gateway` scope. Any Databricks token (U2M, M2M, PAT) in `Authorization: Bearer` works. The server honours the workspace's Genie One configuration. Queries can be pinned to a warehouse with `warehouse_id` in `_meta`. Results in ask and poll are truncated; `genie_get_query_result` returns full rows up to a limit. | Genie One MCP server |

**Implication:** the target side needs no build at all. What a command can *do* there is whatever Genie One in that workspace can do for that identity (code execution, connectors, skills, jobs), bounded by Unity Catalog and workspace permissions. Whether an MCP-started turn has the same tools as an interactive turn is not stated (S2).

## 3. Unity Gateway MCP services (the control side)

| # | Finding | Source |
| --- | --- | --- |
| F4 | An MCP service has a three-part name `<catalog>.<schema>.<service>` and points at a Unity Catalog HTTP connection. No SQL DDL; create with the UI (**Unity Gateway > MCPs > + MCP > Connect an existing MCP server**), the Python SDK (`w.ai_gateway.create_mcp_service`) or `POST /api/2.1/unity-catalog/mcp-services?parent=schemas/<c>.<s>&mcp_service_id=<name>`. | MCP API and SDK reference; repo `unity-gateway/README.md` |
| F5 | Schema-level HTTP connections are GA (metastore-level ones are Public Preview). The creator needs `USE CATALOG`, `USE SCHEMA`, `CREATE SERVICE` and `CREATE CONNECTION` (or `USE CONNECTION` on an existing one) at the schema. Connection options: `host`, `port`, `base_path`, plus the credential options. Secrets can be referenced from Unity Catalog. | Connect to external HTTP services; Secrets in Unity Catalog |
| F6 | Outbound authentication methods: bearer token (shared), OAuth M2M (shared service identity), OAuth U2M Shared (one person signs in for all), **Dynamic Client Registration** (per user, client registered automatically; Databricks registers a fixed redirect URI per cloud), **OAuth U2M Per User** (per user, your OAuth client; redirect `https://<workspace>/login/oauth/http.html`). The caller's Databricks token never reaches the external MCP. | MCP authentication; MCP API and SDK reference |
| F7 | Tool selection: exact names or prefixes; unselected tools are absent from `tools/list` and refused on call; exclusion patterns are not supported; auto-include of future tools can be left off. | Govern an MCP |
| F8 | Service policies (Beta, Unity Gateway Service Policies preview): a SQL UDF taking `event VARIANT`, returning `{result: ALLOW|DENY|ASK, reason}`; runs ON CALL and ON RESULT; can read tool name, arguments and actor context (including whether the call is on behalf of a user). Fail-closed. ASK pauses the call and sends an approval link by MCP URL-mode elicitation; an approval covers identical calls for one hour. Attaching a policy needs `MANAGE` on the MCP. | Create a custom guardrail; Custom guardrail examples; Govern an MCP |
| F9 | Usage in `system.ai_gateway.usage`; audit logs; unified tracing is a one-time metastore setup. Genie One checks `EXECUTE` before each tool call and records usage. | Connect Genie One to external applications with MCP; repo README |

## 4. Protocol and networking

| # | Finding | Source |
| --- | --- | --- |
| F10 | Unity Gateway uses Streamable HTTP on both sides; SSE-only and stdio servers don't work. Tools, resources, prompts, MCP Apps, lifecycle, logging/progress and tasks are supported. Messages a server sends during a request arrive with the response, not while it runs. Server-to-client requests (elicitation, sampling, roots) are not supported; the gateway uses elicitation itself for approvals and provider sign-in. Error codes include -32003 (tool selection or policy blocked), -32004 (approval declined/timed out), -32005 (rate limit), -32006 (sign-in needed), -32007 (no permission), -32042 (open link to approve or sign in). | MCP protocol support |
| F11 | With restricted serverless egress, add the MCP host's FQDN to allowed domains; a connection does not allow its own destination. IP access lists on the destination must admit the caller's serverless egress. | MCP networking |

## 5. Gaps against the goal

| Need | Covered by | Gap |
| --- | --- | --- |
| Stay in production Genie One | Genie One external MCP connectors (F9) | None |
| Act in development as a known identity | Connection auth (F6) + target permissions (F3) | Per-user OAuth needs a custom OAuth app in the target account (an account admin task) unless DCR works (S4) |
| Keep production out of development | Workspace and catalog separation, no grants | Organisational, not enforced by the pattern; verify by check V4 |
| Typed, approvable commands | Service policy on arguments (F8) | Approval display in Genie One unknown (S3); argument name for the question unknown until `tools/list` (S1) |
| Long builds | Async ask/poll (F2) | Gateway and model timeouts per call unknown (S6) |
| Audit across both sides | Usage tables + audit logs both sides (F9) | No shared correlation ID; the command envelope's `command_id` fills it |

## 6. Alternatives considered

See [Research 03](2026-12-29_alternatives-research.md).

## 7. Spikes

| # | Question | Pass when |
| --- | --- | --- |
| S1 | Does an MCP service accept another workspace's Unity Gateway URL as its destination, through `tools/list` and `tools/call`? What is `genie_ask`'s question argument? | Bearer variant: `tools/list` returns the four allowlisted tools; one `read` command completes |
| S2 | Does an MCP-started Genie One turn in the target have the same tools as an interactive one (code execution, connectors, skills, jobs)? | The same `plan` command gives the same plan via MCP and typed in the target UI |
| S3 | Does Genie One (as the calling client) show service-policy approvals? | An `apply` command shows an approval link; approving it lets the call through |
| S4 | Does a Databricks workspace's authorisation server accept Dynamic Client Registration from the control workspace? | A DCR connection signs in and calls `tools/list` |
| S5 | Can `base_path` carry `?o=<workspace-id>`, and is it needed on per-workspace host names? | Call succeeds with and without it |
| S6 | Limits: time per `genie_ask` / `genie_poll_response` call through two gateways; report size before truncation | Measured on S2 and S3 runs |

## Sources

* Databricks documentation (retrieved 2026-12-29): Genie One MCP server; Connect Genie One to external applications with MCP; MCP API and SDK reference; MCP authentication; MCP networking; MCP protocol support; Govern an MCP; Create a custom guardrail; Custom guardrail examples; Connect to external HTTP services; CREATE CONNECTION; Secrets in Unity Catalog.
* This repository: `unity-gateway/README.md`.
