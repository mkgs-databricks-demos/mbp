# Session 18: Independent Report Simulation

## Scope
An evaluation independent of tuning: simulate 4-5 analyst reports for `{{domain_name}}`, each as 8-15 turns in one Genie conversation, graded against ground-truth SQL written before the report is run. Read-only; no deploys. Do not read `docs/tuning/**` or any agent instructions.

## Context
* Inputs allowed: `docs/research/**`, `docs/semantics/**`, `docs/data_profiles/**`, `docs/deployment/deployment_results.md` (space ids), source tables from `docs/inputs_report.md`.
* Ground truth runs over the source tables, not the metric views.
* Target overall score 80%, recorded, not gated: a lower score becomes a backlog item.
* Personas and their slices come from the `## Persona slice list` in `docs/research/02_kpi_definitions.md` (B37): every report uses at least one time grain (quarters and months as `yyyy-Qn` / `yyyy-MM`), one geography and one party slice from that list, and asks a KPI follow-up that keeps or changes its basis (for example quantity vs lines), so dimension coverage gaps and basis drift show up here and not first in production.

## Tasks
1. Write 4-5 report personas in `docs/evaluation/personas.md`, each with 8-15 planned turns.
2. For every turn, write a ground-truth SQL file under `docs/evaluation/ground_truth/`, run it read-only, and record its state and the write time.
3. Run each report as one Genie conversation (`start_conversation_and_wait`, then follow-ups), recording the run time.
4. Grade each turn against its ground truth and write `docs/evaluation/report_simulation_results.md` with per-turn grades, per-report scores and an overall score.
4b. Add a `## Failure themes and likely fix layer` table: one row per theme with its turns and the likely fix layer, metric view first (missing dimension, missing quarter/month label, basis not named), then glossary, then agent. A later tuning session triages these MV-first (`ontology-tuning` section 10a); this session fixes nothing.
5. State in the session summary that no tuning file and no agent instructions were read.

## Acceptance Criteria
- [ ] 4-5 reports, 8-15 turns each, one conversation per report.
- [ ] Every ground-truth file predates its report run and ran `SUCCEEDED`.
- [ ] Every report uses a time grain, a geography and a party slice from the persona slice list, and the results file has the failure themes table with a fix layer per theme.

## Owned Paths
- `docs/evaluation/**`

## Dependencies
- Session 17: the tuned agents.
