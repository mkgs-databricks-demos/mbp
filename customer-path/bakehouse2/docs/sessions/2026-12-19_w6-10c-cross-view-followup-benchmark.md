# 2026-12-19 · Wave 6 · Session 10c: cross-view, follow-up and routing benchmark

Run: job 666197277893038, run 557758343291315, task w6_session, branch genie-build-bakehouse2 (head c8934449). Mode: edit. Status: pass.

## Skill sources
* The UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` did not load for the build identity, so I followed the workspace fallback `/Workspace/Users/matthew.giglia@databricks.com/mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md`.
* The UC skill `ontology_tuning` did not load either. I read `mbp-bakehouse2/genie-ontology-modeled-knowledge-sdk/skills/ontology-tuning/SKILL.md` instead, and took the benchmark schema from the SDK 0.2.1 `benchmark` module docstring.
* Owner request recorded: make the UC skills loadable by the build identity.

## What was done
* `docs/tuning/benchmark/cross_view.yml` has 54 `type:cross_view` questions (`x-001`..`x-054`) over two or three metric views. They join on Franchise ID, Franchise Country or the shared date grains, and every measure and dimension is tagged with its qualified name.
* `docs/tuning/benchmark/followups.yml` has 8 follow-up chains (`x-c01`..`x-c08`) with 24 turns in total, two chains per stakeholder theme: network_sales, store_performance, supplier_coverage and customer_reach. The themes come from `docs/research/01_domain_overview.md` because there is no personas.md.
* No routing.yml was written, because no router is planned (there is no `docs/previews/subagents.md`). `routing_notes.md` records why.
* Notes files list the statement state of every question and turn.

## Checks
* All 78 expected SQL statements (54 questions and 24 turns) ran read-only on warehouse 24087b85239cacac against `hls_fde_dev.dev_matthew_giglia_bakehouse2_ontology` and finished SUCCEEDED. They were re-run from the files as written.
* The files on disk were parsed back and compared field by field with the tested definitions: no differences.
* SDK 0.2.1 `benchmark coverage` on the whole folder exited 0 with `coverage: ok`: 134 questions, 54 cross-view (40.3%, minimum 25%), at least 48 per view, all types used. The 8 chains are counted outside the totals.

## Decisions and assumptions
* Only additive measures are re-aggregated across franchises. Ratios are recomputed from their additive parts.
* No `tile:` tags here. The counter tiles are single-view KPIs, and group_b.yml tags two of them. Whether the customer_activity tile is tagged is up to the group sessions.
* The data covers one month (2024-05), so month, quarter and year questions return one row.

## Files changed
* docs/tuning/benchmark/cross_view.yml, cross_view_notes.md, followups.yml, followups_notes.md, routing_notes.md
* .build-status/557758343291315/10c.json
