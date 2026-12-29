# 2026-12-29 Initial design

## Goal

A repeatable pattern that lets a person stay in a production Genie One for design and question answering while sending build commands to a development workspace, keeping development and production separate.

## Changes

* New folder `unity-gateway/builder-genie-one-mcp/` with README, design guide v0.1, two Mermaid diagrams.
* Examples: config template, idempotent control-workspace setup script (dry run by default), command guard policy function, verify script, `builder-dispatch` (control) and `builder-executor` (target) skills.
* `unity-gateway/README.md` examples table and root `README.md` row updated.

## Decisions

* Use the Databricks-provided Genie One MCP (`system.ai.genie_one_mcp`) in the target as the destination, registered in the control workspace as an MCP service on a **schema-level** HTTP connection (no metastore privilege needed).
* Identity preference: per-user OAuth (custom OAuth app in the target account) > DCR (if supported) > bearer token (single-user stopgap) ; machine-to-machine for team builds.
* One-way command path with a typed command envelope (`read`, `plan`, `apply`) and a structured report; `apply` held for approval; reports treated as untrusted data.
* Tool allowlist: `genie_ask`, `genie_poll_response`, `genie_get_query_result`, `genie_cancel_response`.
* One service per target workspace.

## Verification

Documentation review only. Scripts parse; none has run against a workspace.

## Observations

* Unity Gateway forwards server messages only when a request completes and does not support server-to-client requests, so the asynchronous ask-then-poll shape of the Genie One MCP fits well.
* Service policy ASK depends on the calling client supporting URL-mode elicitation.

## Follow-ups

* Run V1-V7 (guide section 8) with the bearer variant first, then per-user OAuth.
* Settle open checks O1-O6 and record them here.
* Confirm the `genie_ask` argument name used by the guard policy (`verify_builder_mcp.py` prints it).
* Optional: render the diagrams to SVG and mark outputs `linguist-generated` in `.gitattributes`.
