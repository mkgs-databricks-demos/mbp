# Positioning: Builder Genie One MCP (builders and platform engineers)

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.1 (narrative, slide by slide)
**Date:** 2026-12-29
**Audience:** data and platform engineers, solution architects and anyone who will set it up or use it day to day.

## Slide 1. Title

**Stay in production Genie One. Ship to dev.**

## Slide 2. What you do today

* Ask design questions in production, then open the dev workspace, start a new chat, paste the design, lose the context.
* Or build a quick prototype in production "just this once".

## Slide 3. What changes

* In production Genie One you say: "send this to dev as a plan".
* Genie One writes a command envelope, shows it, sends it, polls, and shows the dev report with links.
* You say "apply it", approve once, and dev builds it.

*Diagram:* 02 command flow.

## Slide 4. What it is made of

| Piece | Where | You create it with |
| --- | --- | --- |
| Schema you own | Production (non-production catalog) | `CREATE SCHEMA` |
| HTTP connection to dev's Genie One MCP | That schema | setup script |
| MCP service with four tools | That schema | setup script |
| Guard policy | On the service | setup script + SQL file |
| `builder-dispatch` skill | Production Genie One | copy the skill |
| `builder-executor` skill | Dev Genie One | copy the skill |
| OAuth app (per-user option) | Dev account | account admin |

*Diagram:* 06 setup sequence.

## Slide 5. The command envelope

Show the `[builder-command v1]` block and the `[builder-report v1]` block from the guide. Three modes: `read`, `plan`, `apply`.

## Slide 6. Guardrails you will notice

* Free-form questions to dev are denied: use the envelope.
* Naming a production catalog or host is denied.
* `apply` asks for approval.
* Dev refuses anything outside its scope table.

## Slide 7. Getting started

1. Fill in the YAML.
2. `setup_control_workspace.py --dry-run`, review, `--apply`.
3. Add the service in Genie One, sign in, install the skills.
4. `verify_builder_mcp.py --check tools envelope whoami plan`.

*Diagram:* 07 rollout plan.

## Appendix. Troubleshooting

| Symptom | Likely cause |
| --- | --- |
| `-32007` or permission error | Missing `EXECUTE` on the service (production) or on `system.ai.genie_one_mcp` (dev) |
| `-32006` / sign-in link | First use with per-user OAuth: sign in |
| `-32003` with a reason | Tool not allowlisted or the guard policy denied the call |
| Timeout or connection refused | Dev IP access list or production serverless egress policy |
| Report missing `command_id` | Dev skill not installed for the target identity |
