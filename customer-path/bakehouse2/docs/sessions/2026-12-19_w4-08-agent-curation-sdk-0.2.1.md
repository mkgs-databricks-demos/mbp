# 2026-12-19 w4-08 Genie Agent Curation on SDK 0.2.1 (bakehouse_retail_sales)

Session 08, wave 4, mode edit (allow_execute), run 872999132933741 (job 666197277893038), continuation 0. This is the fresh run from `w4_sync` that the owner started after SDK 0.2.1 (`2026-12-19_owner-sdk-0.2.1.md`). Branch `genie-build-bakehouse2` confirmed read-only through the Repos API (head `232c0c1`). Owner authorizations: none beyond session scope. None were needed.

## Skill source

The UC skill id `hls_fde_dev.dev_matthew_giglia_ontology_sdk.ontology_agent_curation` still returns "skill file not found". I used the SDK checkout fallback `genie-ontology-modeled-knowledge-sdk/skills/ontology-agent-curation/SKILL.md`. The session-runner UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` also failed to load, so I used `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md`.

## What I did

PROJECT_MEMORY decision 3 says re-runs are a full regeneration and must be idempotent. I regenerated the agent with SDK wheel 0.2.1 and compared the result with the committed files from run 776400573968368 (commit `3bdd17b`).

* `manifest.json` lists 3 metric views. All 3 are in `docs/registration/registration_results.md`.
* `plan_agents(max_per_agent=50)` returned **1 agent**: `bakehouse_retail_sales_agent`.
* I rebuilt it with `build_space` using the same 10 sample questions and 1 text instruction (the data window is 2024-05-01 to 2024-05-17). Metric view descriptions come from the YAML `comment`. The output is **byte-identical** to the committed file (sha256 `810bd7be...`, same as last run).
* `write_domain_manifest(plans)` gave output identical to the committed `docs/domain_manifest.yml`. It is still a proposal only.
* The `genie_agents.yml` entry already exists in the template shape, so it needed no change.
* `git status` shows no uncommitted changes in the owned paths. **No files changed** in this session.

## Checks

| Check | Result |
|---|---|
| validate_space (regenerated and committed doc) | pass, 0 errors |
| at most max_metric_views_per_agent registered views | pass (1 agent, 3 views) |
| no literal catalog/schema/warehouse id in agent file | pass |
| geniespace render --check (to a temp dir, params from resolved_target.json) | pass: target schema and 3 identifiers resolve |
| bundle validate --strict --target dev (ontology-genie-agents) | pass |
| bundle validate --strict --target dev (ontology-metric-views) | pass |
| docs/domain_manifest.yml exists | pass |
| docs/previews/query_time_joins.md | skipped: not in manifest owned_paths (manifest wins); mode off |

Notes:

* I ran the render check in-process (`geniespace.main`). The `python -m` subprocess failed default auth on serverless (`'NoneType' object has no attribute 'parent_header'`). I wrote nothing to the repo's gitignored `.rendered/`; the existing render there is the bundle's `file_path` input.
* In 0.2.1, `geniespace.effective_max_per_agent(50)` returned 50. The skill text says `min(max, 30)`. With 3 views this has no effect, but the SDK owner should look at it.

## Requests (owner)

* `waves.json`: add `docs/previews/query_time_joins.md` to session 08 `owned_paths`, or drop plan 08 task 4b. This is carried over from run 776400573968368.
* UC skills `ontology_agent_curation` and `genie_build_session_runner` do not load by their UC id for the build identity. Check the publish and `skill_load`.
* SDK: `effective_max_per_agent` does not apply the 30-source cap described in the skill.
