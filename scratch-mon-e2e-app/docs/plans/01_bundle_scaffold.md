# 01 Bundle Scaffold (wave 0)

Create the bundle skeleton for `scratch-mon-e2e-app`. Do not deploy.

## Tasks

1. Create `scratch-mon-e2e-app/databricks.yml`:
   * `bundle.name: scratch_mon_e2e_app`
   * `include: [resources/*.yml]`
   * `variables`: `catalog` (default `hls_fde_dev`) and `schema` (default `scratch_gbw_mon_e2e`), each with a one-line description
   * one target `dev` with `mode: development` and `default: true` (no `workspace.host`; the CLI uses the caller's workspace)
2. Create `scratch-mon-e2e-app/resources/README.md` and `scratch-mon-e2e-app/src/README.md`, one line each saying what goes in the folder.

## Done when

`databricks bundle validate --strict --target dev` passes from `scratch-mon-e2e-app` (record it as a check).
