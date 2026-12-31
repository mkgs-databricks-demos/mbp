# Build 8 Benchmark and Tuning Integrity: Unknowns

Matthew Giglia | Field Engineering
Version: 0.1-draft | Date: 2026-12-31 | Status: research notes for build 8

## Field findings

* Chat mode scored below Agent mode on the same agent; the benchmark API ran Chat only when build 2 checked, so the tuning curve was Chat while users chose Agent mode.
* Teams wanted one shared harness and rubric across use cases, and a hand-off to business testers with sign-off.
* No guidance on benchmark size or when to stop tuning beyond the asymptote rule.

## Known facts

* Benchmarks hold up to 500 questions per agent and run in Chat or Agent mode (Agent is the UI default); an LLM judge rates each response Good or Bad. The mode is chosen per run.
* Chat mode cannot use sub-agents or MCP connectors, so routing can only be scored in Agent mode.

## Unknowns

| # | Unknown | Proposed probe |
|---|---|---|
| 8-U1 | Does the eval-runs API now accept Agent and Flash (refused in December 2026)? | Re-probe each build; `run_eval(execution_mode=...)` already supports it |
| 8-U2 | Is the LLM-judge Good/Bad comparable with the SDK's SQL-result scoring? | Score one run both ways; report both side by side |
| 8-U3 | Benchmark size and stopping guidance | Use accuracy history from builds 1-2 to fit a rule: minimum questions per metric view, stop when holdout gain < 1 point over 2 iterations |
| 8-U4 | Observation 25 spike: source-table ground truth with a metric-view-vs-source row-equality gate | Spike on the public bakehouse sample |
| 8-U5 | Success questions as a required input: format and minimum count | YAML list with owner, priority and expected answer source |

## Sources

* Test and monitor a Genie Agent: https://learn.microsoft.com/en-us/azure/databricks/genie-agents/monitor/
* Genie Agents concepts (modes): https://learn.microsoft.com/en-us/azure/databricks/genie-agents/concepts/
* `docs/plans/build-3/REQUESTS.md` C7-C11; `docs/build-2-observations.md` rows 20-23, 25, 37, 38, 41
