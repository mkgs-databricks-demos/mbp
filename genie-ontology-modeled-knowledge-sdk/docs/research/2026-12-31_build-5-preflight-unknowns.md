# Build 5 Pre-flight and Setup: Unknowns

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: research notes for build 5

## Field findings to design for

* The run-as identity could not read some in-scope columns; profiles showed all-null results and tuning stopped making progress. Nothing failed fast.
* Declared inputs (an ERD document) did not exist until mid-run.
* Masked and unmasked twin views of the same table were both in scope; dev, temp and backup tables sat in production schemas.
* Pages failed on customer-managed-key (CMK) workspaces; Unity Ontology snippets do not support CMK either.
* Several targets shared one workspace and collided on names.

## Known facts

| Topic | Fact | Source |
|---|---|---|
| Row filters | `INFORMATION_SCHEMA.ROW_FILTERS` lists the filter function and target columns per relation (Public Preview; shows only relations the caller can interact with) | ROW_FILTERS reference |
| Column masks | `INFORMATION_SCHEMA.COLUMN_MASKS` is the companion view (same pattern) | Information schema reference |
| ABAC | Policies apply filters and masks across many tables; table-level filters are bound with `ALTER TABLE ... SET ROW FILTER` | Row filters and column masks |
| Pages | Curators need `MANAGE DISCOVER` or `MANAGE` on the domain; on compliance-profile workspaces the Discover page is off by default | Organize assets with domains, subdomains and Pages |
| Snippets | Not supported on CMK workspaces | Unity Ontology limitations |
| Domains | Workspace limit of 1,000 Discover domains; delete needs `force` | build-3 request C4 |

## Unknowns

| # | Unknown | Proposed probe |
|---|---|---|
| 5-U1 | How to detect a CMK workspace read-only (account-level setting, not visible to a workspace user) | Probe a draft Page create in a scratch development domain and classify the error; fall back to "repo-only Pages" (glossary files in Git, no UC Pages) |
| 5-U2 | Fastest per-column readability check for hundreds of tables | One bounded `SELECT count(col) ... LIMIT`-style aggregate per table with `TABLESAMPLE`; mark columns that return only nulls where `DESCRIBE` shows a mask or the column is in `COLUMN_MASKS` |
| 5-U3 | Whether row filters make orphan joins look like data quality issues | Compare orphan rate as the run-as identity with `ROW_FILTERS` presence; label `row_filter_artifact` (feeds build 7) |
| 5-U4 | Masked twin detection | Same column list and row count within 1%, one with masks in `COLUMN_MASKS`, or view text selecting from the other |
| 5-U5 | Genie Code readiness (budget state, previews on, per-identity concurrency) | Read budget state if exposed; reuse the 3b-S1 result; previews from `previews.check_previews` |
| 5-U6 | Shared-workspace naming | Per-target `name_prefix` and tags on every bundle resource; test in two targets |

## Guides to write

* Run-as guide: owner, service principal, or ABAC-scoped identity; what each sees (Pages, snippets, row filters).
* Shared production install guide: one SDK install serving several projects, wheel and skills versions, who grants what.

## Sources

* ROW_FILTERS: https://learn.microsoft.com/en-us/azure/databricks/sql/language-manual/information-schema/row_filters/
* Row filters and column masks: https://learn.microsoft.com/en-us/azure/databricks/data-governance/unity-catalog/filters-and-masks/index/
* Domains, subdomains and Pages requirements: https://learn.microsoft.com/en-us/azure/databricks/getting-started/starter-journey/genie-ontology/domains-subdomains-pages/
* Unity Ontology limitations: https://learn.microsoft.com/en-us/azure/databricks/unity-ontology/index/
