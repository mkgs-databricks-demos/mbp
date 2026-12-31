---
name: ontology-mv-synthesis
description: Genie Ontology Modeled Knowledge SDK metric view synthesis stage. Writes tokenized metric view YAML under a run project's ontology-metric-views/metric_views/ plus the forEach manifest.json, from the project's docs/research, docs/context and docs/data_profiles. Load only inside an SDK run project (sdk_config.json present) or when a build-waves plan names this stage; for general metric view work use the platform metric-views skill.
---

# Ontology Metric View Synthesis

Turn the discovery outputs of a Genie Ontology run into metric view YAML files under the metric-views bundle, then validate them and write `manifest.json`. You write files only; registration (`CREATE OR REPLACE VIEW ... WITH METRICS LANGUAGE YAML`) is a later stage run by the bundle's forEach job.

For YAML syntax (keys, joins, `rely`, window measures, level of detail, materialization, semantic metadata) load the platform `metric-views` skill and its `joins-correctness.md`, `level-of-detail.md`, `materialization.md` and `semantic-metadata.md`. This skill does not restate the spec; it adds the SDK rules on top: parameter tokens, `# verified:` joins, `# subdomain:` comments, the manifest, materialization ranking, and MV-first (semantics live in the metric view, not in agent instructions). **Precedence:** when both load, the platform skill wins on syntax and this skill wins on SDK rules. Worked SDK patterns, several verified on the platform: [references/yaml-patterns.md](references/yaml-patterns.md).

## Unattended-session rules

* No Git commands, no file deletion, read-only SQL only (no DDL; registration is not your job). The one exception is the scratch dry run in section 6, and only with an `Owner authorizations` line for `sql.ddl` on `scratch_<project>_*` views in the SDK schema.
* Write only under `ontology-metric-views/metric_views/` in the run project (or the paths your session owns).
* Never put a literal catalog or schema in `source:` or `joins[].source`; never put workspace-specific values (hosts, user names, warehouse ids) in YAML.

## 1. Read the inputs

All paths are relative to the run project root (the layout `scaffold_project` creates).

| Input | Use it for |
|---|---|
| `sdk_config.json` | `domain_name`, source tables, `max_metric_views_per_agent` |
| `docs/research/*.md` (KPI definitions, domain/subdomain proposal) | which KPIs exist, the subdomain of each, industry-standard measure formulas |
| `docs/research/02_kpi_definitions.md` **persona slice list** (and persona questions) | the time grains, geography and party dimensions each persona slices each KPI by (section 2b) |
| `docs/semantics/*.md` (glossary: front matter `term`, `synonyms`, `domain`, `subdomain`, `related_terms`, `sources`) | `synonyms`, `display_name`, measure/dimension `comment` text |
| `docs/context/*.md` (business rules, KPI formulas, join criteria) | `filter`, filtered measures, business-logic comments |
| `docs/data_profiles/<table>.md` | grain, data types, categorical vs continuous columns, row counts, `format` |
| `docs/data_profiles/data_model_summary.md` | the join table (`left`, `right`, `keys`, `verified_cardinality`, `orphan_rate`, `query_used`) and materialization signals |

If an input is missing, say so in your session summary and continue with what exists. Never invent a join, a cardinality or a KPI formula that the inputs do not support.

## 2. Plan the metric views

* **One metric view per business process and grain.** A business process is an event the business measures (order placed, line shipped, inventory held). Its grain is the fact table row (one row per order, per line item, per part-supplier). Measures at different grains go in different metric views; never mix an order-grain fact and a line-item-grain fact in one `source`.
* **Single-grain rule (B19).** Keep each view at one grain with many-to-one star or snowflake YAML joins. Use `cardinality: one_to_many` only when one view must blend independent facts; such a view cannot take part in query-time joins, so every relationship that touches it sets `query_time_join: false` (the relationship validator refuses it otherwise). Relate views at different grains with the relationship file (section 5b), not with a mega-view.
* Map each KPI from research to exactly one metric view (the one whose grain it aggregates). Record the KPI -> metric view mapping in your summary.
* Name files and views `mv_<domain>_<process>` (snake_case). The file stem is the view name.
* File layout, one folder per domain: `ontology-metric-views/metric_views/<domain>/<view_name>.yml`. Record each view's subdomain (from the research domain/subdomain proposal) the way `manifest.build_manifest` reads it: check `help(manifest.build_manifest)`; if it documents nothing else, use a leading YAML comment `# subdomain: <name>`. Agent curation splits agents by this value.

