# abac_policies_bundle

Declarative Automation Bundle with the **access-controls** example policies, written for one sandbox catalog:
six regimes (Texas Genomic Act, ITAR, Texas SB 1188, DORA, GDPR, HIPAA), the composite policies for
overlapping regimes, the **policy partition matrix** (`security.policy_partition`) and inheritance-aware
checks, plus the Texas routing, EMEA transfer-gate, Middle East residency and US federal DOJ-gate pipelines.

> **Illustrative examples only: not deployed.** The bundles, pipelines, policies, jobs and tests in `examples/` show
> patterns for discussion. They have **not been deployed or run** in any Databricks workspace (no `databricks bundle
> validate`, `deploy` or `run` yet), and the pipeline and policy code is untested on Databricks. Static checks and rule
> tests run locally only. Treat everything as a starting point: review, adapt and test it in a non-production workspace
> with your own Legal, Enterprise Architecture and Cloud Engineering teams before any use. Sample data is fictional.
>
> The run steps below describe how the bundle is meant to be used once you choose to try it. See "Not yet validated"
> for the features and behaviors to confirm first. Not legal advice.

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

## Regional pipelines (EMEA, Middle East, US federal)
Three more SDP pipelines, each with its own job, matching the pipeline cards in the regional tabs of the
Fine-Grained Access Control Best Practices artifact. Run the `abac_policies` job first: they reuse
`security.pseudonymisation_keys`, the GDPR and HIPAA policies and `security.policy_partition`.

| Job | Tasks | What it shows |
|---|---|---|
| `emea_transfer_gate` | 12 setup -> seed -> pipeline -> 13 column tags -> 14 checks | EU Silver, a pseudonymised product in `emea_global` (reg_gdpr = eu, so the gate and masks apply) and anonymised aggregates in untagged `emea_reporting`; the existing `gdpr_transfer_gate` now also admits entities listed in `security.gdpr_transfer_register`; erasure-aware refresh |
| `me_residency` | 15 setup -> 16 policies -> seed -> pipeline -> 17 checks | Residency guard quarantines records for another country or sector; national data for in-country staff, group products only for approved flows in `me_gov.approved_flows` |
| `usfed_doj_gate` | 18 setup -> seed -> pipeline -> 19 policies and tags -> 20 checks | De-identified vendor product, bulk-data inventory against 28 CFR 202 thresholds, vendor access status (countries of concern, parent company, contract, BAA, CISA attestation) and the `doj_vendor_gate_rows` policy |

```bash
databricks bundle deploy -t dev
databricks bundle run abac_policies -t dev        # once, first
databricks bundle run emea_transfer_gate -t dev
databricks bundle run me_residency -t dev         # one country per deployment: me_catalog, me_country, me_residency
databricks bundle run usfed_doj_gate -t dev
```
- Shared helpers live in `src/pipelines/common/regional.py` (config loader, Bronze house pattern, typed columns,
  keyed hash from the active pepper). Each pipeline sets `root_path: ../src/pipelines`.
- Changes to shared SQL: `00_foundation.sql` adds `security.gdpr_transfer_register` and `security.gdpr_principal_entity`;
  `05_gdpr.sql` extends `gdpr_transfer_gate()` with the register; `18_usfed_setup.sql` adds a `reg_doj` row to the partition matrix.
- New governed tags (`governed_tags.yml`): `reg_doj`, `residency`, `privacy`.
- Middle East: for a real multi-country estate deploy one target per country, each to its own in-country workspace
  (and account where the regulator expects it). The sandbox default runs one country (SA) in the shared catalog.
- Sample data is fictional. Aggregates suppress groups under 10, so they are empty on the sample data.

### Not yet validated (in addition to the list above)
- Row filter functions without column arguments; `CREATE OR REPLACE POLICY` with `has_tag_value` combinations.
- Importing `common` with `root_path: ../src/pipelines` shared by several pipelines.
- DOJ bulk thresholds and country list in `18_usfed_setup.sql`: verify against the current rule text.
- Safe Harbor-style de-identification (3-digit ZIP, age cap 90) is illustrative; Legal decides the method.

## Tests
```bash
pip install -e ".[dev]"     # pytest, pyyaml, pyspark
pytest                      # from this folder
```
- `tests/test_regional_configs.py` (no Spark): configs resolve with no unreplaced variables, Bronze follows the house
  pattern, pseudonymised products hash identifiers and drop Art. 9 and merchant columns, small-group suppression is at
  least 10, pipeline resources point at real configs and transformations, job tasks reference real SQL files and run in
  sequence, SQL uses only runner parameters, tag values are governed, every reg_* row-filter policy names every regime,
  policies exempt only the governance group and the pipeline principal, and checks use `assert_true`.
- `tests/test_regional_rules.py` (Spark: local, or Databricks Connect serverless if local is unavailable): residency guard
  fails closed, erasure, keyed hashing, small-group suppression, Safe Harbor-style de-identification with Part 2
  exclusion, bulk-threshold lookback, and the DOJ vendor rule (country, parent, contract, BAA, self-approval, CISA).
- The rules live in `src/pipelines/common/rules.py`, so the pipelines and the tests run the same code.
- `tests/test_ci_workflow.py`: the CI workflow pins every action to a release SHA, triggers on `access-controls/**`, and runs the rule tests with `REQUIRE_SPARK=1`.
- Lint: `ruff check . && ruff format --check .` (rule set pinned in `pyproject.toml`).
- CI: `access-controls/ci/github/workflows/access-controls-ci.yml` runs lint, the tests (PySpark 3.5 and 4.0) and, when OIDC variables are set, `bundle validate`. It is staged; move it to `.github/workflows/` as `access-controls/ci/README.md` describes.

## Persona tests (workspace)
`src/persona_tests_regional.py` checks what each persona actually sees after the three regional jobs have run.
1. A governance-group member runs it with `mode = setup` and the persona principal widgets filled in. It maps the
   principals into `security.gdpr_principal_entity`, `me_gov.principal_entity` and `usfed_gov.vendor_registry`, and
   writes expected results to `security.persona_expectations`. Re-run `usfed_doj_gate` afterwards.
2. Each persona runs it with `mode = check` (interactively, or as a job with `run_as` set to that persona's service
   principal). It fails if row counts, masked columns or pseudonymised identifiers differ from the expectations.
- The in-country persona needs the identity attribute `country` = `me_country`; personas must not be exempt principals.
