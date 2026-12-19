# UC Wikis Results — bakehouse_retail_sales

**wikis off**

Session 07b, wave 4, build run 776400573968368; re-validated in build run 872999132933741 (inputs unchanged: requested `off`, effective `off`).

## Mode resolution

| Input | Value |
|---|---|
| `sdk_config.json` `features.previews.wikis` (requested) | `off` |
| `docs/previews/capabilities.json` `modes.wikis` (effective) | `off` (source `override`) |
| Wikis API probe | `enabled` (404 NOT_FOUND on the probe table: API answers, no wiki yet) |
| Effective mode | `off` |

The owner set wikis to `off` for build run 1 (all previews off; run 2 repeats with previews on, per `PROJECT_MEMORY.md`). Per plan 07b task 1, no drafts were generated, no lint ran, and no wiki was read, created, updated or published.

## Objects

None processed (mode `off`). No drafts exist in `docs/previews/wikis/`.

## Lint findings

None (lint not run in mode `off`). No draft was upserted, so no upserted draft has lint findings.

## Owner requests

None. To enable wikis in a later run, set `sdk_config.json` `features.previews.wikis` to `suggest` (drafts and lint only) or `apply` (drafts, lint and draft upsert); the probe shows the API is available.
