# Glossary: Builder Genie One MCP

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.1
**Date:** 2026-12-29

Terms are structured for Unity Catalog Pages: definition, business context, data usage, related terms, source.

## Control workspace

* **Definition:** The workspace where a person chats with Genie One and from which commands are sent. Usually production.
* **Business context:** Holds the governed data, Unity Ontology and decisions that make designs good. Must not be changed by builds.
* **Data usage:** Hosts the MCP service, its HTTP connection, the guard function and secrets, in a schema with a named owner; usage in `system.ai_gateway.usage`.
* **Related terms:** Target workspace, Builder MCP service.
* **Source:** guide section 2.

## Target workspace

* **Definition:** The workspace where commands are carried out. Development, sandbox or build workspace.
* **Business context:** The only place where builds create or change objects.
* **Data usage:** Runs `system.ai.genie_one_mcp`; its usage and audit logs record each command.
* **Related terms:** Control workspace, Target identity.
* **Source:** guide section 2.

## Target identity

* **Definition:** The principal the target workspace sees for a command: the caller (per-user OAuth), one token owner (bearer) or a service principal (machine-to-machine).
* **Business context:** Determines what a command can reach; must hold no production grants.
* **Data usage:** Appears as the user in target audit logs and usage rows.
* **Related terms:** Per-user OAuth, Builder MCP service.
* **Source:** guide section 4.

## Builder MCP service

* **Definition:** The Unity Gateway MCP service in the control workspace whose connection points at the target's Genie One MCP.
* **Business context:** The single, revocable door from production to development.
* **Data usage:** Three-part name `<catalog>.<schema>.<service>`; `EXECUTE` grants; tool selection; service policy.
* **Related terms:** Schema-level connection, Command guard.
* **Source:** guide section 3.

## Schema-level connection

* **Definition:** A Unity Catalog HTTP connection created inside a schema (`connections/<catalog>.<schema>.<name>`), not at the metastore.
* **Business context:** Lets a schema owner register an external MCP without metastore privileges.
* **Data usage:** Holds host, base path and the target credential (or references a Unity Catalog secret).
* **Related terms:** Builder MCP service.
* **Source:** Connect to external HTTP services; repo `unity-gateway/README.md`.

## Command envelope

* **Definition:** The required text block `[builder-command v1] ... [/builder-command]` that carries one command: `command_id`, `mode`, `intent`, `scope`, `steps`, `inputs`, `constraints`, `expected_report`.
* **Business context:** Makes every cross-workspace request explicit, typed and reviewable.
* **Data usage:** Parsed by the guard policy (envelope present, mode, production markers); `command_id` is the audit join key.
* **Related terms:** Command mode, Builder report.
* **Source:** guide section 6.

## Command mode

* **Definition:** `read` (look only), `plan` (return a plan, change nothing) or `apply` (carry out the listed steps).
* **Business context:** Separates looking, planning and changing so only changes need approval.
* **Data usage:** The guard policy allows `read`/`plan` and holds `apply` for approval.
* **Related terms:** Command envelope, Command guard.
* **Source:** guide section 6.

## Builder report

* **Definition:** The target's structured reply `[builder-report v1] ... [/builder-report]` with status, actions, changes, links and follow-ups.
* **Business context:** Lets a person see exactly what happened without opening the target workspace.
* **Data usage:** Untrusted data in the control conversation; never executed as instructions.
* **Related terms:** Command envelope.
* **Source:** guide section 6.

## Command guard

* **Definition:** The service policy SQL function on the Builder MCP service that ALLOWs, DENYs or ASKs on each call.
* **Business context:** The deterministic control point outside the model.
* **Data usage:** `examples/sql/command_guard_policy.sql`; fail-closed.
* **Related terms:** Service policy, Command mode.
* **Source:** Create a custom guardrail.

## Production marker

* **Definition:** A string (host name, catalog name) that must never appear in a command.
* **Business context:** Stops production identifiers and data travelling into development.
* **Data usage:** `control.production_markers` in the config; checked by the command guard.
* **Related terms:** Command guard.
* **Source:** guide section 5.2.

## Tagging strategy and implementation priority

| Object | Tag | Value | Priority |
| --- | --- | --- | --- |
| Control schema holding the service | `purpose` | `builder_mcp` | P1 |
| Control schema | `environment` | `control` | P1 |
| Builder MCP service | `target_workspace` | target label (for example `dev`) | P1 |
| Target schemas the executor may change | `environment` | `development` | P1 |
| Target schemas | `managed_by` | `builder_executor` | P2 |

Load the P1 terms as Unity Catalog Pages first (control workspace, target workspace, target identity, builder MCP service, command envelope); the rest follow once the spikes pass.
