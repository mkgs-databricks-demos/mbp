# Session 48: Platform Checks Spike, Part A (B17)

## Scope
Answer the B17 platform questions that need no UI step, with evidence, in `docs/research/platform-pattern-checks.md` (new C-series checks), and deploy the scratch objects part B (session 55) needs. Deploys only the scratch bundle at `spikes/b17`.

## Context
* [REQUESTS B17](REQUESTS.md#b17-platform-checks-spike), [open items](REQUESTS.md#open-items-before-planning), D5, D9, D14, D16.
* Research docs (status "not yet verified"): `docs/research/aibi-dashboards.md`, `metric-view-joins-and-relationships.md`, `uc-wikis-and-pages.md`, `genie-sub-agents.md`. Same check format as the existing C1-C8.
* All scratch objects are named `scratch_b17_*` in the SDK schema (SDK bundle at `build_root`, `bundle summary -t dev`). Source data: `samples.tpch`.
* Workspace-specific values (ids, schema names) go only in the session summary, never in committed docs.
* `.local/build-2.json` (owner, gitignored) has `bi_import_sample_dir` (a folder with native Power BI / Tableau import output) or `bi_import_sample: "skipped"`.

## Tasks
1. Scratch metric views (DDL): two related metric views over `samples.tpch` (orders, lineitem). Check: add a relationship, `CREATE OR REPLACE VIEW`, read `INFORMATION_SCHEMA.TABLE_CONSTRAINTS` and `DESCRIBE TABLE EXTENDED ... AS JSON` (does it survive; what does the JSON show). Record the warehouse `current_version()`.
2. Wikis: GET the wiki of a scratch view; update (creates) a draft; `CREATE OR REPLACE` the view; GET again. Record the response when the feature is off or the object has no wiki (status code, error code), so B18 can tell feature-disabled from not-found.
3. Pages: list pages in `pages_domain_id` (read-only); record the response shape and the error for a missing `MANAGE PAGES` right if observable.
4. Scratch bundle `spikes/b17/` (bundle name `gos-b17-spike`, dev target, `mode: development`): one AI/BI dashboard over the two scratch metric views with SQL datasets using `MEASURE()`, one dashboard relationship, and `dataset_catalog` / `dataset_schema`; two Genie agents `scratch_b17_child` (one scratch metric view) and `scratch_b17_parent` (no tables). Deploy; record the deployed dashboard name (dev prefix), owner / run-as, publish state, permissions, whether the relationship and dataset substitution survived (export the dashboard JSON, read-only), and the grants the deploying user needed to run every dataset.
5. Agent data-source limit: create 51 trivial scratch metric views; render an agent file with 50 and one with 51 into `spikes/b17/.rendered/` and deploy the 50 one as `scratch_b17_limit` (record whether 50 is accepted for a bundle-created agent; attempt 51 once and record the error). Use `geniespace.validate_space` only as a local check.
6. BI import: if `bi_import_sample_dir` is set, list the artifact types and formats it contains (metric view definitions, `.lvdash.json`, relationships) and whether they are readable without the UI; else record "not checked (owner skipped)".
7. Write `docs/research/platform-pattern-checks.md` checks C9 onward (one per question: statement or API call, observed result, go / no-go / partial for the feature) and set each research doc's status line to "partly verified (B17 part A)". Update `docs/research/aibi-dashboards.md` local metric views status to GA (2026-08-20) (open item 3).
8. `spikes/b17/README.md`: what each scratch object is for, the owner step for part B (attach `scratch_b17_child` to `scratch_b17_parent` in the UI), and the owner cleanup (`bundle destroy -t dev` in `spikes/b17`, drop `scratch_b17_*` views) after session 55.

## Acceptance Criteria
- [ ] Gate check `spike_a`: every question in tasks 1-6 has a C-series entry with evidence and a go / no-go / partial, or "not checked" with the reason.
- [ ] The scratch bundle deployed in this run (`bundle summary`), and the session summary lists the scratch parent and child space ids for the owner.
- [ ] No committed file has a workspace host, space id, domain id or resolved dev schema name.

## Owned Paths / Assets
- `docs/research/**`, `spikes/b17/**`
- `bundle:spikes/b17 (target dev)`; `scratch_b17_*` metric views in the SDK schema; draft wiki on one scratch view

## Dependencies
- Session 46 (lint config).
