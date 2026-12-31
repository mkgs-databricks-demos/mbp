# Session 60: Native BI Import as a Seed (B31)

## Scope
`bi_seed.py` reads native Power BI / Tableau import output from `bi_import_dirs` and writes `docs/context/bi_import/<source>.md` and `docs/context/bi_import/seed.yml`; the context-extraction skill and plan 03 ingest the seed instead of extracting BI files themselves. Mocked tests only.

## Context
* [REQUESTS B31](REQUESTS.md#b31-native-bi-import-as-a-wave-4-seed); D9 (seed only, no own BI extraction). The full change list is in REQUESTS; read it.
* The `bi_import_dirs` key exists (session 57). Artifact formats: B17 check from session 48 (`bi_import_sample_dir`); if "not checked", support the formats documented in `docs/research/aibi-dashboards.md` and mark the parser "from docs, not verified".
* B31's synthesis seed-review rules are in session 61's plan (same wave; it owns `ontology-mv-synthesis` and plan 05); its dashboard layout hints are session 62's.
* Contract: `ingest(dirs) -> Seed` with `metric_views`, `dimensions`, `measures`, `relationships`, each item carrying `source_object`; `write_seed(seed, out_dir)`.

## Tasks
1. New `bi_seed.py` with the contract; Volume and workspace paths like `supplemental_volume_dirs`.
2. `skills/ontology-context-extraction/SKILL.md`: replace own BI extraction with seed ingestion.
3. `templates/run/plans/03_supplemental_context.md`: read `bi_import_dirs`, write the seed files.
4. Tests with fixtures under `tests/fixtures/bi_import/` (one Power BI, one Tableau import output).

## Acceptance Criteria
- [ ] B31 acceptance criteria for ingestion pass as mocked tests; `pytest` and `lint` pass.

## Owned Paths
- `src/genie_ontology_modeled_knowledge_sdk/bi_seed.py`, `skills/ontology-context-extraction/**`, `templates/run/plans/03_supplemental_context.md`, `tests/test_bi_seed.py`, `tests/fixtures/bi_import/**`

## Dependencies
- Sessions 55 (B17 verdicts), 57 (`bi_import_dirs`), 58 (relationship file format for seed relationships).
