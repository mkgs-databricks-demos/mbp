# Build 9 Customer Path and Versioning: Unknowns

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: research notes for build 9

## Field findings

* Runs took 8-14 hours on large use cases; teams could not predict run time or cost.
* A child build mixed SDK versions (observation 42).
* Users confused the SDK's scope (modeled knowledge on existing tables) with ETL.

## Unknowns

| # | Unknown | Proposed probe |
|---|---|---|
| 9-U1 | Per-run cost attribution | Job tags (`project`, `domain`, `build`, `sdk_version`) on the build and session jobs; read `system.billing.usage` by tag; Genie usage by identity |
| 9-U2 | Run-time sizing guidance | Fit minutes per table (from 3b-S2) and per benchmark question (about 1 per minute, observation 93) into a sizing table |
| 9-U3 | Version pin enforcement across owner-run sessions (C2) | Status files carry `sdk_version`; gates compare with the pin |
| 9-U4 | Regression run on one pinned version (C1) | Third customer-path child on the build-9 release |

## Sources

* `docs/plans/build-3/REQUESTS.md` C1, C2, C18; `docs/build-2-observations.md` rows 42, 93
