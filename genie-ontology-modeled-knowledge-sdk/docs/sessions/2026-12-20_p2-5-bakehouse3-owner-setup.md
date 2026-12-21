# 2026-12-20: P2-5 Bakehouse3 Owner Setup (Previews On)

## Goal
Owner steps for the second build-2 P2-5 customer-path child, `bakehouse3`: the same `samples.bakehouse` project as `bakehouse2` (kept as the previews-off baseline), with every preview on, SDK `0.2.3`, and the frozen benchmark version 6. Owner decisions (2026-12-20): branch from `main`, `enable_previews=apply` with `subagents_mode=suggest`, frozen v6 benchmark, Devin monitor at level 4 with an escalation-only level-5 shadow.

## Steps and evidence

| # | Step | Result |
|---|---|---|
| 1 | SDK | `0.2.3` released earlier the same day (see [SDK 0.2.3 Benchmark Run-Mode Patch](2026-12-20_sdk-0.2.3-run-mode.md)) |
| 2 | Discover domain | Reused `mkgs_bakehouse` (`domains/03bc5dd2-aefe-4081-acc3-570eb6e6c78b`) |
| 3 | Git folder | `/Workspace/Users/matthew.giglia@databricks.com/mbp-bakehouse3` (repo `159535215548363`), branch `genie-build-bakehouse3` from `main` `bd12c05` |
| 4-7 | Guided notebook | One-time job run `412137422888569` (task `537097069995507`), 0.7 min, widgets as `bakehouse2` except project `bakehouse3`, schema `bakehouse3_ontology`, suffix `-bakehouse3`, SDK `0.2.3`, previews `apply`. 51 files written, `validate_config` 0 errors, `check_access` 0 problems. Prerequisites: `mv_relationships` and `domain_creation` resolve to `suggest` until a probe enables them; `query_time_joins`, `wikis`, `pages_publish` pass `apply` |
| 8 | Benchmark | Frozen v6 copied from `bakehouse2` commit `c22a47b`: `group_a.yml`, `group_b.yml`, `cross_view.yml`, `followups.yml`, `v6_source_sql.json`, `splits.json` (one-time owner-approved `executeCode` copy). sha256 equal to source, source clean in Git; SDK loader: 147 items, version 6, `frozen_changes` `[]`, tuning 114 / holdout 33. Notes files (`*_notes.md`, `routing_notes.md`) not copied |
| 9 | Commit | `60378bd` (59 files: 53 scaffold + 6 benchmark), pushed; `ls-remote` matches |
| 10 | Instance deploy | Owner ran `scripts/deploy_instance.py --target dev --vars .../genie-build-waves-instances/bakehouse3.vars.json` (check-only, then deploy) from the mbp checkout on `mg-genie-ontology-build-2-plan`: first deploy, 5 resources created, pre- and post-deploy checks passed |
| 11 | Setup | Setup run `267290757975626` SUCCESS: setup sync up to date at `60378bd`, 3 framework skills published, 226 build and 3 smoke tasks patched, `monitor_grants` null (existing grants). Checked separately: build job 226 tasks, mkgs-devin `CAN_MANAGE_RUN`, `validate_manifest` 0 errors 0 warnings (18 waves, 25 sessions), UC monitor `SKILL.md` equal to the repo copy (31,069 bytes, sha256 `bfbe951c`, read with the Files API) |
| 12 | Grants audit | Job and UC grants equal `bakehouse2`. Gap fixed: mkgs-devin had no `CAN_READ` on the `mbp-bakehouse3` Git folder (`bakehouse2` had it); added |
| 13 | Devin | Session `devin-e8c9b954a2da4a4fba1a261236e1f0a1`: `bakehouse2` brief adapted (level 4, `max_repairs` 16, `files` scope, chat-only escalation, previews and v6 benchmark fixed, main and `bakehouse2` hands-off, level-5 shadow section unchanged). Start checks passed (push via `GH_TOKEN_MKGS`); build run `491469137478902` started 23:43 UTC |
| 14 | Gitignore | `customer-path/bakehouse3/.gitignore` (`.build-status/`, same bytes as `bakehouse2`) committed `e366738` in the wave 0 gap, pushed |

## Instance (genie-build-waves, `-bakehouse3`)

| Item | Value |
|---|---|
| Instance root | `/Workspace/Users/matthew.giglia@databricks.com/.bundle/genie-build-waves-bakehouse3/dev` (source-linked to the mbp checkout) |
| Build job | `570254609566374` |
| Smoke job | `289004565204154` |
| Setup job | `1070797414136978` |
| Vars file | `/Workspace/Users/matthew.giglia@databricks.com/genie-build-waves-instances/bakehouse3.vars.json` (outside the repo) |
| Target | `hls_fde_dev`, config schema `bakehouse3_ontology` (created by the metric views bundle in wave 3) |

## Problems and root causes
1. **Wave 0 gate failed on my stray file.** I created the `.gitignore` as an untracked file during wave 0 to shorten the gap work; the gate flags untracked files that no session claims, so wave 0 failed and later waves were excluded. Devin repaired from `w0_sync` (repair `811644010111887`, 1 of 16); wave 0 passed at 23:59 UTC. Lesson: never create files in a build Git folder while a run is active; create, commit and push all inside the gap.
2. **CLI inside executeCode.** The Databricks CLI refuses to run in `executeCode` (web terminal only) and prints the refusal on stdout, which first looked like a skill hash mismatch. Read UC skill files with the Files API instead.

## Findings (for the P2-5 report)
1. The SDK scaffold writes no `customer-path/<child>/.gitignore` for `.build-status/`; `bakehouse2` only got one during its build (commit `0826642`).
2. The instance setup does not grant the monitor `CAN_READ` on the child Git folder; every new child needs it by hand.
3. Sessions cannot load the API-published UC skills (disabled per user) and use workspace fallbacks, as in `bakehouse2`; session 03 also missed its SDK fallback (looked under the build root). Owner: no action this run; the next genie-build-waves release uses the Skills API.
4. Wave 0 previews (Devin report, `capabilities.json`): `query_time_joins`, `wikis`, `pages_publish` `apply`; `mv_relationships` `suggest` (DDL probe not run); `domain_creation` `suggest` (no probe); `subagents_mode` `suggest`. Whether the DDL probe runs decides the `mv_relationships` verdict.

## Decisions
* `bakehouse2` stays the previews-off baseline; main waves 2-18/2-19 wait for `bakehouse3`.
* Level-5 shadow = framework backlog item 32 block at each escalation, never acted on.
* Skill loading left as is for this run.

## Next
* Watch wave reports; check whether the DDL probe runs.
* At the end: preview verdict per feature, shadow table, then message main Devin with both roots (`bakehouse2` baseline, `bakehouse3` previews on).

## Files modified
* `mbp-bakehouse3`: `customer-path/bakehouse3/**` (scaffold, benchmark v6, `.gitignore`)
* This summary and `INDEX.md` (SDK repo, uncommitted)
