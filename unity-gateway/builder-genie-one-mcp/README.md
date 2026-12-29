# Builder Genie One MCP

Design and ask questions in a **production** Genie One, and send build commands to a **development** workspace, without leaving the production conversation and without giving production any write path into development (or the other way round).

The pattern registers the development workspace's Genie One MCP server as a governed **Unity Gateway MCP service** in a schema you own in the production workspace. Production Genie One then hands a structured command to Genie One in the development workspace, which carries it out with its own identity, tools and permissions there and reports back.

```
Production workspace (control)                       Development workspace (target)
+------------------------------+                     +-------------------------------+
| Genie One: design, Q&A,      |   genie_ask / poll  | Genie One MCP                 |
| Unity Ontology, decisions    | ------------------> | (system.ai.genie_one_mcp)     |
|        |                     |                     |        |                      |
| MCP service (your schema)    |                     | Genie One turn as the target  |
|  tool allowlist, policy,     |   HTTPS, per-user   | identity: code, jobs, bundles,|
|  EXECUTE grant, usage audit  |   OAuth credential  | Git, dev catalogs only        |
| HTTP connection (your schema)| <------------------ | answer + deep links           |
+------------------------------+                     +-------------------------------+
```

## Documents

| Document | Topic |
| --- | --- |
| [docs/guide.md](docs/guide.md) | Practical guide: roles, architecture, identity options, security layers, command contract, setup, verification, operating model, open checks, pitfalls |
| [docs/research/2026-12-29_platform-capabilities-research.md](docs/research/2026-12-29_platform-capabilities-research.md) | Research 01: Genie One MCP, Unity Gateway MCP services, connections, authentication, policies, protocol and networking; spikes S1-S6 |
| [docs/research/2026-12-29_security-threat-model.md](docs/research/2026-12-29_security-threat-model.md) | Research 02: threats T1-T12 for agent-to-agent commands across workspaces, mapped to controls |
| [docs/research/2026-12-29_alternatives-research.md](docs/research/2026-12-29_alternatives-research.md) | Research 03: alternatives (two conversations, Git hand-off, App MCP, CI/CD, narrow MCPs) and when to choose each |
| [docs/semantics/builder-genie-one-mcp-glossary.md](docs/semantics/builder-genie-one-mcp-glossary.md) | Glossary for Unity Catalog Pages, with tagging strategy |
| [docs/pitch/builder-genie-one-mcp-leadership.md](docs/pitch/builder-genie-one-mcp-leadership.md) | Positioning narrative for platform, architecture and security leaders |
| [docs/pitch/builder-genie-one-mcp-practitioners.md](docs/pitch/builder-genie-one-mcp-practitioners.md) | Positioning narrative for builders and platform engineers |
| [docs/diagrams/mermaid/](docs/diagrams/mermaid/) | 01 architecture, 02 command flow, 03 identity options, 04 access model, 05 security layers, 06 setup sequence, 07 rollout plan |
| docs/design/ | L100 to L400 design documents (after the design review gate) |
| [docs/sessions/INDEX.md](docs/sessions/INDEX.md) | Session logs |

## Examples

| Example | What it does | Runs in |
| --- | --- | --- |
| [examples/builder_genie_one_mcp.example.yml](examples/builder_genie_one_mcp.example.yml) | Every value the setup needs, in one file (copy, rename, fill in) | n/a |
| [examples/setup_control_workspace.py](examples/setup_control_workspace.py) | Idempotent setup of the schema, HTTP connection, MCP service, grants and optional service policy. Dry run by default | Control workspace (notebook or CLI) |
| [examples/sql/command_guard_policy.sql](examples/sql/command_guard_policy.sql) | Service policy function: command envelope required, production markers blocked, `apply` commands held for approval | Control workspace |
| [examples/verify_builder_mcp.py](examples/verify_builder_mcp.py) | Calls the control-workspace MCP service: `tools/list`, an identity check and a read-only command | Control workspace |
| [examples/skills/builder-dispatch/SKILL.md](examples/skills/builder-dispatch/SKILL.md) | Personal skill for Genie One in the control workspace: how to write, send and track a command | Control workspace |
| [examples/skills/builder-executor/SKILL.md](examples/skills/builder-executor/SKILL.md) | Personal skill for Genie One in the target workspace: how to check, run and report a command | Target workspace |

## Quick start

1. **Target workspace.** Give the identity that will act there `EXECUTE` on `system.ai.genie_one_mcp` (plus `USE CATALOG system`, `USE SCHEMA system.ai`) and only development privileges. Install the `builder-executor` skill for that identity.
2. **Target account.** An account admin creates a custom OAuth app with redirect URL `https://<control-host>/login/oauth/http.html` and scopes `ai-gateway offline_access` (skip this for the bearer-token or machine-to-machine variants).
3. **Control workspace.** Fill in the YAML file, run `setup_control_workspace.py` once with `--dry-run`, review the plan, then run it with `--apply`.
4. Add the MCP service to a Genie One chat from **Browse connectors**, sign in once, install the `builder-dispatch` skill, and run `verify_builder_mcp.py`.
5. Start with `mode: read` and `mode: plan` commands; allow `mode: apply` only after the checks in [guide.md section 8](docs/guide.md#8-verify) pass.

## Related sections

* [Unity Gateway README](../README.md): registering external MCP servers, authentication options, permissions, pitfalls.
* [devin-mcp](../devin-mcp/docs/guide.md): another agent-to-agent pattern (Genie Code driving an external coding agent).
* [developer-user-isolation-in-uc](../../developer-user-isolation-in-uc/docs/uc-naming-convention-reference.md): keeping development objects out of production catalogs.