## 2b. Dimension coverage check (B37)

Benchmarks written from the metric views cannot find a dimension the views lack; the build-1 report simulation failed mostly on such gaps (no order year on fulfillment, no supplier region on profit, no customer on revenue). Check coverage against the **report and question themes** before writing YAML, and again before hand-over:

1. From the persona slice list in `02_kpi_definitions.md` (written by `ontology-domain-research`) and the persona questions, list for every KPI the slices a persona asks for: **time grain** (day, month, quarter, year, and which date: order, ship, receipt), **geography** (nation, region; customer side and supplier side are different dimensions) and **party** (customer, supplier, part, or the business's own parties).
2. For each KPI's metric view, every listed slice is a dimension of that view (reachable through a verified join), **or** you record a reason it is not: the join is not verified, it would break the single grain, or the slice belongs to another view (name it).
3. Put the coverage table in the session summary: `KPI | metric view | slice | dimension or reason`. Every slice from the persona list appears once. A missing slice with no reason is a defect; fix the YAML.

No persona slice list: derive the slices from the persona questions and research, and say so in the summary.

## 3. Write each YAML

Apply these rules (the validator rule that enforces each one is in brackets):

1. **Version and required keys** `version: 1.1`, `source`, a view-level `comment`, and dimensions/measures. [MV001]
2. **Parameter tokens, not literals.** `source: ${source_catalog}.${source_schema}.<table>` and the same for every `joins[].source`. Use only `${source_catalog}`, `${source_schema}`, `${target_catalog}`, `${target_schema}`; they are substituted at registration time by `mv_yaml.substitute`. [MV004]
3. **Explicit fields.** One `expr` entry per exposed column, each with a business-friendly `name` (`Order Date`, `Revenue`), unique across dimensions and measures. The SDK forbids wildcards even where the platform allows them, because the metadata must be per column. [MV002, MV003]
4. **Nested joins** (snowflake dimensions) are referenced by the full join path from `source` (`orders.customer.customer_nation.n_name`); role-name a dimension table joined twice (`customer_nation`, `supplier_nation`). See the verified pattern in `yaml-patterns.md`.
5. **Joins only with verified cardinality.** Add a join only when `data_model_summary.md` has a row for it. Copy its `verified_cardinality`:
   * `many_to_one` / `one_to_one`: `cardinality: many_to_one` and `rely: { at_most_one_match: true }`, with a comment line `# verified: <left> -> <right> on <keys>, orphan_rate <x>` directly above the join. [MV005]
   * **`rely` guard:** `rely.at_most_one_match` is never checked at runtime; a fan-out join with it returns wrong measures. Emit it only when the EDA proved the right-hand key unique with an exact (not approximate, not sampled) grain query: `max_right_rows_per_key = 1` in `data_model_summary.md`, or the key listed as a relationship candidate key there. Otherwise keep `cardinality: many_to_one` without `rely` and say why in the summary.
   * `many_to_many` or no row: no `rely` block. Prefer leaving the join out and modelling the other table as its own metric view.
   * Every join has `on` or `using`. [MV005]
6. **Semantic metadata from the SDK inputs** (rules for when and how: platform `semantic-metadata.md`): `synonyms` from glossary `synonyms` and research terminology; a `comment` on every measure with business meaning, units and exclusions from `docs/context/` [MV006]; `format` from the EDA data types. Every ratio's comment states its unit ("fraction 0-1"), because `format: percentage` is display-only and the query still returns 0-1 (build-0 obs 30).
7. **Business rules** from `docs/context/` go into the YAML (`filter` for all measures, `FILTER (WHERE ...)` for one), never into agent instructions.
8. **Share-of-total KPIs** use the verified window-measure denominator pattern in `yaml-patterns.md`; never divide by a second plain measure (it is 1.0 at every grain).
9. **Two candidate formulas for one KPI** (header vs line basis, ship vs receipt date): one measure per basis, each named for its basis (`Average Order Value (Header)`, `Average Order Value (Line Revenue)`), and an owner decision note in the session summary listing both formulas and their sources. Never pick one silently.
10. **Name the basis of every ambiguous measure (B37).** A measure is basis-ambiguous when its KPI can be computed on more than one basis (quantity vs lines vs value, header vs line, ship vs receipt date). Name the basis in the measure name (`Return Rate (Quantity)`, `Return Rate (Lines)`), state it as the first words of the `comment` ("Quantity basis: ..."), and say which basis is the KPI's default (from the glossary) so a follow-up question keeps it. For a view that is already registered and referenced by a frozen benchmark or agent example SQL, do not rename the measure: set `display_name` to the basis name, put the basis in the comment and synonyms, and record the rename as an owner decision in the summary.
11. **Label date-truncated quarters and months (B37).** Next to every `DATE_TRUNC('QUARTER', <col>)` dimension add a `yyyy-Qn` label dimension (`<X> Quarter Label`: `CONCAT(CAST(YEAR(<col>) AS STRING), '-Q', CAST(QUARTER(<col>) AS STRING))`), and next to every `DATE_TRUNC('MONTH', <col>)` a `yyyy-MM` label (`<X> Month Label`: `DATE_FORMAT(<col>, 'yyyy-MM')`). Keep the truncated date (joins, sorting, date filters use it) and say in its comment that the label is for display. Without a label Genie shows a quarter as a timestamp. [MV008 warns on an unlabeled quarter]

## 4. Materialization blocks

A view is a **candidate** when the EDA evidence meets at least one threshold:

| Signal (from `data_model_summary.md` / table profiles) | Threshold |
|---|---|
| Source fact row count | >= 10,000,000 rows |
| Joins in the metric view | >= 3 joins (including nested) |
| KPI frequency | the view backs a KPI that research or context marks as a headline / dashboard KPI |

If the profiles state different thresholds, use theirs and say so in the summary.

In a star schema almost every view meets a threshold, so **rank and cap** (build-0 obs 18):

1. Score each candidate as `joins x source rows` (joins including nested; rows from the fact table profile). Headline-KPI views break ties upward.
2. Add blocks to **at most 3 views per domain**, highest score first. A fourth or later block needs a one-line justification in the summary (for example a measured slow query).
3. Record the ranking table (view, joins, rows, score, materialized yes/no) in the summary.

The block (syntax: platform `materialization.md`) has these SDK rules:

* `mode: relaxed`, a `schedule` (default `every 6 hours`), and one `type: aggregated` entry per common grouping.
* `refresh_policy: auto` and `cluster_by: { auto: true }` on every entry. [MV007]
* `dimensions`: **only categorical grouping dimensions** (low-cardinality strings, month/quarter buckets), each defined in the view. [MV007]
* The `${...}` registration tokens are not a `parameters:` block, so they do not block materialization.

## 5. Validate and write the manifest

From the metric-views bundle root, with the `genie_ontology_modeled_knowledge_sdk` package installed (the SDK wheel; `python -m genie_ontology_modeled_knowledge_sdk.mv_yaml` is the same command):

```bash
gos-validate-mv validate metric_views/
```

It prints findings and exits 1 on any error. Fix every error and re-run until it exits 0. Fix warnings unless the summary explains why one is acceptable (for example MV005 on a join you could not verify, which should not be there). MV008 (quarter without a `yyyy-Qn` label) is always fixed, never accepted.

Then write the forEach input with the `manifest` module:

```python
from genie_ontology_modeled_knowledge_sdk import manifest

entries = manifest.build_manifest("metric_views")  # [{name, yaml_path, domain, subdomain}], sorted by name
assert not manifest.validate_manifest_json(entries)  # unique names, files exist
manifest.write_manifest(...)  # check the signature with help(manifest.write_manifest)
```

`manifest.json` goes where the metric-views bundle template expects it (its README; by default `ontology-metric-views/metric_views/manifest.json`). `yaml_path` is relative to the bundle root.

Static dry check: `mv_yaml.render_ddl(text, fq_name, params)` with the dev values must leave no `${` in the DDL.

## 5b. Write the relationship file

One file per domain, `ontology-metric-views/relationships/<domain>.yml`, is the single source of truth for relationships between the domain's metric views (D2, D3): the UC metric view relationships (`relationships.render_sql`, applied by the registration job's relationships task) and the dashboard relationship model (`relationships.render_dashboard_model`) are both rendered from it. Never write either rendered output by hand. Format and rules: `help(genie_ontology_modeled_knowledge_sdk.relationships)`.

