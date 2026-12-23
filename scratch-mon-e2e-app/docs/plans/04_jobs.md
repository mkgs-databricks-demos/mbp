# 04 Job Configuration (wave 1)

Define the job that refreshes the pipeline. Do not deploy or run it.

## Tasks

1. Create `scratch-mon-e2e-app/resources/orchestration.job.yml` with job resource key `scratch_mon_e2e_job`, name `scratch-mon-e2e-orchestration`, no schedule or trigger, and one `pipeline_task` (task key `refresh_orders_daily`) with `pipeline_id: ${resources.pipelines.scratch_mon_e2e_pipeline.id}`.

Session 03 adds the pipeline resource in the same wave. If it is not there yet when you validate, the reference cannot resolve: record that as an assumption (the gate validates after both sessions finish) rather than editing session 03's files.

## Done when

The job file exists with the task above. Run `databricks bundle validate --strict --target dev` from `scratch-mon-e2e-app` and record the result as a check.
