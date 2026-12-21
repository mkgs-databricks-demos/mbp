# 2026-12-21 w6 session 10b: benchmark group B

Run 392865100863850, wave 6, mode edit, branch genie-build-bakehouse3 (head ada8442e, checked through the Repos API).

Skill source: the UC skills genie_build_session_runner and ontology_tuning did not load. The workspace fallback runner SKILL.md and the SDK-checkout ontology-tuning SKILL.md were used instead.

## Problem
The inherited group_b.yml (benchmark_version 6, bakehouse2 owner decision) had 57 questions. Its measure and dimension tags used bakehouse2 names (for example `Gross Sales Revenue` and `Store Count`). benchmark.coverage reported 40+ unknown measure tags, 20 sales-view measures never asked, and 11 dimensions never asked.

## Changes
* group_b.yml: renamed tags to bakehouse3 metric view names. Question text and SQL were not touched, and frozen_changes returns []. Added b-058..b-073 (version 7, tokenized MEASURE() SQL) for the time-window measures and the dimensions that had no questions. Header updated.
* group_b_notes.md: new file. Lists all 73 ids as SUCCEEDED, gives the coverage result, and has the skill-source note.

## Validation
* 73/73 expected_sql SUCCEEDED, run read-only on warehouse 24087b85239cacac against hls_fde_dev.dev_matthew_giglia_bakehouse3_ontology.
* Coverage: sales view 49 questions, supplier coverage view 24 questions. Every measure and dimension is tagged, and both KPI tiles have tile: tags.
* Remaining coverage problems apply to the whole benchmark: fewer than 100 total questions and a 0% cross-view share. Other wave 6 files cover these.

## Decisions
* New questions use benchmark_version 7 so that frozen_changes stays empty. The build owner should confirm this version bump in benchmark review.
* Per-customer measures and the sales-view supplier size and has-record dimensions do not exist. They are recorded as tuning signals, not as view edits (out of scope).

## Files modified
* docs/tuning/benchmark/group_b.yml
* docs/tuning/benchmark/group_b_notes.md