1. Start from the **relationship candidates** in `data_model_summary.md` (deep EDA). A relationship joins two metric views on their **fields** (dimension names, backtick-quoted, qualified by view name: `mv_a.`Order Year` = mv_b.`Order Year``), never on measures, aggregates, windows or non-deterministic functions; `on` is at most 1,024 characters, or use `using: [Field]` (1-20 fields present in both views).
2. Cover every useful relationship of the domain, **within and across subdomains**; each entry records `from_subdomain` and `to_subdomain` (they must match `manifest.json`).
3. **Cardinality is at the views' row grain:** `many_to_one` only when the target view exposes a field that is a key proven unique at its grain (same evidence as the `rely` guard). Views related through a conformed dimension (year, region, part type) are `many_to_many`. Do not claim `many_to_one` to please a renderer; the dashboard renderer maps `many_to_many` to many-to-one toward a dataset grouped exactly by the join field.
4. Names are SQL identifiers, unique in the schema, explicit (`<from>_to_<to>_by_<field>`); `source: eda` (or `bi_import` for candidates accepted from a native BI import seed through `relationships.merge_candidates`, which applies the same validation); `evidence` and `orphan_rate` from the EDA row.
5. Validate (exits 1 on any error):

```bash
python -m genie_ontology_modeled_knowledge_sdk.relationships validate relationships/<domain>.yml --metric-views metric_views
```

