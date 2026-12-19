# 2026-12-19: Owner Setup (Run 1, Previews Off)

## Goal
Owner steps before the first bakehouse2 build (`docs/customer-path/run_plan.md` steps 1-12 in the SDK repo): Discover domain, guided notebook, scaffold commit, genie-build-waves instance deploy and setup. This child build is the build-2 P2-5 customer-path test on SDK `0.2.0`.

## Steps and evidence

| # | Step | Result |
|---|---|---|
| 1 | SDK setup | Skipped: done by build 2 (SDK `0.2.0` released, `sdk_smoke` passed, 7 skills published) |
| 2 | Discover domain | New domain `[mkgs] Bakehouse`, tag key `mkgs_bakehouse`, owned by the project owner (`domains/03bc5dd2-aefe-4081-acc3-570eb6e6c78b`). Created after freeing account domain capacity (see the build-2 owner summary) |
| 3 | Git folder | `/Workspace/Users/matthew.giglia@databricks.com/mbp-bakehouse2` on `genie-build-bakehouse2` (branched from `main` `bd12c05`) |
| 4-7 | Guided notebook | SDK `notebooks/init_ontology_project` run as one-time serverless job run `986872914040354` (task run `538744875061774`) with every widget passed explicitly; `sdk_wheel` = `releases/0.2.0` wheel, `vendor` = `false`. `validate_config` 0 errors, `check_access` 0 problems, every prerequisite `pass` except `scaffold_committed` (expected before step 9). 51 files scaffolded; both overrides files written and gitignored |
| 8 | Validate | `ontology-metric-views`: `bundle validate --strict --target dev` OK (`bakehouse2-ontology-metric-views`). Agents bundle not validated yet (no agents before wave 6) |
| 9 | Commit | `e5009d0` "Scaffold bakehouse2 (P2-5 customer-path child, SDK 0.2.0)", 53 files, pushed (remote at `e5009d0`) |
| 10 | Instance deploy | Owner ran `scripts/deploy_instance.py --target dev --vars .../bakehouse2.vars.json` (check-only, then deploy) from the mbp checkout on `mg-genie-ontology-build-2-plan`: pre- and post-deploy checks passed, first deploy, 5 resources created |
| 11 | Skills | Sessions load the SDK skills by UC id from `hls_fde_dev.dev_matthew_giglia_ontology_sdk` (`skill_load` passed) |
| 12 | Setup | Setup run `9679037320428` SUCCESS: 3 framework skills published, setup sync up to date at `e5009d0`, 226 build and 3 smoke tasks patched. `validate_manifest`: 0 errors, 0 warnings (18 waves, 25 sessions); `validate_authorizations`: none |

## Instance (genie-build-waves, `-bakehouse2`)

| Item | Value |
|---|---|
| Instance root | `/Workspace/Users/matthew.giglia@databricks.com/.bundle/genie-build-waves-bakehouse2/dev` (source-linked to the mbp checkout) |
| Build job | `666197277893038` |
| Smoke job | `946549156962612` |
| Setup job | `361058231455570` |
| Vars file | `/Workspace/Users/matthew.giglia@databricks.com/genie-build-waves-instances/bakehouse2.vars.json` (outside the repo) |
| Framework skills | `genie_build_session_runner`, `genie_build_wave_integrator`, `genie_build_monitor` in the SDK schema; each `SKILL.md` byte-identical to the mbp checkout (monitor sha256 `bfbe951c`) |
| Monitor | mkgs-devin `72bab3e9-303d-4443-b43e-9eaab474d8bb`: `CAN_MANAGE_RUN` on the build job; `USE CATALOG`, `USE SCHEMA`, `READ_VOLUME` on the monitor skill (existing grants, so setup reported `monitor_grants: null`) |

## Run-1 settings
* Target: `hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology` (config `bakehouse2_ontology`), sources `samples.bakehouse` (4 sales tables), warehouse `24087b85239cacac`.
* `features.previews`: `default_mode` and all six features `off`. `local_mv_mode` default (`suggest`).
* Run 2 repeats the build with previews in `suggest`/`apply`.

## Findings (for the P2-5 report)
1. `setup_project.DEFAULT_SKILL_IDS` lists six skills and omits `ontology_dashboard` (added in build 2): the `skills` prerequisite reports "6 skills" and does not check the seventh. It is published, so plan 08b works.
2. The `sdk_wheel` prerequisite reads `sdk_wheels/.internal/...-0.2.0...whl`, not `releases/0.2.0/`: the child bundles install the deployed copy (same contents as the published wheel; only zip timestamps differ).
3. Running the guided notebook as a one-time job run (all widgets as `base_parameters`) avoids both stale widget values and serverless edits to the SDK checkout; no copy of the notebook is needed.
4. Session 05's authorization creates and drops `scratch_bakehouse2_*` metric views in the shared SDK schema.

## Next
* Hand the build to a new Devin session (level 4, `max_repairs` 16, fresh evidence first, `files` scope in its CLI profile, an escalation channel, no Co-authored-by trailer).
* Commit this summary and `INDEX.md` before the first build run.
