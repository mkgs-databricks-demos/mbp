# Session 03: Supplemental Context Extraction

## Scope
Extract business rules, KPI formulas, join criteria, filters and hierarchies from the owner's supplemental files for `bakehouse_retail_sales` into `docs/context/`, and ingest the native Power BI / Tableau import output from `bi_import_dirs` as a metric view synthesis seed in `docs/context/bi_import/`. This session runs in parallel with sessions 02 and 04.

## Context
* Skill: load `ontology-context-extraction` by its Unity Catalog id `<catalog>.<schema>.ontology_context_extraction` from `sdk_config.json` `skills` (B11: `readSkillFile("skills/<catalog>.<schema>.ontology_context_extraction/SKILL.md")`; setup's `check_prereqs` `skill_load` check proved that one id loads as the build identity), and follow its inventory, extraction, budget and no-inputs rules. If the id is not in this session's skill list, read `skills/ontology-context-extraction/SKILL.md` in the SDK checkout, and say in the summary which source you used.
* Inputs: `sdk_config.json` (`supplemental_volume_dirs`, `bi_import_dirs`, `dashboard_inputs`), `docs/inputs_report.md` (`## Supplemental inputs`). Volume and workspace files are read-only.
* BI files are never extracted here (B31, D9): the owner runs the native import (Genie Code "Import from Power BI / Tableau" or `/importBI`) and saves the output in a `bi_import_dirs` folder. `bi_seed.ingest_from_config(cfg, project_dir)` reads it and writes the seed; parser formats are from docs, not verified.
* Session 02 writes `docs/research/05_domain_subdomain_proposal.md` in parallel. If it is not there yet, tag findings `subdomain: unassigned`.
* Glossary candidates go to `docs/context/glossary_candidates/` (same front matter contract as `docs/semantics/`), never to `docs/semantics/`. The UC Pages session merges both.

## Tasks
1. Inventory every supplemental file into `docs/context/00_source_inventory.md`. With no inputs, write only that file with `## Status: no supplemental inputs provided`.
2. Extract business rules, KPI formulas, join criteria and dimensions/filters into `docs/context/*.md`, citing the source file for each item. BI files are listed as skipped, not parsed.
3. Write glossary candidates for terms that the files define.
4. BI import seed: run `bi_seed.ingest_from_config` (or `python -m genie_ontology_modeled_knowledge_sdk.bi_seed --project-dir .`). With `bi_import_dirs` it writes `docs/context/bi_import/seed.yml` and one `docs/context/bi_import/<source>.md` per folder. With `dashboard_inputs` but no import output it writes `docs/previews/bi_import.md`; copy the returned owner request (priority normal) into the status file `requests` and keep `status: "pass"`. Do not edit the seed by hand; session 05 reviews it.

## Acceptance Criteria
- [ ] `docs/context/00_source_inventory.md` exists.
- [ ] Every extracted item cites its `/Volumes/...` source.
- [ ] Unreadable paths are listed with their error. All paths unreadable means `status: "blocked"`.
- [ ] With `bi_import_dirs`: `docs/context/bi_import/seed.yml` exists, every candidate has a `source_object`, and nothing from the seed was registered or copied into `relationships/`.
- [ ] With `dashboard_inputs` and no import output: `docs/previews/bi_import.md` exists and the owner request is in `requests`.

## Owned Paths
- `docs/context/**` (includes `docs/context/bi_import/**`)
- `docs/previews/bi_import.md`

## Dependencies
- Session 01: `docs/inputs_report.md`.
