# Session 61: Registration Dry Run in a Scratch Schema, Seed Review Rules (B35, B31)

## Scope
A dry-run helper and console script that registers each rendered metric view under a scratch name in the SDK schema, records pass / error and always drops what it created; the synthesis skill runs it before hand-over and reviews the BI seed; run it once on TPC-H.

## Context
* [REQUESTS B35](REQUESTS.md#b35-registration-dry-run-in-a-scratch-schema); [B31](REQUESTS.md#b31-native-bi-import-as-a-wave-4-seed) item 2 (seed candidates go through the SDK's synthesis rules; read REQUESTS for the full rule list).
* Naming: `scratch_<project>_<view>_<short hash>`; `try` / `finally` drop, plus a sweep of `scratch_<project>_*` older than a day. Also drop leftover build-1 `scratch_*` views in the SDK schema (list them first; drop only names matching `scratch_` that no B17 session created in this run: skip `scratch_b17_*`).
* SDK schema: `bundle summary -t dev` at `build_root`.

## Tasks
1. New `src/genie_ontology_modeled_knowledge_sdk/dry_run.py`: `dry_run(metric_view_dir, catalog, schema, project, ws) -> list[Result]`, `sweep(...)`; console script `gos-mv-dry-run` in `pyproject.toml`.
2. `skills/ontology-mv-synthesis/SKILL.md`: run the dry run and fix errors before hand-over; B31 seed review rules.
3. `templates/run/plans/05_metric_view_synthesis.md`: the dry-run report path `docs/registration/dry_run.md`.
4. Run on the 7 TPC-H metric views; write `examples/tpch/docs/registration/dry_run.md` (no schema names).
5. Tests with a fake statement client: create and drop pairs, drop on error, sweep by age.

## Acceptance Criteria
- [ ] Gate check `dry_run_tpch`: all 7 pass, and `information_schema.tables` in the SDK schema has no `scratch_tpch_*` view after the session.
- [ ] `pytest` and `lint` pass.

## Owned Paths / Assets
- `src/genie_ontology_modeled_knowledge_sdk/dry_run.py`, `pyproject.toml`, `skills/ontology-mv-synthesis/**`, `templates/run/plans/05_metric_view_synthesis.md`, `tests/test_dry_run.py`, `examples/tpch/docs/registration/dry_run.md`
- `scratch_tpch_*` and leftover build-1 `scratch_*` views in the SDK schema (target dev)

## Dependencies
- Sessions 57, 58.
