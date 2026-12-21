# Session 09 (wave 5): Genie Agent Deployment & Probe, no-op redeploy

Date: 2026-12-21. Job 570254609566374, run 840835739704265 (started 07:34:27Z), task w5_session. Branch genie-build-bakehouse3 at deca687 (confirmed through the Repos API). Mode edit (allow_execute, allow_deploy), continuation 0. Status: **blocked** (freshness only).

The UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` did not load, so I followed the workspace fallback SKILL.md. I installed SDK 0.2.3 from `sdk_wheels/releases/0.2.3/`.

## What was done

1. Rendered the agent with `geniespace render agents .rendered --params ../docs/registration/resolved_target.json --check` (exit 0; the schema and 3 identifiers resolve) and the dashboard with `gos-render-dashboards render` (exit 0).
2. Ran `check_dashboard_data_access` on the overrides value (viewer, embed_credentials false). It returned []. I read the overrides file but did not print or edit it.
3. `bundle validate --strict --target dev` passed. `bundle plan --target dev -o json` showed both `resources.dashboards.bakehouse_retail_sales` and `resources.genie_spaces.bakehouse_retail_sales_agent` as `skip`. `deploy_guard(plan, those 2 keys)` returned [].
4. Ran one `bundle deploy --target dev` under owner authorization (2). The command succeeded but changed nothing: 0 created, 0 changed, 0 deleted, 2 unchanged. Deployment state is still seq 2, written at 07:12:44Z.
5. Agent probe: "What is the average transaction value by payment method?" returned a query attachment with state SUCCEEDED and 3 rows (conversation 01f1fd119e3b1064a5292748c0e8d429).
6. dashboard_probe: all 6 dataset queries of the rendered file returned SUCCEEDED on warehouse 24087b85239cacac. 1 relationship graph is kept. Run-as is the deploying user.
7. Updated `docs/deployment/deployment_results.md`.

## Problem: freshness

The agent and dashboard files have not changed since run 303143592144033, so this run's deploy was a no-op. Two timestamps are earlier than this run's start (07:34:27Z):

* Space 01f1fd09fe151831b3c5692dc3371949: `update_time` 06:45:02Z.
* Dashboard 01f1fd0deb251ffa99619cd986bcca00: published revision 07:12:44.983Z.

The gate requires both to be deployed (and the dashboard published) after the build run started, and that cannot happen without a real change. I did not force one:

* The agent and dashboard files belong to sessions 08 and 08b. Editing them only to change a timestamp would hide the problem rather than fix it (guardrail 13).
* Republishing through the Lakeview or Genie API is outside this session's approvals, which cover `bundle.deploy` only.

The deployed resources match the current code, and every probe passed in this run.

## Checks

| Check | Result |
| --- | --- |
| branch | pass |
| render --check (agents) | pass |
| dashboard render | pass |
| dashboard_data_access | pass |
| bundle validate --strict (ontology-genie-agents dev) | pass |
| deploy_guard | pass |
| bundle deploy | pass (command), no-op |
| deployed_after_run_start | fail |
| agent_probe | pass |
| dashboard_probe | fail (6/6 queries SUCCEEDED, but not published after run start) |
| subagent_grants | pass (not triggered: no router) |

## Files modified

* `docs/deployment/deployment_results.md`

## Assets changed

None. The deploy was a no-op.

## Requests

* Owner (high): decide whether a no-op redeploy of unchanged resources satisfies wave 5, given that run 303143592144033 already passed this session with the same code. Otherwise, approve a forced republish of dashboard 01f1fd0deb251ffa99619cd986bcca00 and a space update for 01f1fd09fe151831b3c5692dc3371949, or a gate exception for unchanged resources.
