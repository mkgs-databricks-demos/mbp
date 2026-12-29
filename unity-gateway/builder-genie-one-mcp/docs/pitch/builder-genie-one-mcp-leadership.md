# Positioning: Builder Genie One MCP (platform and architecture leaders)

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.1 (narrative, slide by slide)
**Date:** 2026-12-29
**Audience:** heads of data platform, enterprise architecture, security and governance.

## Slide 1. Title

**Design where the knowledge is. Build where it is safe.**
One Genie One conversation, two workspaces, no shortcuts around governance.

## Slide 2. The problem

* Production holds what makes Genie One useful for design: governed data, Unity Ontology, certified metrics, Genie Agents.
* Development is where code, pipelines and jobs belong.
* People either switch conversations and copy designs by hand, or build where the context is: production.

*Speaker note:* ask the audience how designs move from the people who know the data to the people who build today.

## Slide 3. The insight

* Every workspace already exposes Genie One as a governed MCP service.
* Unity Gateway can register that service from another workspace, inside a schema the team owns, with its own grants, tool list, policy and audit.
* So the production conversation can *ask* development to build, without production gaining write access to development data or development gaining any path into production.

## Slide 4. The solution

* A **builder MCP service** in production points at development's Genie One.
* Each command is a typed envelope: **read**, **plan** or **apply**.
* A deterministic policy outside the model blocks free-form chat and production identifiers, and holds every **apply** for a person.
* Development carries out the command as a development identity and returns a structured report with links.

*Diagram:* 01 architecture.

## Slide 5. Why it is safe

| Control | Where |
| --- | --- |
| Separate identity with no production grants | Development |
| `EXECUTE` on one service, never the connection | Production |
| Exact tool allowlist | Production |
| Policy: envelope required, production markers denied, apply held for approval | Production |
| Scope contract and refusal rules | Development |
| Usage and audit logs, joined by command ID | Both |
| One-step kill switch (revoke grant, connection or OAuth app) | Either |

*Diagram:* 05 security layers.

## Slide 6. Value

* **Faster design-to-build loop:** no copy and paste between conversations; the design and the build request sit in one place.
* **Less risk:** building moves out of production by default, and every cross-workspace action is typed, approved and logged.
* **Nothing new to run:** both ends are Databricks-managed; setup is a schema, a connection, a service, grants and a policy.
* **Reusable:** one service per target workspace; the same pattern works for Genie Code and agents.

Measure in a pilot: time from approved design to first development build, share of builds started from production conversations, number of policy denials (expected to fall as people learn the envelope).

## Slide 7. Next steps

1. Pick one team and one development workspace.
2. Run the spikes (gateway path, tool parity, approvals) with a short-lived single-user token.
3. Move to per-user OAuth with an OAuth app in the development account.
4. Pilot for two weeks; review the audit trail and the measures above.

## Appendix A. Identity options

Per-user OAuth (recommended), Dynamic Client Registration (to test), bearer token (single-user stopgap), machine-to-machine (team builds). *Diagram:* 03.

## Appendix B. Access model

Who gets which grant on each side. *Diagram:* 04.

## Appendix C. Threat model summary

Twelve threats mapped to controls; see Research 02.
