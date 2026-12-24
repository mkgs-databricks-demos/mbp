# L200-C — Supplemental Context Parser

Matthew Giglia | Databricks Field Engineering
Version: 0.2 | Date: 2026-12-24 (v0.1-draft 2026-11-24; build 2 changes below)

**Parent:** [L100 — Genie Ontology Modeled Knowledge SDK](L100-genie-ontology-modeled-knowledge-sdk.md)
**Wave:** Wave 2

## Scope

This component extracts business context from supplemental materials:

1. **File parsing** — read markdown, PDF, DOCX, CSV, JSON from volume directories
2. **Dashboard extraction** — parse PowerBI (.pbix metadata), Tableau (.twb/.tds) for:
   - Measure definitions and calculated fields
   - Join relationships and cardinality
   - Filter logic and parameters
   - Dimension hierarchies
3. **Semantic capture** — extract KPI definitions, business rules, join criteria
4. **Context synthesis** — organize extracted context by domain/subdomain

### Supported File Types

| Type | Parser | Extracts |
|---|---|---|
| `.md` | Direct read | Business rules, definitions, requirements |
| `.pdf` | `ai_extract` or text extraction | Business requirements, data dictionaries |
| `.docx` | python-docx | Business requirements, specifications |
| `.csv` | pandas | Data dictionaries, mapping tables |
| `.json` | Direct parse | API specs, configuration, metadata |
| `.pbix` (metadata) | Custom parser | Measures, relationships, filters |
| `.twb` / `.tds` | XML parser | Calculated fields, joins, hierarchies |

### Output Structure

- `docs/context/` — one markdown per source file with extracted context
- `docs/semantics/` — additional glossary candidates from business materials

## Build 2 Changes (SDK 0.2.x)

Decision D9 / [B31](../plans/build-2/REQUESTS.md#b31-native-bi-import-as-a-wave-4-seed): the SDK no longer parses Power BI or Tableau files itself (the `.pbix` / `.twb` rows above are superseded). The native BI import output is ingested as a seed that Wave 4 reviews ([L200-E](L200-E-metric-view-synthesizer.md)).

* Input `bi_import_dirs`: folders holding the import output. `bi_seed.ingest` / `ingest_from_config` read them; `write_seed` writes `docs/context/bi_import/seed.yml` (`DEFAULT_OUT_DIR`).
* Recognized source extensions: Power BI `.pbit`, `.pbix`, `.tmdl`, `.bim`; Tableau `.twb`, `.twbx`, `.tds`, `.tdsx`. When BI files exist but no import output does (`needs_import_instructions`), `write_import_instructions` writes `docs/previews/bi_import.md` (`DEFAULT_PREVIEW_PATH`) for the owner.
* `relationship_candidates` turns seed joins into relationship candidates (source `bi_import`) that Wave 3 must verify before they enter `relationships/<domain>.yml` ([L200-J](L200-J-relationships-and-query-time-joins.md)). Nothing from the seed is trusted without review.
* Shipped vs decided: B17 C20 (import output format) was not checked, because the owner skipped the sample (`bi_import_sample: skipped`); the seed reader is built and unit-tested on fixtures only ([session 60](../sessions/2026-12-15_w2-6-60-bi-import-seed.md)).

## Dependencies

- L100 system-level patterns (governance, observability, security, error handling)
- Previous waves' outputs (see L100 wave descriptions)

## Open Questions

1. The real native import output format is unverified (B17 C20); the first customer import should confirm the seed reader.

## Testing Strategy

_To be defined per component._

## Deployment

Deployed as part of the Genie Build Waves pipeline. See L100 for the overall orchestration model.
