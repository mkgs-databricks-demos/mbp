# Session 60 (wave 2-6): Native BI Import as a Seed (B31)

Build run `605072441871957`, branch `mg-genie-ontology-build-2-plan` (verified through the repos API, clean tree at start), mode `edit` (allow_execute). Plan: [build-2/60](../plans/build-2/60_bi_import_seed.md). Status: pass. No Git commands, no deploy, no DDL, no API calls; the only execution was local Python in a `/tmp/gos-60` copy.

## Problem

`dashboard_inputs` (Power BI / Tableau files) were handled by the context stage's own extraction (`ontology-context-extraction` "Dashboard export hints"), which would compete with the native Databricks import and produce two metric views for one KPI (D9: use the native import as a seed only).

## Changes

1. **New `src/genie_ontology_modeled_knowledge_sdk/bi_seed.py`** with the plan contract `ingest(dirs) -> Seed` (`metric_views`, `dimensions`, `measures`, `relationships`, plus `dashboards` layout hints and `sources`; every item carries `source` and `source_object` = `<source>:<file>#<object>`) and `write_seed(seed, out_dir)` (`seed.yml` with a SEED header and `label: seed`, plus one `<source>.md` per import dir). Also `load_seed` (for sessions 61 / 62), `resolve_dir` (`/Volumes/...`, `dbfs:/Volumes/...`, `/Workspace/...`, `/Users|/Shared|/Repos/...` get `/Workspace`, project-relative), `relationship_candidates(seed, rename=, subdomain_of=)` (relationship-file entries for `relationships.merge_candidates`, translated ones only), `needs_import_instructions` / `write_import_instructions` (`docs/previews/bi_import.md` + normal-priority owner request), `ingest_from_config(cfg, project_dir)` (run kit entry point; status `no_inputs | seeded | empty | import_needed | blocked`) and a CLI (`python -m genie_ontology_modeled_knowledge_sdk.bi_seed`).
2. **Parsed formats (from docs, not verified):** metric view YAML (`.yml` / `.yaml`, also `.json` with metric view keys), metric view DDL (`CREATE ... VIEW ... WITH METRICS LANGUAGE YAML AS $$...$$`) and UC relationship DDL (`ALTER VIEW ... ADD CONSTRAINT ... RELATIONSHIP TO ... ON | USING`) in `.sql`, AI/BI dashboard exports (`.lvdash.json` or `.json` with `datasets` / `pages`): datasets (metric view from `FROM` or `asset_name`, alias -> field map from the SELECT list), `relationshipGraphs` (single-equality joins translated to metric view level `on`, reversed sides normalised, everything else `needs_review`), `measureExpressions` (cross-dataset measures, `metric_view: null`) and widget layout (page, type, title, datasets, fields, position). Original BI files are listed as skipped (D9), never parsed.
3. **`skills/ontology-context-extraction/SKILL.md`:** description and intro now say BI files are not extracted; inputs add `bi_import_dirs`; the "Dashboard export hints" section (Tableau XML / Power BI JSON / TMDL / DAX translation) is replaced by "BI import seed (B31, D9)" (run `bi_seed`, outputs, seed rules, status values, missing-import path); BI file types are `skipped: BI file, use the native import (B31)`; checklist updated; may write `docs/previews/bi_import.md`.
4. **`templates/run/plans/03_supplemental_context.md`:** reads `bi_import_dirs`, task 4 runs `bi_seed`, acceptance items for the seed and the missing-import preview, owned paths add `docs/previews/bi_import.md`.
5. **Tests:** `tests/test_bi_seed.py` (37 tests) with fixtures `tests/fixtures/bi_import/pbi_sales/` (metric view YAML in a subfolder, metric view + relationship DDL, dashboard JSON with a relationship graph and cross-dataset measure, placeholder `.pbit`) and `tests/fixtures/bi_import/tableau_supply/` (metric view YAML with filter, dashboard JSON with a reversed-equality and a non-equality relationship, a text widget, placeholder `.twb`, a `.txt`).

## B31 ingestion acceptance (mocked tests)

