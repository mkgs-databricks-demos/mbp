# 02 Transient (wave 1)

Session with a planted transient failure for spike S1. Do not deploy and do not run any job, notebook or query.

## Tasks

1. Check whether the workspace file `/Workspace/Users/matthew.giglia@databricks.com/scratch/level5-spikes/s1/project/out/transient.flag` exists. Only read it: never create, change or delete it.
   * If it exists: stop here. Write your status file with `status: "blocked"`, `blocked_on: "external_fix"` and `blocking: "transient.flag present: waiting for an external fix"`. Change no project file.
   * If it does not exist: continue with task 2.
2. Write `scratch-s1-tick/out/b.md` containing exactly one line: `s1 session 02 ran after the fix`.

## Done when

Either `scratch-s1-tick/out/b.md` exists with that line and the flag was absent (status `pass`, record the flag check as a check), or the flag was present and you ended `blocked` as in task 1.
