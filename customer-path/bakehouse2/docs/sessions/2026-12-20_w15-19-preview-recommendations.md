# 2026-12-20 w15-19 Preview Recommendations (bakehouse_retail_sales)

Session 19, wave 15, mode edit (allow_execute), run 557758343291315 (job 666197277893038, task `w15_session`), continuation 0. Owner authorizations: none beyond session scope; none were needed. Branch `genie-build-bakehouse2` confirmed read-only (`git rev-parse`). The UC skill `genie_build_session_runner` did not load by its UC id; the workspace fallback `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md` was used (already reported by sessions 09-17).

## Problems and root causes

* The SDK checkout in this Git folder (`mbp-bakehouse2/genie-ontology-modeled-knowledge-sdk/src`) has no `config.resolve_modes` (older than the 0.2.2 the project uses). Used the `mbp` checkout (`__version__` 0.2.2), as session 08c did.
* `resolve_modes(cfg, capabilities.json)` with the whole file returns `probe: unknown, detail: not probed` for every feature; passing `capabilities.json` `probes` gives the recorded probe results, which match `capabilities.json` `features`. Used the `probes` call.

## Results

* All six preview features: requested `off`, effective `off` (source `override`). `local_mv_mode`: requested and effective `suggest` (default, not probe-gated). No warnings, no requests, no downgrades.
* Deployed dashboard file has 6 datasets, none `local_*`; `docs/previews/local_metric_views.md` does not exist, so the backlog has 0 rows and 0 suggest candidates.
* 4 owner actions: publish or keep the 22 DRAFT UC Pages (count checked against the 22 DRAFT rows in `docs/pages/pages_results.md`), create the proposed domain/subdomains from `docs/domain_manifest.yml`, decide on metric view relationships (`docs/previews/mv_relationships.md`), and fix the `docs/previews/query_time_joins.md` ownership gap raised by session 08.

## Files modified

* `docs/previews/RECOMMENDATIONS.md` (new)
* `docs/previews/README.md` (new)
* `docs/recommendations/local_mv_backlog.md` (new, from run kit template)
* `PROJECT_MEMORY.md` (`## Preview features` body only; `git diff` shows no other hunk)

No UC objects, local metric views or preview resources were created or changed; no deploys; no Git writes.

## Checks

| Check | Result |
|---|---|
| preview_report (files exist; downgrades listed: none; every dashboard local MV has a backlog row: 0 local MVs) | pass |
| owner requests: one per owner action (4), per downgrade (0), per backlog row/candidate (0) | pass |
| PROJECT_MEMORY.md only Preview features section changed (`git diff`) | pass |
| no local metric view / preview resource created | pass |

## Requests

Four normal-priority owner requests (see status file and `docs/previews/RECOMMENDATIONS.md` `## Owner actions`).
