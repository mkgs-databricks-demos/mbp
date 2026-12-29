# Research 03: Alternatives for working across a production and a development workspace

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.1
**Date:** 2026-12-29
**Question:** Which ways of letting a person design in production and build in development exist, and when is the Builder Genie One MCP the right one?

## 1. Options

| # | Option | How it works | Identity in development | Strength | Weakness |
| --- | --- | --- | --- | --- | --- |
| A1 | **Two conversations** | Design in production Genie One, copy the result into development Genie One | The user, natively | Nothing to build; full separation | Manual hand-off; context lost; people drift into building in production |
| A2 | **Git as the hand-off** | Production Genie One writes designs to a repository; development Genie One or CI builds from it | The user or CI principal | Reviewable, versioned, durable | Two conversations still; slower loop |
| A3 | **Builder Genie One MCP** (this design) | Production Genie One calls development Genie One through a Unity Gateway MCP service | Per user (OAuth), shared (bearer) or a service principal | One conversation; governed and audited on both sides; nothing to host | Depends on S1-S3; free-form agent on the far side needs a scope contract |
| A4 | **Narrow Databricks-provided MCP** | Register the development workspace's Databricks SQL or a Genie Agent MCP instead of Genie One | As A3 | Smaller tool surface | Can't build (SQL and questions only) |
| A5 | **Launcher App MCP** | A Databricks App in development exposes a few named tools (start job, status); registered in production as an MCP service | The App's service principal | Fixed, auditable actions; no free-form agent | Must be built, hosted and maintained; less flexible |
| A6 | **CI/CD only** | Production Genie One opens pull requests; pipelines deploy to development | CI principal | Strongest change control | No interactive building; needs repository write from production |
| A7 | **Direct REST/CLI from production code** | Production notebook or code calls development APIs with a stored token | The token owner | Simple to script | Long-lived tokens in code, no tool governance, no policy point: avoid |

## 2. When to choose which

* Choose **A3** when people should stay in one conversation and the work in development is exploratory or varied (bundles, notebooks, pipelines, Genie Agents, jobs).
* Add **A2** under any option: designs and decisions belong in Git regardless of how commands travel.
* Prefer **A5** when the actions are few and fixed, or a regulator wants a closed list of operations.
* Prefer **A6** for promotion to test and production. A3 is for development only.
* Avoid **A7**.

## 3. Combining options

A3 and A5 share the control-side pattern: both are an MCP service on a schema-level connection with grants and a policy. Start with A3, and move a command to A5 when it becomes routine enough to deserve a fixed tool.

## Sources

* Research 01 and 02 in this folder; repository sections `unity-gateway/README.md`, `sdlc-best-practices`, `developer-user-isolation-in-uc`.
