# Session summary: level 5 monitor design, track A (2026-12-23 to 2026-12-24)

**Branch:** `mg-genie-build-waves-level5` (from `main` after PR #26; design commit `8989108`).
**Tests:** 499 passed on the framework folder (docs only; no code changed).

## Goal

Review `main` after PR #26, plan the backlog, and design backlog track A (level 5 autonomy: items 32, 37, 40-42 with prerequisites 10, 11, 1/14 and 43) with the owner's discovery-to-design process: research, diagrams, review gate, L100, L200s, L300s, L400.

## Changes

* Backlog: items 43-46 added (session jobs `run_as`, internal identifiers in a public repo, `prod` target hardcoding, backlog upkeep); item 35 closed (35a/35b in item 36, 35c to a new "Platform asks" section); item 36 off the level 5 path; item 37 updated (push tick, measured go-live); item 32 per-kind measured go-live and v1 decision kinds.
* Research `docs/research/2026-12-23_level5-monitor-platform-research.md` (v0.3 plus addendum F10-F11: `ai_decide`, LLM judge practice).
* Diagrams 01-05 (`docs/diagrams/mermaid/`, rendered to `svg/` and `html/` by `docs/diagrams/render_diagrams.py`).
* Design docs in `docs/design/level5-monitor/`: L100 (v0.2, with L100 HTML), L200-01 to L200-07, L300-01 to L300-05, L400.
* `.gitattributes`: generated SVG and HTML marked `linguist-generated`.

## Decisions

All owner decisions are logged in the L100 decision log: A1-A6 (research), R1-R7 (review gate), D1-D23 (L200s). Highlights: tick = push from run start, gate and verdict plus an hourly safety schedule with the queue on; monitor runs as the developer; guarded executor `monitor_act.py` (C14) at every level; nine v1 decision kinds, all starting in shadow; measured go-live per kind (5 / 90 % / 90 % / no irreversible disagreement) and a general gate (20 decisions from 3 projects); custom aligned judge plus `ai_decide` as a second opinion and as a kind-classification check; one Genie One thread per build and a daily digest; the monitor may destroy only the spike instances it created.

## Verification

* All five Mermaid diagrams render with Mermaid 11 (Playwright in the Genie sandbox).
* `main` review: 499 tests pass; no conflict markers.

## Observations

* Item 43 (found by reading code): session jobs lack `run_as`; not reproduced live.
* The GitHub MCP connector can read but not write to the org's repos (403); Git in the workspace and in Genie Code job tasks is unaffected.
* Genie One's code execution in the design workspace reaches the build workspace's API (401 without a credential) but cannot create Databricks Sandboxes or run the CLI, and the Sandbox API is not available in the design workspace. Cross-workspace options are written up in `docs/research/2026-12-24_cross-workspace-genie-one-control.md` (customer-neutral).

## Follow-ups

* Spike runbook `docs/plans/2026-12-24_level5-spikes-runbook.md` (S0, S8, S1, S15 with pass checks) and hand-off prompt `docs/prompts/level5-spikes-handoff.md` for a Genie One chat in the build workspace.

* Spikes: S0 (Genie One in the build workspace driving a persisted builder sandbox created by `scripts/create_builder_sandbox` with `auth_mode=native`), S15 (one Genie One across workspaces through a Unity Gateway MCP service), S8 (push from a gate notebook, queue), S1 (one tick end to end), then S3/S3b, S6, S7, S11, S12; S13 when the bakehouse3 shadow rows arrive with the GOMK SDK Build 2 results.
* Prerequisites before building: item 43, W1 (owner decisions), W2 (preconditions), W4 (`fresh_since`), the item 40 helper.
* Items 44-46 (hygiene).