No relationship is useful: write the file with `relationships: []` and say why in the summary.

## 5c. Review the BI import seed (B31)

When `docs/context/bi_import/seed.yml` exists (written by the context stage from a native Power BI / Tableau import), treat every candidate as a **recommendation**, never as a definition to register:

1. Each candidate metric view, dimension and measure goes through the SDK's own rules: single grain per view, `gos-validate-mv` rules MV001-MV008, the `rely` guard (exact EDA uniqueness proof), the four parameter tokens only, and no literal catalog, schema or workspace value.
2. Merge it into SDK metric view YAML (accepted or modified) or reject it with a reason. A seed metric view is never registered as-is and never copied under its imported name without passing these rules.
3. Candidate relationships go only into `relationships/<domain>.yml`, through `relationships.merge_candidates(rs, candidates, metric_views, source="bi_import")` (same validation as section 5b). Never write seed relationships anywhere else.
4. Write `docs/context/bi_import/seed_review.md`: one row per candidate with its source BI object, the decision (`accepted | modified | rejected`), the target SDK view or relationship, and the reason. Every candidate in `seed.yml` appears exactly once. Label seed-derived content as seed in your summary.

No `seed.yml`: skip this section and say so in the summary.

## 6. Registration dry run (before hand-over)

The validator is static: nested join paths, `FILTER` references, window measures and materialization are first checked by the platform at registration (build-0 obs 20). `EXPLAIN` of the rendered DDL is **not** a dry run: it returns a plan for broken definitions too (see `yaml-patterns.md`, "Errors only registration catches").

