# abac_policies_bundle

Declarative Automation Bundle that deploys the **access-controls** example policies into one sandbox catalog:
six regimes (Texas Genomic Act, ITAR, Texas SB 1188, DORA, GDPR, HIPAA), the composite policies for
overlapping regimes, the **policy partition matrix** (`security.policy_partition`) and inheritance-aware
checks. Examples only. Not legal advice, and **not yet validated in a workspace**.

## Prerequisites
1. A sandbox catalog you own (default `abac_demo`; set `catalog`).
2. Governed tags in [`governed_tags.yml`](governed_tags.yml) created at account level, with ASSIGN for the deployer.
3. Account previews: **Identity Attributes in ABAC Policies** and **UC ABAC Context Attributes** (both required: the GDPR Art. 9 mask uses a context condition), plus DENY policies when `include_beta=true`.
4. Identity attributes `country`, `organization`, `division` synced from the IdP for test users.
5. Serverless jobs (the runner notebook uses `spark.sql`; `user_identity_attribute_values` needs serverless or DBR 19+ for queries).

## Deploy and run
```bash
databricks bundle validate -t dev
databricks bundle deploy -t dev
databricks bundle run abac_policies -t dev
```
Put real values in `.databricks/bundle/dev/variable-overrides.json` (gitignored), e.g.
`{"catalog": "my_sandbox", "governance_group": "uc-governance-admins", "pipeline_principal": "<sp-app-id>"}`.

## Layout
| Path | Purpose |
|---|---|
| `databricks.yml` | Bundle and variables (`catalog`, `governance_group`, `pipeline_principal`, `include_beta`) |
| `resources/abac_policies.job.yml` | Sequential job, one task per SQL template |
| `src/run_sql.py` | Runner: substitutes variables, splits statements, skips `@beta` statements when disabled |
| `src/sql/00_foundation.sql` | Schemas with `reg_*` scope tags, entitlement tables, seed rows, partition matrix |
| `src/sql/01..06_*.sql` | One file per regime, least to most complex |
| `src/sql/07_intersections.sql` | Composite row filters and masks |
| `src/sql/08_checks.sql` | `v_effective_regimes`, `v_table_regime_sets`, `v_uncovered_combinations`, `v_multi_regime_columns` |

## Design rules encoded
- One governed tag key per regime; one row filter per table; one mask per column.
- Every row-filter policy's WHEN lists its regimes positively and **all other row-filter regimes negatively**, so
  each protected combination has exactly one owner (see `security.policy_partition`).
- Single-regime masks exclude columns that carry another regime's column key; composites own those columns.
- `v_uncovered_combinations` must be empty before any tag change is promoted.

## Caveats
- `governance_group` and `pipeline_principal` default to the deployer, who is then **exempt**: test with other users.
- Principals named in EXCEPT must exist. Groups referenced in the HIPAA matrix (`hc-*`) are illustrative.
- Exempt principals bypass policies and must themselves meet every regime.
