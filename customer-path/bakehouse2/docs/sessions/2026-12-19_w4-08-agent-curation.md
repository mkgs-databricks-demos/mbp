# 2026-12-19 w4-08 Genie Agent Curation (bakehouse_retail_sales)

Session 08, wave 4, mode edit (allow_execute), run 776400573968368 (job 666197277893038). Branch `genie-build-bakehouse2` confirmed read-only via the Repos API (head `91d11623`). SDK 0.2.0 wheel installed from `/Volumes/hls_fde_dev/dev_matthew_giglia_ontology_sdk/sdk_wheels/releases/0.2.0/`.

## Skill source

The UC skill id `hls_fde_dev.dev_matthew_giglia_ontology_sdk.ontology_agent_curation` did not load in this session (skill file not found). I used the fallback `genie-ontology-modeled-knowledge-sdk/skills/ontology-agent-curation/SKILL.md` from the SDK checkout in this Git folder.

## Agent plan

* 3 registered metric views (manifest.json; all 3 registered per `docs/registration/registration_results.md`).
* `max_metric_views_per_agent` = 50, so the effective limit is 30. `plan_agents` returned **one agent**: `bakehouse_retail_sales_agent` (customer, sales and supply subdomains).
* No `config_warnings`, because max is 50, not over 30. The split behaviour does not apply.

## Agent content

* 10 sample questions taken from the research KPIs: revenue by city, top products, ATV/UPT by payment method, payment mix, product mix by country, week-over-week revenue, active customers and revenue per customer, purchase frequency, supplier coverage and approved supplier share.
* 1 text instruction. Reason: the source data covers only 2024-05-01 to 2024-05-17 (verified with min/max `dateTime` on `samples.bakehouse.sales_transactions`). Relative periods ("last week") must be read against the data's dates, not today. A metric view cannot encode this.
* No example SQL: no sample question needs more than one step.
* No join specs: `query_time_joins` mode is `off`, and every question can be answered from a single view.
* Data sources stay tokenized: `${target_catalog}.${target_schema}.<view>`.

## Files

* `ontology-genie-agents/agents/bakehouse_retail_sales_agent.geniespace.json`: written with the workspace import API (RAW, overwrite), as the skill prescribes. The sha256 of the read-back matches (`810bd7be...c35a`).
* `ontology-genie-agents/resources/genie_agents.yml`: one `genie_spaces` entry, `bakehouse_retail_sales_agent`, in the template shape. The scaffold had an empty map and no `ontology_agent` placeholder, so nothing needed removing.
* `docs/domain_manifest.yml`: written by `write_domain_manifest`. It is a **proposal only**; domain creation is opt-in by the owner.
* Render step (README step 2): `geniespace render agents .rendered --params ../docs/registration/resolved_target.json --check` exited 0 (target schema and 3 identifiers resolve). Its output is `ontology-genie-agents/.rendered/` (gitignored build output, not committed).

## Checks

| Check | Result |
|---|---|
| validate_space (built doc and re-downloaded committed file) | pass, 0 errors |
| at most max_metric_views_per_agent registered views | pass (3 of 30) |
| no literal catalog/schema/warehouse in agent file | pass (regex check) |
| render --check | pass (exit 0) |
| bundle validate --strict --target dev (ontology-genie-agents) | pass |
| bundle validate --strict --target dev (ontology-metric-views) | pass |
| docs/domain_manifest.yml exists | pass |
| docs/previews/query_time_joins.md | skipped (see conflict) |

## Conflict: plan vs manifest

Plan 08 task 4b and its Owned Paths list include `docs/previews/query_time_joins.md`. The manifest `owned_paths` for session 08 do not include it. The manifest wins, so I did not write the file. The mode is `off`, so the file would list no examples anyway. Owner request: add the path to session 08's `owned_paths` in waves.json, or drop task 4b from the plan.

## Requests

* owner: the `docs/previews/query_time_joins.md` ownership conflict above.
* owner: the UC skill `ontology_agent_curation` did not load by its UC id in this build identity. Check the skill publish and the `skill_load` prereq.
