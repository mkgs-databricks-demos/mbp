# 2026-12-19: P2-5 Bakehouse2 Owner Setup (Child Build Run 1)

## Goal
Owner stop P2-5: run the customer path end to end on SDK `0.2.0` as a fresh child project (`bakehouse2`, `samples.bakehouse`), monitored by Devin. This session covers the owner steps up to a deployed, set-up child instance. Waves 2-18 and 2-19 stay blocked until the child build finishes and `.local/build-2.json` gets `customer_path_root`.

## State before starting
* No build-2 run active. Wave 2-17 passed on repair (integrator commit `b2622e8`); run `22979942582369` shows FAILED only because wave 2-18 is excluded.
* mbp folder on `mg-genie-ontology-build-2-plan` at `1e5b4c9` (contains main `bd12c05`, batch A, SDK 0.2.0).

## Problems and root causes
1. **No Discover domain for the child.** The owner owns three domains (`mkgs_underwriting`, `mkgs_insurance`, `mkgs_hc_finance`); none fits, and `mkgs_hc_finance` is where build-1 page titles collided. Creating `mkgs_bakehouse` failed twice: first `NOT_FOUND` (a domain needs an existing governed tag with the same key), then `RESOURCE_EXHAUSTED` (the account is at its 1000-domain limit).
2. **Earlier domain deletes failed.** A read-only audit review of 12 existing bakehouse domains (7 groups, 56 pages) found 13 `deleteDomain` attempts by non-creators, all HTTP 500. Root cause, found on the first delete: `Domain ... still has pages; delete them first or retry with force=true`.
3. **Git push from compute is blocked.** `git push` through the CLI runner was blocked by the safety filter; the push-only `commit_and_push` operation (through Databricks) works.

## Changes (owner-approved)
* Governed tag policy `mkgs_bakehouse` created (key-only, id `f80bbab0-87cd-43ae-84db-fe2476f5602f`).
* Domain `bakehouse` (`b0589253-c12e-4204-a227-643f788baef2`, "Playrix Games", created by sanjay.ashok 2026-10-04, no owners, one page, no tagged assets, last non-sweep read 2026-12-10) and its page "D7 ROAS" (`c18bc821-9f15-4a41-b6bb-dc1aab789857`, page owner id `3002211001935757`) deleted, after a JSON backup to `hls_fde_dev.dev_matthew_giglia_ontology_sdk.tmp_deleted_domain_backup`. The creator has not been told yet.
* Domain `[mkgs] Bakehouse` created: `domains/03bc5dd2-aefe-4081-acc3-570eb6e6c78b`, tag `mkgs_bakehouse`, owner = project owner. This is the child's `pages_domain_id`.
* Child Git folder `mbp-bakehouse2` (repo id `159535215544795`) on `genie-build-bakehouse2` (from `main` `bd12c05`).
* Guided notebook: one-time job run `986872914040354`, all widgets explicit, `sdk_root` = mbp SDK checkout, previews all `off`. 51 files; 0 config errors, 0 access problems.
* Child scaffold commit `e5009d0` (53 files) pushed.
* Instance `-bakehouse2` deployed by the owner from the web terminal: build `666197277893038`, smoke `946549156962612`, setup `361058231455570`. Setup run `9679037320428` SUCCESS; `validate_manifest` 0 errors, 0 warnings (18 waves, 25 sessions).
* Details per step: the child's `docs/sessions/2026-12-19_owner-setup-run-1.md`.

## Decisions (owner)
* Project name `bakehouse2`, target schema `bakehouse2_ontology`, own Discover domain, fresh Git folder (build 1's `bakehouse` resources left alone).
* Run 1 with every preview `off`; run 2 with previews on. Devin monitors the child in a new session.
* Free domain capacity by deleting the least-used bakehouse domain (owner instruction), after a backup.

## Findings for the P2-5 verdict
1. `setup_project.DEFAULT_SKILL_IDS` omits `ontology_dashboard`: the `skills` prerequisite checks six of the seven skills.
2. The `sdk_wheel` prerequisite reads the `.internal` wheel, not `releases/0.2.0/`.
3. The guided notebook runs cleanly as a one-time job run with `base_parameters`; the SDK checkout stays clean (no `pyproject.toml` or `uv.lock` edits from that run).
4. Child session 05 creates and drops scratch metric views in the shared SDK schema.
5. Domain deletes need `force=true` or pages removed first; `deleteDomain` returns 500 instead of the 400 message in some callers' logs.

## Open items
* mbp checkout: `genie-ontology-modeled-knowledge-sdk/uv.lock` shows modified after 08:20 UTC (probably the Start Session notebook on new serverless compute). Not committed; decide keep or discard.
* Scratch tables to drop: `tmp_bakehouse_domain_audit`, `tmp_bakehouse_tag_audit`, `tmp_bakehouse_page_audit` (keep `tmp_deleted_domain_backup`).
* `.local/build-2.json`: correct `subagent_probe` (preview is available) and set `customer_path_root` after the child build.
* Tell sanjay.ashok about the deleted domain.
* Next: new Devin session brief for the child build, then the child run.

## Files modified
* This file and `docs/sessions/INDEX.md`; `PROJECT_MEMORY.md` (Status bullet).
* Child repo (uncommitted): `customer-path/bakehouse2/docs/sessions/2026-12-19_owner-setup-run-1.md`, `docs/sessions/INDEX.md`, `PROJECT_MEMORY.md`.