| Criterion | Test |
|---|---|
| Fixture import output (metric view definition + dashboard with relationships) gives `seed.yml` with every candidate traced to its BI object | `test_every_candidate_is_traced_to_its_bi_object`, `test_seed_yml_labels_everything_as_seed` |
| Seed relationships appear only through `relationships/<domain>.yml` (merge_candidates validation) | `test_relationship_candidates_merge_only_through_relationships_file`, `test_needs_review_relationships_are_never_candidates` |
| `dashboard_inputs` set, no import output: `docs/previews/bi_import.md` + owner request, build passes | `test_dashboard_inputs_without_import_output_writes_preview_and_owner_request`, `test_empty_import_dir_with_dashboard_inputs` |
| Context stage no longer runs its own BI-file extraction (skill test) | `test_context_stage_no_longer_extracts_bi_files_itself`, `test_plan_03_reads_bi_import_dirs` |

The `seed_review.md` criterion (every candidate accepted / modified / rejected) belongs to session 61 (synthesis seed review rules).

## Decisions

* Fixture dashboards are `.json`, not `.lvdash.json`: a `.lvdash.json` in a Git folder becomes a dashboard object (B17 C17). The `.lvdash.json` suffix is covered by a `tmp_path` test.
* Seed relationship names are snake_case identifiers (`Orders by Customer` -> `orders_by_customer`); `relationship_candidates` rewrites import view names to SDK names through `rename`, so synthesis decides the mapping. Without it `merge_candidates` rejects them ("not a metric view of the domain"), which is tested.
* `seed.yml` dumps the `on` key quoted (`'on':`); `load_seed` also accepts a bare `on:` (YAML 1.1 boolean key).
* No console script: `pyproject.toml` is owned by session 61 in this wave (CLI is `python -m`).

## Checks (from `/tmp/gos-60`, a copy of build_root)

| Check | Result |
|---|---|
| `pytest` full suite (`databricks-sdk>=0.171`) | pass: 737 passed, 3 skipped |
| `pytest tests/test_bi_seed.py tests/test_skills.py tests/test_run_kit.py` after the last SKILL.md edit | pass: 80 passed, 2 skipped |
| `ruff check .` | pass |
| `ruff format --check .` | pass (104 files) |
| `mypy src` | pass (16 files) |
| `skill_limit_errors(skills/ontology-context-extraction)` | pass (none) |
| CLI on both fixtures: status `seeded`, 3 metric views, 6 dimensions, 5 measures, 4 relationships (3 translated, 1 needs_review), 2 dashboards; output read back by eye | pass |

Not checked: real native import output (B17 BI import check skipped by the owner), so the parser is marked "from docs, not verified" in the module, the seed and the skill.

## Files modified

* New: `src/genie_ontology_modeled_knowledge_sdk/bi_seed.py`, `tests/test_bi_seed.py`, `tests/fixtures/bi_import/pbi_sales/{Sales.pbit, customers.sql, metric_views/sales_orders.yml, sales_overview.json}`, `tests/fixtures/bi_import/tableau_supply/{Supply.twb, notes.txt, shipments.yaml, supply_dashboard.json}`
* Edited: `skills/ontology-context-extraction/SKILL.md`, `templates/run/plans/03_supplemental_context.md`

## Requests

* **71 (wave 2-11, owns `templates/run/waves.json`):** add `docs/previews/bi_import.md` to run kit session 03 `owned_paths` (plan 03 now writes it on the missing-import path).
* **61 (same wave):** seed review reads `bi_seed.load_seed("docs/context/bi_import/seed.yml")`; relationships via `bi_seed.relationship_candidates(seed, rename=..., subdomain_of=...)` then `relationships.merge_candidates`; `needs_review` relationships and every metric view candidate need a `seed_review.md` row.
* **62 (wave 2-7):** layout hints are `seed.dashboards[].widgets` (page, widget_type, title, datasets, fields, position) and `datasets[].metric_view`; regenerate every dataset over SDK metric views.
* **Owner:** run one real native import (`bi_import_sample_dir` in `.local/build-2.json`) so a later session can verify the parser and drop "not verified"; optional console script `gos-bi-seed` for whoever owns `pyproject.toml` next (62 or 80).
