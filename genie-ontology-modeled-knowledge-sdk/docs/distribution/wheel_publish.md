# Publishing the SDK wheel

Verified by build-1 session 23b (wave 1-2b) with **Databricks CLI v1.27.0** (`databricks version`) on target `dev`. Committed files never name the real catalog, schema or volume; this document writes the SDK bundle's `sdk_wheels` volume as `<sdk_volume_path>` (`/Volumes/<sdk_catalog>/<sdk_schema>/sdk_wheels`; read the resolved value from `databricks bundle summary -t <target>`).

## What the CLI does on deploy

`databricks bundle deploy -t <target>` at the SDK root:

1. builds the wheel with `artifacts.sdk_wheel.build` (`python -m pip wheel --no-deps --no-build-isolation -w dist .`) into the gitignored `dist/`,
2. uploads every wheel the bundle references (`resources/sdk_smoke.job.yml` depends on `../dist/*.whl`) to `workspace.artifact_path` (`${resources.volumes.sdk_wheels.volume_path}`),
3. rewrites the job dependency to the uploaded volume path.

## Upload sub-path (checked)

| Question | Answer |
|---|---|
| Sub-path under `artifact_path` | `.internal/` (no hash, timestamp or deploy id). The volume root holds only `.internal/`. |
| Uploaded file | `<sdk_volume_path>/.internal/genie_ontology_modeled_knowledge_sdk-<version>-py3-none-any.whl` |
| Stable across deploys of the same version | Yes. A second `bundle deploy` re-uploaded the same file name in place (same size, newer modification time); the folder still held exactly one wheel. |
| Version changed by dynamic versioning | No. The file name carries the static `pyproject.toml` version (`0.1.0`); the installed package reports `__version__` `0.1.0`. |
| Deployed job dependency | `<sdk_volume_path>/.internal/genie_ontology_modeled_knowledge_sdk-0.1.0-py3-none-any.whl` (from `jobs get`) |

**`.internal/` keeps only the latest deploy.** Session 23b found the path stable for one version, but a deploy of a new version replaces the folder's contents: the 0.1.0 wheel disappeared when 0.1.1 was deployed, and 0.1.1 when 0.1.2 was deployed. So `.internal/` is not the path projects pin.

## Versioned releases (since 0.1.2)

The `sdk_release` job (`resources/sdk_release.job.yml`, `notebooks/sdk_release.ipynb`) copies the deployed wheel to a folder that later deploys do not touch:

```
<sdk_volume_path>/releases/<sdk_version>/genie_ontology_modeled_knowledge_sdk-<sdk_version>-py3-none-any.whl
```

* It reads the version from `pyproject.toml` (or the `version` parameter), copies `.internal/<wheel>` to `releases/<version>/`, installs the release copy into a scratch folder and imports it in a fresh interpreter, and fails unless `__version__` matches.
* A published version is never changed: if `releases/<version>/` already holds a different wheel, the run fails (`allow_replace=true` overrides it on purpose). Rerunning on an identical wheel reports `already published (identical)`.
* With `version=<older>` and no matching wheel in `.internal/`, it only verifies the existing release copy.
* The metric-views template and the TPC-H example default `sdk_wheel_subpath` to `releases/${var.sdk_version}`, so `sdk_wheel` composes to the release path with no override. Projects scaffolded before 0.1.2 default to `.internal`; set `sdk_wheel_subpath` to `releases/<version>` in their `variable-overrides.json`.

