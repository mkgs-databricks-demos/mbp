# scratch-mon-e2e-app plan index

All paths below are relative to `build_root` (the repo root). Nothing is deployed or run.

## Waves

| Wave | Session | Plan | Owns |
| --- | --- | --- | --- |
| 0 | 01 Bundle Scaffold | [01_bundle_scaffold.md](01_bundle_scaffold.md) | `scratch-mon-e2e-app/databricks.yml`, `scratch-mon-e2e-app/resources/README.md`, `scratch-mon-e2e-app/src/README.md` |
| 1 | 02 Data Model | [02_data_model.md](02_data_model.md) | `scratch-mon-e2e-app/src/notebooks/target_tables_ddl.*` |
| 1 | 03 Pipeline Code | [03_pipeline.md](03_pipeline.md) | `scratch-mon-e2e-app/src/pipelines/**`, `scratch-mon-e2e-app/resources/pipeline.pipeline.yml` |
| 1 | 04 Job Configuration | [04_jobs.md](04_jobs.md) | `scratch-mon-e2e-app/resources/orchestration.job.yml` |

## Dependency graph

01 -> 02, 03, 04 (wave 1 sessions run in parallel and only need the bundle from 01).

## Shared names (hidden dependencies)

* Bundle name: `scratch_mon_e2e_app`; bundle variables `catalog` (default `hls_fde_dev`) and `schema` (default `scratch_gbw_mon_e2e`), defined by 01.
* Tables (02 and 03 agree on these): `${catalog}.${schema}.orders_raw` (`order_id BIGINT, amount DOUBLE, order_ts TIMESTAMP`) and `${catalog}.${schema}.orders_daily` (`order_date DATE, order_count BIGINT, total_amount DOUBLE`).
* Pipeline resource key: `scratch_mon_e2e_pipeline` (03). The job in 04 refers to it as `${resources.pipelines.scratch_mon_e2e_pipeline.id}`.

## Shared files

None: within a wave no two sessions own the same path. `databricks.yml` includes `resources/*.yml`, so 03 and 04 add resources without editing it.

## Gate

Each wave: `bundle validate --strict --target dev` from `scratch-mon-e2e-app` passes (wave `validate_bundles`).
