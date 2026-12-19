# 2026-12-19 w4b-08c Sub-agent Router Curation (bakehouse_retail_sales)

Session 08c, wave 4b, mode edit (allow_execute), run 872999132933741 (job 666197277893038), continuation 0. Owner authorizations: none beyond session scope. None were needed.

## Skip note

Router skipped: `subagents_mode` resolves to `off` (requested `off`, source `override`), and session 08 planned a single agent (`bakehouse_retail_sales_agent`). No router file, no `genie_spaces` router entry, no `docs/previews/subagents.md`.

## Evidence

* Branch check (Repos API, read-only): Git folder `mbp-bakehouse2` on `genie-build-bakehouse2` at `0fe6c41`, the same as `wave_4b_sync.json`.
* `subagents.subagents_mode(cfg, capabilities)` from SDK 0.2.1 (`mbp/genie-ontology-modeled-knowledge-sdk/src`, `__version__` 0.2.1) returned `{mode: off, requested: off, source: override, warnings: [], requests: []}`. I called it with the values in `sdk_config.json` and `docs/previews/capabilities.json` (probe `disabled`, C21). `regulated_domain` is not set.
* Session 08 (`2026-12-19_w4-08-agent-curation-sdk-0.2.1.md`): `plan_agents` returned 1 agent over 3 metric views. `ontology-genie-agents/agents/` holds only `bakehouse_retail_sales_agent.geniespace.json`.
* `ontology-genie-agents/resources/genie_agents.yml` has only the `bakehouse_retail_sales_agent` entry, so no router entry is needed.

## Skill source

The UC skill ids `hls_fde_dev.dev_matthew_giglia_ontology_sdk.genie_build_session_runner` and `...ontology_agent_curation` still return "skill file not found". The runner came from `mbp/genie-build-waves/src/skills/genie-build-session-runner/SKILL.md`. I did not need section 6 of the agent curation skill, because plan 08c task 1 stops when the mode is `off`.

## Finding

The SDK checkout in this build's Git folder (`mbp-bakehouse2/genie-ontology-modeled-knowledge-sdk/src`) has no `subagents` module, so it is older than 0.2.1. I used the `mbp` checkout (0.2.1) instead. Later sessions that import the SDK from source should use the installed wheel or the `mbp` checkout.

## Checks

| Check | Result |
|---|---|
| router_plan | pass: skip path (mode off, 1 agent), so there is no router file and this note records the skip |
| Router guidance free of data values; tokenized | pass: no router written |
| bundle validate --strict --target dev (ontology-genie-agents) | pass |
| bundle validate --strict --target dev (ontology-metric-views) | pass |

## Files modified

None, apart from this summary and the status file.

## Requests

* Owner: make the UC skills `genie_build_session_runner` and `ontology_agent_curation` load by their UC id for the build identity (session 08 also reported this).
