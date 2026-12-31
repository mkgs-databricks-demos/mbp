# Session 81 - Wave 2-18: Customer Path Run Report on 0.2.x (2026-12-24)

* **Session:** 81, wave 2-18, build run `858914245062436` (job `419885870201924`, task `w2-18_session`), continuation 0
* **Plan:** `docs/plans/build-2/81_customer_path_report.md` (mode edit, allow_execute true)
* **Branch:** `mg-genie-ontology-build-2-plan` (head `2828aac`)
* **Status:** pass

## Summary

Read both P2-5 children read-only (`bakehouse2` previews off, passing run `557758343291315`; `bakehouse3` previews on, passing run `780404945425020`): verdicts, tuning summaries, accuracy histories, benchmark review, owner acceptance, report simulations, preview recommendations, owner setup notes and `docs/build-2-observations.md` rows 15-42. Wrote the run report, appended intervention-log rows 20-41 (and build-3 links on rows 16-19), and created the build-3 request list C1-C18.

## Findings

* Both children `BUILD_PASSED`, both with owner interventions; every failed gate traced to a template or SDK defect.
* Shared benchmark version 6, Chat mode, all 139 single-turn questions: `bakehouse2` 131/139 (94.2%), `bakehouse3` 133/139 (95.7%); split rows differ (106/33 vs 104/35). Chains 3/8 vs 1/8.
* SDK versions: `bakehouse2` 0.2.0 -> 0.2.1 -> 0.2.2; `bakehouse3` pinned 0.2.3 with tuning iterations 6-7 on 0.2.5.
* Previews: `wikis` output lost to re-registration; `mv_relationships` worked only after a manual probe; `domain_creation` has no probe.
* `.local/build-2.json` lacks `customer_path_baseline_root`; owner request filed (C18).

## Decisions

* Build-3 IDs start at C1. Observations already fixed in 0.2.1-0.2.5 get no request of their own; C1 (one clean pinned regression run) verifies them, so every intervention links a request or a documented prerequisite.
* Comparison uses only the version 6 numbers; each child's own full-set numbers are listed but marked not comparable.

## Files changed

| File | Change |
|---|---|
| `docs/customer-path/run_report_0.2.0.md` | created |
| `docs/customer-path/run_plan.md` | intervention-log intro, build-3 links on rows 16-19, rows 20-41 added |
| `docs/plans/build-3/REQUESTS.md` | created (C1-C18) |
| `docs/sessions/2026-12-24_w2-18-81-customer-path-run-report.md` | this summary |

`docs/sessions/INDEX.md` not edited (outside owned paths).

## Checks

| Check | Result | Detail |
|---|---|---|
| customer_path_verdict | pass | Verdict per preview setting with roots, passing runs and verdict messages; version 6 side-by-side table (all, tuning, holdout, cross-view, chains; Chat) |
| interventions_closed | pass | Rows 16-41 each link a prerequisite or a C request; anchors checked against the REQUESTS headings |
| relative_links | pass | Links in the 3 written files point at existing files (`run_report.md`, `release_0.2.1`-`0.2.4`, sdk-0.2.3 session, build-2 REQUESTS, observations) |

## Requests

* Owner: add `customer_path_baseline_root` to `.local/build-2.json` (C18).
