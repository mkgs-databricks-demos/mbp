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
| `resources/texas_routing.pipeline.yml` | Serverless SDP pipeline: Texas residency routing (posture 3) |
| `resources/texas_routing.job.yml` | setup -> seed sample -> pipeline -> column tags -> leak check |
| `src/pipelines/texas_routing/config/routing.yml` | Metadata: Bronze sources, residency SCD2, routing targets, typed columns, expectations |
| `src/pipelines/texas_routing/transformations/` | `01_bronze.py`, `02_residency.py`, `03_routing.py` |
| `src/pipelines/texas_routing/utilities/config.py` | Config loader, Auto Loader options, `_object_metadata` struct |
| `src/seed_texas_sample.py` | Fictional members M-1001..M-1005 (incl. OK -> TX -> OK) and optional Legal release |
| `src/sql/09_texas_routing_setup.sql` | Ingest schemas, landing volume, output schema tags, `tx_governance.residency_releases` |
| `src/sql/10_texas_routing_tags.sql` | `entity_key` / `hipaa_phi` column tags on routed outputs |
| `src/sql/11_texas_leak_check.sql` | `assert_true` checks: fails the job if a Texas-routed member is in the non-Texas output |
| `scripts/bind_texas_catalogs.sh` | Posture 3 workspace bindings (separate catalogs only) |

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

## Texas routing pipeline (posture 3)
One SDP pipeline, run only from a US Texas workspace, lands claims and eligibility for every state, keeps
residency as SCD type 2, applies the **sticky Texas** rule (Texas now, Texas before or unknown -> Texas,
unless Legal records a release *and* the current state is not Texas) and publishes two materialized views:
`<tx_catalog>.clinical_tx.pharmacy_claims` and `<nontx_catalog>.clinical.pharmacy_claims`.

```bash
databricks bundle deploy -t dev
databricks bundle run texas_routing -t dev                                   # sticky: M-1002 stays in Texas
databricks bundle run texas_routing -t dev --params include_release=true     # Legal release: M-1002 moves out
```
- **Bronze** follows the SDP house pattern: typed key envelope + `VARIANT` payload (`singleVariantColumn`),
  `_metadata`, `_object_metadata`, Auto Loader cleanup, variant shredding, `cluster_by_auto`, and a
  never-cleaned Delta archive sink fed from Bronze.
- **Residency**: `create_auto_cdc_flow` SCD2 on `state` -> `member_residency_history` (`valid_from`, `valid_to`,
  `is_current`) -> `member_tx_status` (joins `tx_governance.residency_releases`; approver must differ from requester).
- **Routed outputs**: `patient_state` is the *policy* state (`TX` for every Texas-routed member), so the
  composite SB 1188 + HIPAA policy from `07_intersections.sql` fails closed as a second layer.
- **Sandbox default**: `ingest_catalog`, `tx_catalog` and `nontx_catalog` all default to `catalog`, which demonstrates
  routing and policies but **not** separation. For posture 3 set three catalogs and run `scripts/bind_texas_catalogs.sh`.

### Not yet validated (verify on first run)
- `pyspark.pipelines` support for `create_sink`, `append_flow`, `create_auto_cdc_flow`, `expect_all*` and the
  `cluster_by_auto` argument; importing `utilities` from `root_path`; `glob` libraries in the bundle schema.
- Auto Loader `singleVariantColumn` with `_metadata`; `cloudFiles.useManagedFileEvents` (set `false` in routing.yml if
  file events are not enabled on the volume's storage); `delta.enableVariantShredding` property name.
- `ALTER MATERIALIZED VIEW ... ALTER COLUMN ... SET TAGS` on pipeline-owned MVs (fallback: tag in pipeline or via `ALTER TABLE`).
- Variable defaults that reference `${var.catalog}`.
- The pipeline runs as the deployer; for production set `run_as` to the documented pipeline service principal.
