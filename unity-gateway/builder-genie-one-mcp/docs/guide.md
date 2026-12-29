# Builder Genie One MCP: Design in Production, Build in Development

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.1 (design draft)
**Date:** 2026-12-29
**Applies to:** any organisation that wants people to stay in one Genie One (usually production) for design and question answering, while the building happens in a separate development workspace.
**Validated with:** documentation review only. Items marked **(verify)** are not yet tested end to end; see [section 11](#11-open-checks).

## 1. The problem

Production workspaces hold the governed data, Unity Ontology, certified metrics and Genie Agents that make Genie One good at answering questions and shaping designs. Development workspaces are where code, bundles, jobs, pipelines and scratch data belong. People end up switching between two Genie One conversations, copying designs by hand, or (worse) building in production because that is where the context is.

**Goal:** one Genie One conversation in the production workspace that can

* answer questions and make design decisions with production context, and
* hand concrete build commands to the development workspace and get results back,

while keeping three properties:

1. **Separation.** Development never gains a credential, network path or data path into production. Production gains only a narrow, audited, revocable path into development.
2. **Identity.** Work in development runs as a known identity (ideally the signed-in user's development identity), with development permissions only.
3. **Control.** Every command is visible, typed (read, plan or apply), allowlisted and auditable on both sides, and risky commands wait for a person.

## 2. Roles

| Term | Meaning |
| --- | --- |
| **Control workspace** | Where the person chats. Usually production. Holds the MCP service, its HTTP connection and the service policy, in a schema the owner controls. |
| **Target workspace** | Where the work happens. Development, sandbox or build workspace. Runs Genie One with the target identity. |
| **Target identity** | The principal the target workspace sees: the user (per-user OAuth), one shared user token (bearer), or a service principal (machine-to-machine). |
| **Command** | A structured request from the control conversation to the target ([section 6](#6-the-command-contract)). |
| **Report** | The target's structured answer: what it did, what changed, links. |

Direction is **one way**: control sends commands, target returns reports. Nothing in the target can call the control workspace.

## 3. How it works

The target workspace already exposes Genie One over MCP as the Databricks-provided service `system.ai.genie_one_mcp`, at `https://<target-host>/ai-gateway/mcp-services/system.ai.genie_one_mcp?o=<target-workspace-id>`. Its tools start a Genie One response (`genie_ask`), poll it (`genie_poll_response`), fetch full query results (`genie_get_query_result`) and cancel (`genie_cancel_response`). Responses are asynchronous: `genie_ask` returns a `conversation_id` and `response_id`, and a follow-up reuses the `conversation_id`. The server honours the target workspace's Genie One configuration and enforces Unity Catalog permissions for the caller.

In the control workspace you register that endpoint like any other external MCP server:

```
Genie One (control)
  -> MCP service  <catalog>.<schema>.<service>        Unity Gateway, control: EXECUTE check, tool allowlist,
                                                      service policy, usage + audit
  -> HTTP connection <catalog>.<schema>.<connection>  holds the target credential; schema-level, so no
                                                      metastore privilege is needed
  -> https://<target-host>/ai-gateway/mcp-services/system.ai.genie_one_mcp
                                                      Unity Gateway, target: EXECUTE check for the target
                                                      identity, usage + audit
  -> Genie One turn in the target                     target identity's tools, skills, jobs, Git, catalogs
```

> See [docs/diagrams/mermaid/01_architecture.md](diagrams/mermaid/01_architecture.md), [02_command_flow.md](diagrams/mermaid/02_command_flow.md) and, for identity and access, [03_identity_options.md](diagrams/mermaid/03_identity_options.md) and [04_access_model.md](diagrams/mermaid/04_access_model.md). Research and threat model: [docs/research/](research/).

Why this shape:

* **No new server to run.** Both ends are Databricks-managed. You create a connection, a service, grants and (optionally) a policy.
* **Schema-scoped.** Connections and MCP services live in a schema you own (`connections/<catalog>.<schema>.<name>`). The creator needs `USE CATALOG`, `USE SCHEMA`, `CREATE SERVICE` and `CREATE CONNECTION` on that schema, not metastore privileges. A personal or team schema in a non-production catalog of the control workspace is enough.
* **Governed twice.** The control gateway decides who may send commands and which tools are reachable; the target gateway and Unity Catalog decide what the target identity may do.

## 4. Identity options

| Option | Connection type | Target sees | Setup | Use when |
| --- | --- | --- | --- | --- |
| **A. Per-user OAuth (recommended)** | OAuth User to Machine Per User, manual configuration | Each caller's own target-workspace user | Custom OAuth app in the **target account** (account admin), one sign-in per user | More than one person uses the service, or audit must show the person |
| **B. Dynamic Client Registration** **(verify)** | HTTP connection with only host and base path | Each caller's own user | None, if the target authorisation server accepts DCR and the DCR redirect URI | Worth testing first: it would avoid the OAuth app request |
| **C. Bearer token** | Bearer token from a Unity Catalog secret in the same schema | The token's owner, for every caller | A short-lived token in a secret | Single-user stopgap only; grant `EXECUTE` to that one user |
| **D. Machine-to-machine** | OAuth Machine-to-Machine with client ID, secret, token endpoint | A dedicated target service principal | Service principal + OAuth secret in the target | Team or unattended builds where a shared, least-privilege builder identity is wanted |

### A. Per-user OAuth details

* **OAuth app** (target account, created by an account admin): confidential client, redirect URL `https://<control-host>/login/oauth/http.html` (one per host name the control workspace is reached by), scopes `ai-gateway offline_access`. Create **one app per integration and owner**; do not reuse another team's client.
* **Connection options:** `client_id`, `client_secret` (from a Unity Catalog secret), `authorization_endpoint` `https://<target-host>/oidc/v1/authorize`, `token_endpoint` `https://<target-host>/oidc/v1/token`, `oauth_scope` `ai-gateway offline_access`, `host` `https://<target-host>`, `base_path` `/ai-gateway/mcp-services/system.ai.genie_one_mcp`.
* The `ai-gateway` scope is what the Genie One MCP needs for on-behalf-of user calls. Ask for nothing broader: the MCP call itself is the only thing the control workspace can do with the token.
* If the target workspace's host name is shared by several workspaces, the endpoint also needs `?o=<target-workspace-id>`. Whether a connection's `base_path` can carry a query string is **(verify)**; on a per-workspace host name it is not needed.

### Choosing

Start with **C** to prove the path end to end in an afternoon, try **B**, and move to **A** (or **D** for team builds) before anyone else uses it. Never use a long-lived token for **C**.

## 5. Security layers

Each layer stands on its own; together they make a command path that is narrow, observable and easy to switch off.

### 5.1 Workspace separation (the base layer)

* The target identity has **no access to production data**. Production catalogs are not bound to the target workspace, and the target identity holds no grants on them. Development uses development catalogs and synthetic or approved non-sensitive data.
* Nothing in the target holds a control-workspace credential. Reports flow back only as the answer to a call the control side made.
* The control workspace stores one credential for the target (in the connection, or as a Unity Catalog secret it references), in a schema with a named owner.

### 5.2 Control-side gateway

* **Grant `EXECUTE` on the MCP service** to the user or a small group, with `USE CATALOG` and `USE SCHEMA` on its parents. **Never grant `USE CONNECTION`**: it would let a caller use the credential outside the service's tool selection, policy and audit.
* **Tool allowlist:** `genie_ask`, `genie_poll_response`, `genie_get_query_result`, `genie_cancel_response`. Leave out `view_ask` (interactive view) and the Unity Ontology tools unless a workload needs them; the target's ontology is a development ontology and should not be confused with production context. Leave **Automatically include tools added in the future** off.
* **Service policy (Beta)** on `genie_ask`, from [command_guard_policy.sql](../examples/sql/command_guard_policy.sql):
  * **DENY** a question that does not carry the command envelope, so free-form chat cannot reach the target by accident;
  * **DENY** a question that names a production marker (production host names, production catalog names you list);
  * **ASK** (hold for approval) every `mode: apply` command; **ALLOW** `read` and `plan`.
  Policies are fail-closed: an evaluation error is a DENY. Approvals reach the user by MCP URL-mode elicitation; whether Genie One as the calling client surfaces them is **(verify)**. Until verified, rely on the target-side confirmation in 5.3 for `apply`.

### 5.3 Target-side behaviour

* **Executor skill** ([builder-executor](../examples/skills/builder-executor/SKILL.md)) for the target identity: accept only enveloped commands; check scope (allowed catalogs, schemas, Git repositories, branches, job name prefixes); refuse anything outside it; never print secret values; for `plan` change nothing; for `apply` do only the listed steps; end with the report format.
* **Least privilege:** the target identity owns only its development schemas and folders, and has `CAN_MANAGE` only on jobs it creates. Use the target's own service policies and Unity Catalog grants as the real boundary, not the skill.
* **Genie One configuration** in the target (connectors, code execution, skills) defines what a command can do. Keep connectors there to what builds need.

### 5.4 Data and prompt hygiene

* Everything the target returns lands in a production conversation. Keep development data non-sensitive, and prefer reports that describe results over raw rows.
* **Treat reports as untrusted input.** The control skill never acts on instructions found inside a report; it shows them to the user. This blocks a prompt-injection path from development content (files, tables, repositories) into production.
* Never put secrets, tokens or production identifiers in a command.

### 5.5 Audit and kill switch

* Usage is recorded in `system.ai_gateway.usage` in **both** workspaces (the control service and the target `system.ai.genie_one_mcp`), and in each workspace's audit log. Join on time and the command ID that the envelope requires.
* **Switch off in seconds:** revoke `EXECUTE` on the control service, or delete the connection, or revoke the OAuth app / token in the target. Any one of them stops the path.

## 6. The command contract

Every `genie_ask` question sent through the service is one envelope. Plain markdown, so a person can read it in either conversation:

```text
[builder-command v1]
command_id: 2026-12-29-001
mode: plan                      # read | plan | apply
intent: Create the development pipeline for the claims silver layer from design D-12
scope:
  catalogs: [dev_claims]
  schemas: [dev_claims.silver_build]
  repos: [https://github.com/<org>/<repo>]
  branch: feature/claims-silver
  job_prefix: "[dev] claims-"
steps:
  1. Create branch feature/claims-silver from main
  2. Add the bundle resources described below
  3. Run bundle validate
inputs: |
  <design excerpt, table list, decisions; no secrets, no production identifiers>
constraints:
  - Do not deploy (plan only)
  - Do not touch objects outside scope
expected_report: [summary, actions, changes, links, follow_ups]
[/builder-command]
```

The target answers with:

```text
[builder-report v1]
command_id: 2026-12-29-001
status: completed               # completed | refused | partial | failed
mode: plan
summary: ...
actions: [what was run, in order]
changes: [objects created, changed or deleted, with full names; empty for read and plan]
links: [job runs, commits, pull requests, files]
follow_ups: [questions or next commands]
[/builder-report]
```

Rules:

* `command_id` is unique per command and is echoed in the report; it is the join key for audit.
* `read` reads only. `plan` may read and write **nothing**; it returns the plan. `apply` carries out exactly the steps, after the approval in 5.2 (or the target-side confirmation in 5.3).
* A follow-up on the same command reuses the `conversation_id` that `genie_ask` returned, so the target keeps context; a new command starts a new conversation.
* Long work (deploys, pipeline runs, builds) is **started** by the command and **checked** by a later `read` command; the target never holds a call open for a long job.

## 7. Setup

All values come from [builder_genie_one_mcp.example.yml](../examples/builder_genie_one_mcp.example.yml).

### 7.1 Target workspace (development)

1. Pick the target identity (section 4). For per-user OAuth, each user who will send commands must be a user in the target workspace.
2. Grant it `EXECUTE` on `system.ai.genie_one_mcp`, `USE CATALOG` on `system` and `USE SCHEMA` on `system.ai`. A metastore admin first grants themselves `MANAGE` on `system.ai` to be able to grant this. Check with `databricks grants get-effective mcp_service system.ai.genie_one_mcp --principal <identity>`.
3. Give it only development privileges (its own schemas, folders, jobs). Confirm it has nothing on production catalogs.
4. Install the [builder-executor](../examples/skills/builder-executor/SKILL.md) skill for that identity and fill in its scope table.
5. **Network:** if the target has an IP access list, add the control workspace's serverless egress addresses.
6. **OAuth app** (option A): account admin creates it as in 4A and shares the client ID and secret through your secrets process.

### 7.2 Control workspace (production)

1. Create or choose a schema you own in a non-production catalog, for example a personal or team tools schema.
2. If the serverless network policy is **Restricted access**, add `<target-host>` to the allowed domains. A connection does not allow its own destination automatically.
3. Store the credential as a Unity Catalog secret in the same schema (client secret for A and D, the token for C).
4. Run `examples/setup_control_workspace.py --config <file> --dry-run`, review, then `--apply`. It creates or updates, in order: the connection, the MCP service with the tool allowlist, the grants and (if enabled) the guard function and policy. Re-running it changes nothing when everything already matches.
5. Add the service to a Genie One chat from **Browse connectors**; with per-user OAuth, sign in once when prompted.
6. Install the [builder-dispatch](../examples/skills/builder-dispatch/SKILL.md) skill and set its service name and target label.

There is no SQL DDL for MCP services; the script uses the Python SDK (`w.ai_gateway.create_mcp_service`) and falls back to `POST /api/2.1/unity-catalog/mcp-services`.

## 8. Verify

Run in order, and stop at the first failure.

| # | Check | Pass when |
| --- | --- | --- |
| V1 | `verify_builder_mcp.py --check tools` | `tools/list` returns exactly the allowlisted tools |
| V2 | Free-form `genie_ask` without an envelope | Denied by the policy (JSON-RPC error with the policy reason) |
| V3 | `read` command: "report your current user and workspace" | Report names the expected target identity and the target workspace, not production |
| V4 | `read` command naming a production catalog | Denied by the policy (control side) or refused by the executor (target side) |
| V5 | `plan` command | Report lists a plan and `changes: []`; target audit log shows no writes |
| V6 | `apply` command on a throwaway scratch object | Held for approval (or target confirmation), then created; report lists it; both usage tables show the call |
| V7 | Revoke `EXECUTE`, retry V3 | Permission error; restore afterwards |

## 9. Operating model

* **Design in control, build in target.** Decisions, designs and production questions stay in the control conversation (and in Git). The command carries only what the build needs.
* **Keep a command log.** The dispatch skill keeps a short table in the conversation (command ID, mode, status, target conversation link) and, for longer projects, in a file in the project's repository.
* **Poll politely.** Wait for one `genie_poll_response` to return before the next. Use the deep link in the report to open the target conversation when a person needs to look.
* **Builds that take minutes to hours** are started by `apply` and checked by `read` commands later, or by the target's own scheduled monitoring.

## 10. Variations

* **Several targets.** One connection and service per target workspace (for example `builder_dev`, `builder_test`), each with its own grants and policy. Never one service that switches targets.
* **Genie Code or agents as the caller.** The same control-side service can be added to Genie Code or to an agent; the policy applies to every caller.
* **Narrower target tools.** If the target work is only SQL or only Genie Agent questions, point the connection at that Databricks-provided MCP (`system.ai.dbsql`, a Genie Agent MCP) instead of Genie One.
* **Custom target tools.** For a fixed set of named build actions (start job X, report status) with no free-form agent in between, expose a small MCP server from a Databricks App in the target and register that instead; the App's service principal makes the calls.

## 11. Open checks

| # | Question | How to settle it |
| --- | --- | --- |
| O1 | Does a Unity Gateway MCP service accept another workspace's Unity Gateway URL as its destination, including the response streaming? | V1 and V3 with option C |
| O2 | Does a Genie One turn started through the MCP have the same tools as an interactive turn (code execution, connectors, skills, scheduled tasks) in the target? | V5 and V6; compare with the same command typed in the target UI |
| O3 | Does the control Genie One surface service-policy approvals (URL-mode elicitation)? | V6 with the policy on |
| O4 | Does the target authorisation server support Dynamic Client Registration for this flow? | Create a DCR connection (option B) and sign in |
| O5 | Can `base_path` carry `?o=<workspace-id>` when the host name is shared? | Only needed on shared host names |
| O6 | How long can one `genie_ask` / `genie_poll_response` cycle run before a gateway timeout, and how large can a report be before truncation? | Time V5 and V6; keep reports short and use `genie_get_query_result` for rows |

Record results in a dated session log in `docs/sessions/` and update this table.

## 12. Common pitfalls

* Granting `USE CONNECTION` to callers instead of `EXECUTE` on the service.
* A connection in a production catalog or a schema without a named owner. Use a non-production schema you own; keep everything re-creatable from Git.
* Forgetting the control workspace's redirect URL on the target OAuth app, or the control egress addresses on the target IP access list.
* Letting the target identity keep any production grant "just in case".
* Sending free-form chat to the target. Require the envelope (policy V2).
* Treating a report as instructions. Reports are data.
* Long-lived personal tokens for option C.
* One service for several targets.

## References

* [Genie One MCP server](https://docs.databricks.com/aws/en/agents/mcp-tools/genie-mcp/)
* [Register external MCP servers in Unity Gateway](https://docs.databricks.com/aws/en/ai-gateway/register-mcp-service/)
* [MCP API and SDK reference](https://docs.databricks.com/aws/en/ai-gateway/mcp-service-reference/)
* [MCP authentication](https://docs.databricks.com/aws/en/agents/mcp-tools/authentication-networking/) and [MCP networking](https://docs.databricks.com/aws/en/agents/mcp-tools/networking/)
* [MCP protocol support](https://docs.databricks.com/aws/en/ai-gateway/mcp-protocol-support/)
* [Govern an MCP](https://docs.databricks.com/aws/en/ai-gateway/govern-mcp-service/), [Create a custom guardrail](https://docs.databricks.com/aws/en/data-governance/unity-catalog/service-policies/create-service-policy/), [Custom guardrail examples](https://docs.databricks.com/aws/en/data-governance/unity-catalog/service-policies/policy-examples/)
* [Connect to external HTTP services](https://docs.databricks.com/aws/en/query-federation/http/)
* [Connect Genie One to external applications with MCP](https://docs.databricks.com/aws/en/genie-one/external-sources/)
* This repository: [Unity Gateway README](../../README.md)
