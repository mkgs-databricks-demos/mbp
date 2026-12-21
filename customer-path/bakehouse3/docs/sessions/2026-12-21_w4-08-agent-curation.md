# Session 08 (wave 4): Genie Agent Curation

Date: 2026-12-21. Job 570254609566374, run 491469137478902, task w4_session, branch genie-build-bakehouse3 (Repos API: repo mbp-bakehouse3, head 8a05c33d), mode edit (allow_execute). Status: pass.

## Skill sources

* Runner: UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` did not load; used workspace fallback `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md`.
* Agent curation: UC skill `hls_fde_dev.dev_matthew_giglia_ontology_sdk.ontology_agent_curation` did not load; used SDK checkout fallback `mbp-bakehouse3/genie-ontology-modeled-knowledge-sdk/skills/ontology-agent-curation/SKILL.md`.
* SDK wheel 0.2.3 installed in the session from the SDK `sdk_wheels` volume (`releases/0.2.3`).

## What was done

1. Metric view list from `manifest.json`, filtered to registered views (`registration_results.md`: 3/3 registered), tokenized `fq_name`.
2. `plan_agents(mvs, max_per_agent=50)` (effective limit 30): one agent, `bakehouse_retail_sales_agent`, over customer_activity, sales, supplier_coverage. No config warning (max 50 -> split at 30, 3 views).
3. Query-time joins (`modes.query_time_joins` = apply, probe enabled): `benchmark.query_time_join_examples` produced 2 examples from the domain relationship file (both `many_to_one` on `Franchise ID`, no one_to_many view). Passed into `build_space(example_sqls=...)` via `to_space_example_sqls`.
4. `build_space` with 8 sample questions (revenue by product, units by country/month, ATV by payment method, product mix share, franchise sales per location top 5, MoM revenue growth, repeat customer rate, supplier record coverage), all traceable to the glossary/KPI terms in docs/semantics and docs/research/02. Zero text instructions: no supplemental business rules exist (docs/context: no inputs) and the metric views carry the semantics. No join_specs (cross-view questions are covered by the query-time join example SQL).
5. Wrote `ontology-genie-agents/agents/bakehouse_retail_sales_agent.geniespace.json` with the workspace import API (RAW, overwrite); sha256 read-back matched.
6. Replaced the empty `genie_spaces: {}` map in `resources/genie_agents.yml` with one entry (template shape). No placeholder agent file existed.
7. `write_domain_manifest(plans, 'docs/domain_manifest.yml')`: one domain, 3 subdomains (customer, sales, supply) all pointing at the single agent. This is a **proposal**; domain creation is owner opt-in (`domain_creation` mode suggest).
8. README render step: `geniespace render agents .rendered --params ../docs/registration/resolved_target.json --check` (run in-process; the subprocess form failed notebook auth): target schema and 3 identifiers resolve, rc 0. `.rendered/` is gitignored and not committed.

## Checks

| Check | Result | Detail |
| --- | --- | --- |
| validate_space | pass | [] (re-run on the file read back from disk) |
| max views per agent | pass | 3 <= 30, all registered |
| tokenized | pass | no literal catalog, schema or warehouse id in the committed file |
| render --check | pass | schema + 3 identifiers resolve; no unresolved tokens in rendered copy |
| example SQL EXPLAIN + execute | pass | 2/2 EXPLAIN without planning error; both executed SUCCEEDED (48 rows each) on the dev warehouse |
| bundle validate --strict (ontology-genie-agents, dev) | pass | Validation OK |
| docs/domain_manifest.yml exists | pass | |
| docs/previews/query_time_joins.md | skipped | not in this session's manifest owned_paths (see conflict) |

## Conflict (manifest vs plan)

Plan 08 task 4b and its Owned Paths list `docs/previews/query_time_joins.md`, but the manifest `owned_paths` for session 08 do not include it. Manifest wins (guardrail 3/7), so the file was not written; the examples it would list are the two above (`customer_activity_to_supplier_coverage_on_franchise`, `sales_to_supplier_coverage_on_franchise`). Request to owner: add the path to session 08 `owned_paths` in waves.json (or have the integrator run `benchmark.write_query_time_joins_md('.', examples, 'bakehouse_retail_sales')`).

## Files written

* ontology-genie-agents/agents/bakehouse_retail_sales_agent.geniespace.json
* ontology-genie-agents/resources/genie_agents.yml
* docs/domain_manifest.yml

## Notes for later sessions

* 08c: single agent, so the router step should end with the one-line skip note.
* 09: render with the same command; the agent's genie_spaces key is `bakehouse_retail_sales_agent`.
