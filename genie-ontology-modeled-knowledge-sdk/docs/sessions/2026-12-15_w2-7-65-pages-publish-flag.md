# Session 65 (wave 2-7): Pages Publish Flag (B26)

Build run `605072441871957`, branch `mg-genie-ontology-build-2-plan` (checked read-only), mode `edit` (allow_execute). Plan: [build-2/65](../plans/build-2/65_pages_publish_flag.md). Status: pass. Mocked tests only; no live API calls, no Git writes, no deploy.

## Problem

Pages were created as DRAFT and only `pages_status` could change that, at create time. Drafts reach Genie One only in the page owner's conversations (B26), and there was no explicit, probe-gated publish step, no publish suggestion for the owner, and no `MANAGE PAGES` probe.

## Changes

1. **`pages.py`** (new section "Publishing (B26)"):
   * `publish_mode(mode=None, *, pages_status=None, probe=None)`: accepts `off | suggest | apply`, the alias `DRAFT` / `PUBLISHED`, or a `resolve_modes(...)["features"]["pages_publish"]` entry (session 57 request). Default `suggest` (D4). `apply` stands only when the `MANAGE PAGES` probe is `enabled`, else `suggest` + warning. `ValueError` on unknown modes.
   * `PublishPlan` dataclass and `publish_plan(results, mode, *, pages_status, probe)`: plans only `created` / `updated` / `unchanged` results not yet PUBLISHED (skipped, `exists_not_owned`, error results are never planned); a dropped `apply` adds a warning and a normal-priority owner request; `suggest` with drafts adds an owner request; `off` adds nothing.
   * `publish(client, ids)`: `update_page(id, {"state": "PUBLISHED"}, ["state"])` per page; only `state` is ever written (never certification). Non-permission errors do not stop the batch; the first permission error marks the rest `skipped` (`not_attempted`). Never raises for API errors.
   * `apply_publish(client, plan)`: runs `apply` plans only; a refused publish drops to `suggest` with a warning and owner request (never a build failure, D4).
   * `render_publish_preview` / `write_publish_preview(plan, project_dir)`: writes `docs/previews/pages_publish.md` (pages to publish, grants needed, D5 / D8 note, certification as a curator suggestion, owner requests; no domain id, safe to commit) for `suggest` and `apply`; writes nothing for `off`.
   * `upsert_pages` is unchanged: it still creates DRAFT by default.
2. **`previews.py`**: `probe_manage_pages(ws, domain_id)` (read-only list of one page; 200 = curator rights, which include `MANAGE PAGES`, `enabled`; 403 = `disabled` with "MANAGE PAGES not confirmed"; other errors `disabled`; no domain `unknown`). `check_previews` uses it for `pages_publish`; `probe_pages` stays as an alias (same object).
3. **`templates/run/plans/07_uc_pages.md`**: link metric views step (`link_metric_views`), live upsert always `status="DRAFT"` (D8), the three modes and their outputs, task 5 publish flow (`publish_plan` -> `apply_publish` -> `write_publish_preview`), `pages_results.md` gets status and linked views, acceptance criteria for drafts / no certification, and the B40 item 3 wave 4 "Data usage" check text. Owned Paths gained `docs/previews/pages_publish.md`.
4. **Tests**: `tests/test_pages.py` (10 new: default suggest writes preview + request and publishes nothing; apply with probe publishes only `state`; failed probe drops apply to suggest with warning + request; refused publish drops to suggest and stops after the first refusal; off writes nothing; `pages_status` alias; resolved apply without probe evidence; plan filtering; publish continues after a non-permission error; no certification). `tests/test_previews.py` (2 new: probe statuses + read-only + alias; failed probe in `check_previews`).

## Decisions and assumptions

* `MANAGE PAGES` cannot be confirmed read-only: listing needs curator rights (C15), and the publish error without `MANAGE PAGES` was never observed (B17). So a 403 is `disabled` and `apply` stays `suggest`; a non-curator who does hold `MANAGE PAGES` gets the suggestion and can publish by hand. The real publish call is the second gate: a refusal there also drops to `suggest`.
* Publishing uses PATCH with `update_mask=state` (the `discover-pages` skill: PATCH "also publishes or unpublishes"); not verified live.
* `pages_publish.md` is also written in `apply` (records what was published and any failures), not only in `suggest`.
* `upsert_pages(status="PUBLISHED")` still works for build-1 callers (an existing test pins it); the run kit no longer passes it.

## Checks (from a `/tmp/gos-65` copy of build_root)

| Check | Result |
|---|---|
| `pytest` (full suite) | pass: 760 passed, 3 skipped |
| `ruff check` / `ruff format --check` on my 4 Python files | pass |
| `ruff check .` (whole tree) | 5 errors, none mine: `src/.../wikis.py` E501 x4 (session 64, in progress), `examples/tpch/ontology-metric-views/notebooks/register_relationships.ipynb` empty (in progress); `ruff format --check .`: 1 file not mine (`wikis.py`) |
| `mypy src` | pass (18 files). An earlier run hit a transient error in `mv_yaml.py` (another session, mid-edit) |

## Requests

* **Session 71 (`templates/run/waves.json`)**: run kit session 07: add `docs/previews/pages_publish.md` to `owned_paths`; update its `scope` (live upsert always DRAFT, then the `pages_publish` flag per plan 07 task 5; drop "or sdk_config.json pages_status"); add the B40 item 3 wave 4 check (every term whose `Source tables:` map to a registered metric view has a `Metric views:` line naming it). The plan text is ready in plan 07.
* **Owner / docs**: document `pages_publish` modes and `pages.publish_*` in `docs/usage.md` (B26 files list also names `setup_project.py`, not owned here; `check_preview_features` already reports `preview:pages_publish`).
* **Session 75 (`examples/tpch/docs/previews/pages_publish.md`)**: generate it with `pages.write_publish_preview`.

## Files modified

* `src/genie_ontology_modeled_knowledge_sdk/pages.py`, `src/genie_ontology_modeled_knowledge_sdk/previews.py`
* `templates/run/plans/07_uc_pages.md`
* `tests/test_pages.py`, `tests/test_previews.py`
