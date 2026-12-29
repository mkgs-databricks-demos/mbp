# 2026-12-29 Research and design (phases 1-4)

## Goal

Document the research and design for the builder Genie One MCP using the standard process: research, semantics, positioning, diagrams, review gate, then L100 to L400.

## Changes

* `docs/research/`: 01 platform capabilities (findings F1-F11, gaps, spikes S1-S6), 02 security threat model (T1-T12 mapped to controls, added tests), 03 alternatives (A1-A7).
* `docs/semantics/builder-genie-one-mcp-glossary.md`: 10 terms for Unity Catalog Pages with tagging strategy and priority.
* `docs/pitch/`: leadership and practitioner narratives (slide by slide).
* `docs/diagrams/mermaid/`: 01-07 as `.md` sources (the two earlier `.mmd` files replaced by `.md` files with the same content plus a description).
* README documents table and guide diagram references updated.
* Review gate artifact (Genie artifacts folder): "Builder Genie One MCP Design Review", with rendered previews, L100 outline, planned L200-L400 documents and review questions R1-R10.

## Decisions

None new; R1-R10 are open for the owner.

## Verification

All seven Mermaid sources rendered without errors (preview PNGs, not committed). No live tests.

## Observations

* Industry guidance (MCP security best practices, OWASP MCP cheat sheet, OWASP Top 10 for Agentic Applications 2026) supports the design choices: no token passthrough, authorisation outside the model, agent output as data, approvals bound to the exact call.

## Follow-ups

* Owner answers R1-R10.
* Then: render diagrams to `docs/diagrams/svg/` and `docs/diagrams/html/` with a render script, mark outputs `linguist-generated`, write the L100 (markdown and HTML), then L200-01 to L200-05, L300-01 to L300-03 and the L400 runbook.
* Spikes S1-S6.