Checked on 2026-11-30 (dev): `sdk_release` published `releases/0.1.2`; 0.1.1 was rebuilt from commit `4e7c635` (all 11 modules identical to that commit's `src/`) and uploaded to `releases/0.1.1`, and `sdk_release version=0.1.1` verified it. The bakehouse customer-path project's `register_metric_views` job passed on `releases/0.1.1`, then again after re-pinning to `releases/0.1.2`. Both release folders were still present after a further SDK deploy.

Caveats:

* Redeploying the **same** version overwrites the wheel in place. Bump the version for any change consumers should see; never change code under a published version.
* `.internal/` is a CLI-managed folder. If a later CLI version changes the upload sub-path, re-check with the listing below and either update `sdk_wheel_subpath` or publish a copy under `releases/<version>/` and point `sdk_wheel_subpath` at `releases/<version>`.

## Smoke test

`databricks bundle run sdk_smoke -t <target>` runs the serverless `sdk_smoke` job, which installs the wheel from the volume through the job environment and exits with `{"__version__": "<version>", "file": "<site-packages path>"}`. In session 23b it ended `TERMINATED SUCCESS` with `__version__` `0.1.0` and `__init__.py` under the job environment's `site-packages`.

## Check the volume

```bash
databricks bundle summary -t dev                       # volume_path of resources.volumes.sdk_wheels
databricks fs ls dbfs:<sdk_volume_path> -l             # expect .internal and releases
databricks fs ls dbfs:<sdk_volume_path>/.internal -l   # the latest deployed wheel only
databricks fs ls dbfs:<sdk_volume_path>/releases -l    # one folder per published version
```

## Release checklist

A release publishes the wheel and the skills together, from one commit that a full build verdict covers (build-2 B1, B2, B14, B16). The checks live in `genie_ontology_modeled_knowledge_sdk.release`.

**Before the release (on the release commit)**

1. **Version bump (B14).** `src/`, `skills/` and `templates/` are released content: a change to any of them since the last release needs a new `[project] version` in `pyproject.toml` (the single source; `__version__` reads it). CI enforces this on pull requests (job `version-bump`: `python -m genie_ontology_modeled_knowledge_sdk.release needs-bump --base <merge base> --head HEAD` exits 1 when a bump is missing). Never change code, skills or templates under a published version.
2. **Changelog.** Add the release to `CHANGELOG.md`.
3. **One verdict that checks every wave (B16).** The release is valid only if one genie-build-waves run on the release commit evaluated every wave's gate: its `build_verdict.json` has `passed: true`, every build wave with `result` `pass`, and **no `disabled` waves** (a run that skips waves that passed in earlier runs does not count). Check it with `python -m genie_ontology_modeled_knowledge_sdk.release check-verdict --verdict <build_verdict.json> --wave <id> [--wave <id> ...]` (`release_verdict_errors`); any error refuses the release. A release session cannot see its own wave's verdict, so it records the earlier waves' results and the owner confirms the final verdict before merging.

**Release (B1)**

4. `databricks bundle validate --strict -t <target>` and `databricks bundle deploy -t <target>` at the SDK root. The wheel is built from a clean tree (`rm -rf build dist` in `artifacts.sdk_wheel.build`).
5. `databricks bundle run sdk_release -t <target>`: must end SUCCESS with `action` `published`, list the new version under `releases`, and report `checks.wheel_content` as an empty list (`compare_wheel_to_src`: every module and package-data file of the release wheel matches `src/` of the release commit; a wheel built from an older commit shows `changed`, `missing in wheel` or `extra in wheel` lines and fails the run).
6. `databricks bundle run sdk_smoke -t <target>`: must end SUCCESS and print the new `__version__`.
7. Publish the skills with `notebooks/publish_skills` from a Git folder on the release commit (`dry_run=false`, `sdk_version` = the new version, `skills_catalog` / `skills_schema` = the SDK schema). Every skill gets a `VERSION` file with the SDK version, and the run ends with `compare_published_skills` (file hashes of every published skill against `skills/<folder>/` plus the `VERSION` stamp); any difference fails it. Run it a second time: it must report `changes: 0`.
8. Record the results (no workspace ids or paths) in a `docs/distribution/release_<version>.md`.

**After the release (B2)**

9. List `<sdk_volume_path>/releases/`: every earlier version is still there. Versioned paths are never pruned by a deploy and a published version is never changed (`sdk_release` refuses a different wheel under an existing version unless `allow_replace=true`), so projects pinned to `releases/<older version>` keep installing their wheel without a redeploy. Re-pin a project only when it should pick up the new version (`sdk_version` in its `variable-overrides.json`).

## Pinning the SDK in a project

A project bundle (from `templates/ontology-metric-views`) installs the wheel through its job environment (`dependencies: [${var.sdk_wheel}]`). Set in the project's gitignored `.databricks/bundle/<target>/variable-overrides.json`:

| Variable | Value |
|---|---|
| `sdk_volume_path` | `<sdk_volume_path>` (required, no default) |
| `sdk_version` | the SDK version to pin, e.g. `0.1.2` (rendered by the scaffold) |
| `sdk_wheel_subpath` | `releases/${var.sdk_version}` (template default since 0.1.2; older projects set `releases/<version>`) |

Consumers need `USE_CATALOG` on `<sdk_catalog>`, `USE_SCHEMA` on the SDK schema and `READ_VOLUME` on `sdk_wheels` (see [README.md](README.md#grants)).
