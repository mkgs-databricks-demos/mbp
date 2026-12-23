# scratch-mon-e2e-app

Throwaway bundle built by the `-mon-e2e` scratch instance of genie-build-waves, on branch
`mg-genie-mon-e2e-scratch` only. It exists so the framework can run real sessions, integrator
commits and pushes, gates and verdicts end to end without touching the framework's own code.

* Manifest: `/Workspace/Users/matthew.giglia@databricks.com/scratch/mon-e2e/waves.json`
* Plans: `docs/plans/` (read-only for sessions); session summaries: `docs/sessions/`
* Nothing here is ever deployed (`allow_deploy: false` on every session).

Delete this branch when the `-mon-e2e` instance is torn down.