When your session is authorized for `sql.ddl` on `scratch_<project>_*` views in the SDK schema (an `Owner authorizations` line naming it; never assume it), run the SDK dry run after section 5 and before hand-over:

```bash
gos-mv-dry-run run metric_views --catalog <sdk_catalog> --schema <sdk_schema> --project <project> \
  --warehouse-id <warehouse_id> --param source_catalog=<dev source catalog> --param source_schema=<dev source schema> \
  --report ../docs/registration/dry_run.md
```

(Python: `dry_run.dry_run(metric_view_dir, catalog, schema, project, ws, params=..., warehouse_id=...)` and `dry_run.write_report(...)`.) The SDK schema comes from `bundle summary` of the SDK bundle. For each YAML it registers `scratch_<project>_<view>_<hash6>`, queries one dimension and every measure with `MEASURE()` and `LIMIT 1`, and drops the view in `finally`, also after an error; then it sweeps `scratch_<project>_*` views older than a day. Materialization blocks are removed for the dry run by default (they create a pipeline that `DROP VIEW` leaves behind); MV007 checks them statically.

1. Fix the YAML for every `error` row, then re-run until every view is `pass`. Fix the cause; never delete a view or measure to pass.
2. Keep `docs/registration/dry_run.md` (the report has no catalog or schema names). The wave gate fails on an unresolved error.
3. Never register under the real view name and never drop anything other than the dry run's own `scratch_<project>_*` views. If any scratch view remains after the run, run `gos-mv-dry-run sweep ... --older-than-hours 0` and record it.

Without that authorization, skip this step and say so in the summary; registration (the bundle's forEach job) is then the first platform check.

## Output checklist

- [ ] One YAML per business process/grain under `ontology-metric-views/metric_views/<domain>/`, each with `version: 1.1` and a `# subdomain:` comment.
- [ ] Every research KPI maps to exactly one metric view (mapping table in the session summary).
- [ ] Dimension coverage table in the summary: every persona slice (time grain, geography, party) of every KPI is a dimension of its view or has a recorded reason.
- [ ] Basis-ambiguous measures name their basis (name, or `display_name` for a registered view under a frozen benchmark) and the comment starts with the basis; quarter and month dimensions have `yyyy-Qn` / `yyyy-MM` labels (no MV008 warning).
- [ ] No literal catalog/schema in any `source:`; only the four parameter tokens.
- [ ] No wildcard fields; every measure has a `comment`.
- [ ] Every join has a `# verified:` line traceable to a `data_model_summary.md` row; `rely` only on `many_to_one`/`one_to_one` with an exact EDA uniqueness proof.
- [ ] Single grain per view; any `one_to_many` view is marked `query_time_join: false` in every relationship that touches it.
- [ ] `relationships/<domain>.yml` written (or `relationships: []` with a reason), including cross-subdomain relationships, and `relationships validate` exits 0 (record the output).
- [ ] Materialization: ranking table in the summary; at most 3 blocks per domain unless justified; `refresh_policy: auto`, `cluster_by: { auto: true }`, categorical dimensions only.
- [ ] Ratios say "fraction 0-1" in their comment; share-of-total measures use the window-measure pattern; two-formula KPIs have one measure per basis and an owner decision note.
- [ ] `gos-validate-mv validate` exits 0 (record the output).
- [ ] BI seed reviewed: every `seed.yml` candidate in `docs/context/bi_import/seed_review.md` as accepted, modified or rejected, seed relationships only through `relationships/<domain>.yml` (or no seed, recorded).
- [ ] Registration dry run: `docs/registration/dry_run.md` shows every view `pass` and no `scratch_<project>_*` view remains, or recorded as skipped (no authorization).
- [ ] `manifest.json` written by `manifest.write_manifest`, and `manifest.validate_manifest_json` returns no errors.
