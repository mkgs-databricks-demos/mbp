# L200-H — Tuning Engine

Matthew Giglia | Databricks Field Engineering
Version: 0.2 | Date: 2026-12-24 (v0.1-draft 2026-11-24; build 2 changes below)

**Parent:** [L100 — Genie Ontology Modeled Knowledge SDK](L100-genie-ontology-modeled-knowledge-sdk.md)
**Wave:** Wave 8

## Scope

This component generates and executes a tuning plan following the core principle: **tune the metric views first, not the agent**.

### Tuning Plan Structure

#### Phase 1: Metric View Tuning (Priority)

| Check | Action |
|---|---|
| Synonym coverage | Are synonyms comprehensive enough for natural language? |
| Comment clarity | Do comments explain business logic clearly? |
| Display name quality | Are display names business-friendly? |
| Edge cases | Null handling, zero denominators, time zone boundaries |
| Filter accuracy | Do filtered measures match business intent? |
| Missing measures | Would common questions need measures that don't exist? |

#### Phase 2: Agent Tuning (Minimal — Avoid Overfitting)

- Add text instructions ONLY for genuinely ambiguous terms
- Add example SQLs ONLY for complex multi-step queries the agent consistently gets wrong
- Do NOT add instructions that duplicate MV comments/synonyms
- Do NOT add example SQLs for straightforward single-MV queries

#### Phase 3: Benchmark Questions

- Generate 10–20 benchmark questions per agent from domain research
- Run benchmarks via the Genie conversation API
- Evaluate accuracy: correct SQL, correct results, correct interpretation
- Iterate on MV definitions (not agent instructions) for failures

### Output

- `docs/tuning/tuning_plan.md` — the plan with specific actions per MV and agent
- `docs/tuning/benchmark_results.md` — benchmark question results and accuracy scores
- Updated metric view YAMLs (synonyms, comments, measures)
- Updated `.geniespace.json` (only if Phase 2 changes are needed)

## Build 2 Changes (SDK 0.2.x)

The full protocol is in [tuning-protocol.md](tuning-protocol.md). Build 2 added, in `benchmark.py`:

* **Cross-view category (B24).** Questions that span metric views, scored apart from single-view accuracy; run kit session 10c authors them.
* **Follow-up chains (B38).** `type:followup` questions are chains of 2-4 turns asked in one conversation; recorded apart from the gated accuracy.
* **Benchmark versions (B39).** History entries carry `benchmark_version`; only the latest version enters the asymptote window, so the window restarts on a new version.
* **Scoring on result rows (B36).** Evaluation runs are scored by re-running result rows, with a configurable evaluation timeout ([session 59](../sessions/2026-12-15_w2-5-59-eval-scoring-and-timeout.md)).
* **KPI agreement (B28).** Each dashboard KPI tile (counter tagged `tile:<widget name>`) has one question; gate `kpi_agreement` compares the tile value with the Genie answer ([L200-I](L200-I-companion-dashboard.md)).
* **Routing benchmarks (B32).** Routing questions name `expected_subagents` (`single`, `multi`, `negative`); failures are `not_observed`, `missed_subagent`, `extra_subagent`, `routed_negative`, tuned in the order metric views, subagent metadata, parent instructions. Gate `routing_benchmark` ([L200-M](L200-M-genie-subagent-router.md)).

TPC-H on benchmark v2: tuning 93.2%, holdout 91.3%, cross-view 90.5%, KPI agreement 7/7 ([session 77](../sessions/2026-12-18_w2-15-77-tpch-evaluation-v2-run2.md)).

## Dependencies

- L100 system-level patterns (governance, observability, security, error handling)
- Previous waves' outputs (see L100 wave descriptions)

## Open Questions

_To be resolved during L200 detailed design._

## Testing Strategy

_To be defined per component._

## Deployment

Deployed as part of the Genie Build Waves pipeline. See L100 for the overall orchestration model.
