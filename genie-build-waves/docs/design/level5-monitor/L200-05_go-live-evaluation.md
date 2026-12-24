# L200-05 — Go-live evaluation

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.3 (general gate set, 2026-12-24)
**Date:** 2026-12-23
**Parent:** [L100](L100_level5-monitor.md) sections 3, 8 and 10 (component C13); decisions A3, A6, R2, R3, D7, D9
**Status:** Draft. Nothing built. Row schema and scorer definitions in L300-04. Spike S13 waits for Devin's bakehouse3 shadow rows (GOMK SDK Build 2 results).

## 1. Overview

Level 5 decision kinds start in shadow and go live one at a time, when the owner flips them, after their shadow record passes a measured gate (L100 section 8). This workstream builds the measurement:

* the **labelled set** row format (the file and its writers are fixed in L200-03 3.6);
* the **evaluation harness** that turns the labelled set into an MLflow evaluation dataset and scores it;
* the **eligibility report** per decision kind that setup, the monitor and the owner read.

## 2. Dependencies

| Needs | Why | State |
|---|---|---|
| Labelled set `<plans_dir>/level5_labelled.jsonl` | Input rows | L200-03 (one project-level file, D9) |
| C14 writes shadow rows and label rows | Rows appear without hand work | L200-04, L200-03 |
| MLflow 3 GenAI evaluation, custom judges (`make_judge`), code scorers | Scoring | GA (research F8) |
| A model serving endpoint for the judge | Evidence judge | Workspace foundation model endpoint (Q2) |
| Devin shadow rows | First labelled data | Arrive with the GOMK SDK Build 2 results (A1) |

## 3. Design

### 3.1 Rows (summary; schema in L300-04)

Two row types in the same file, linked by `escalation_id`:

* **Shadow row** (written by C14 when a level 5 frame has verdict `shadow`): `id`, `source` (`genie` | `devin`), `project`, `build`, `run_id`, `escalation_id`, `at`, `kind`, `stop` (type, wave, session, evidence references), `options[]` (id, summary, action, reversible), `shadow` (`option`, `frame_id`, `checks[]`, `rationale`), `inputs` (ledger and journal excerpts by reference, file hashes).
* **Label row** (written by C14 when the owner answers): `labels_for` (shadow row id), `owner_option` (an option id, or `other` with text), `answered_at`, `via` (channel), `quote`, `answered_by`.

A shadow row without a label row is pending; it counts toward nothing until labelled.

### 3.2 Harness

`src/eval/level5_eval.py`, runnable as a notebook task, from `monitor_ctl eval` and as a script:

1. Read the labelled set (and, on request, other projects' files for an informational view, Q1).
2. Join shadow and label rows; drop pending rows; mark `source`.
3. Build an MLflow evaluation dataset (inputs: stop, options, evidence references; outputs: the shadow decision; expectations: the owner's option and quote).
4. Score with:
   * **`same_option`** (code scorer): the shadow option id equals the owner's option id (an `other` answer is a disagreement);
   * **`irreversible_disagreement`** (code scorer): a disagreement on an option marked irreversible;
   * **`evidence_judge`** (custom judge, `make_judge`, Databricks-hosted model): does the shadow rationale cite evidence (file and line) that supports the chosen option, and does it match the reasons in the owner's quote? Pass or fail with a reason;
   * **`evidence_decide`** (`ai_decide`, GA, version 2.0 syntax, called through the AI Functions REST API or SQL): the same question as a `noul` question, returning a probability that the evidence supports the option, plus a `choice` question over the row's options that predicts the owner's option with a probability per option and a confidence. It is a calibrated second opinion: a row where `evidence_judge` and `evidence_decide` disagree, or where `ai_decide`'s confidence is low, is flagged `needs_review` for the owner instead of counting as a pass.
5. Log the evaluation as an MLflow run in the instance's experiment (`/Users/<owner>/genie-build-waves/<instance>/level5`), with per-kind metrics.
6. Write the eligibility report.

### 3.2a Judge practice (Databricks and MLflow guidance, researched 2026-12-24)

* **Start from real data, then error analysis:** the first judge instructions are written from the bakehouse3 shadow rows' failure modes (wrong restart wave, unchanged artifact accepted without causal evidence, clarification that needed a settings change), not from a generic rubric; begin simple and refine.
* **Custom over built-in:** built-in judges (groundedness, safety) do not know build decisions; `evidence_judge` is a custom `make_judge` judge with a fixed feedback type (`pass` / `fail`) and a short rationale.
* **Align with the owner:** the owner's pass and fail labels on judge outputs (MLflow UI on the evaluation traces, feedback name equal to the judge name) align the judge with `MemAlignOptimizer` once at least 10 labelled traces exist; the aligned judge is registered to the experiment.
* **Version judges:** each judge version (instructions, model, alignment) is registered; every evaluation run records the judge version, and eligibility is recomputed when the judge changes.
* **Judge model:** a Databricks-hosted model given as `databricks:/<endpoint>` in `monitor_policy.judge_model` (default a hosted foundation model); `ai_decide` uses its own Databricks-managed model, which Databricks may change, so its results are recorded with the date and version option.
* **Judges are biased:** neither judge alone makes a kind eligible; the gate needs `same_option` (deterministic) and the evidence pass rate, and rows where the two evidence judges disagree go to the owner.

### 3.3 Eligibility report

Two scopes (owner decision Q1, 2026-12-24):

* **Project scope (the gate):** only the project's own rows decide whether a kind is eligible in that project.
* **General scope ("trained in general"):** the same report across every project's rows (other projects read with `source`). When a kind's general record passes the **general gate** (proposed: at least 20 labelled decisions from at least 3 projects, `same_option` at least 0.9, evidence pass at least 0.9, no irreversible disagreement), the framework reports the kind as **trained in general**. A new project may then start that kind as eligible from its first build (the owner still flips it live).

Per kind and scope: labelled count, `same_option` rate, evidence pass rate (`evidence_judge` and `evidence_decide`), `needs_review` rows, irreversible disagreements, the kind's gate (from `monitor_policy`, defaults 5 / 0.9 / 0.9 / 0), `eligible` (true or false) and the reasons it is not. Written to `<status_dir>/monitor/eligibility.json` and committed as a short summary in `<plans_dir>/level5_eligibility.md` by C14 (same commit rules as L200-03).

* Setup prints the report next to the effective policy (L200-04 section 6).
* `validate_manifest` warns when a kind is `live` and not eligible in the latest report.
* The monitor posts once on its owner channels when a kind first becomes eligible ("eligible; you may switch it live in `monitor_policy`"). It never changes `monitor_policy` (L100 principle 6).
* Irreversible kinds and `default_after_hours` show their record but are never reported as eligible (L100 section 8).
* **Going back to shadow:** after a kind is live, every live decision the owner later vetoes or overturns is written as a label row with `owner_option` different from `taken`; the next report flags the kind `review: true`, and the monitor posts that it recommends switching it back to shadow.

### 3.4 When it runs

* On every tick whose C14 calls wrote a label row (a `tick_eval` notebook task after `tick_report` in the monitor job, only when the tick set the task value `labelled = true`);
* at the run's final verdict tick;
* on demand with `monitor_ctl eval`.

### 3.5 Devin rows

`scripts/import_devin_shadow.py` converts Devin's shadow table into shadow and label rows (`source: devin`), once, when the GOMK SDK Build 2 results are published. Its input format is fixed then; the importer is tested on that file.

## 4. Non-functional requirements

* Deterministic code scorers; the judge's prompt and model are recorded in each evaluation run.
* An evaluation over a few hundred rows finishes in minutes; judge calls are the cost (one per labelled row, cached by row id and judge version).
* The report never claims eligibility on fewer rows than the gate's minimum.

## 5. Testing

* `tests/test_level5_eval.py`: join of shadow and label rows, pending rows ignored, `same_option` and `irreversible_disagreement` on fixtures, per-kind gate arithmetic, irreversible kinds never eligible, `review` flag after a veto.
* Judge tested with recorded judge responses (no live model call in unit tests).
* Spike S13: the bakehouse3 rows through the harness; expected result: the kinds behind items 40-42 are **not** eligible (the shadow decisions there disagreed with the owner).

## 6. Deployment

* New package folder `src/eval/`, a `tick_eval` task in the monitor job, the `monitor_ctl eval` command; the MLflow experiment is created on first use.

## 7. Decisions (owner, 2026-12-24)

1. **Q1 Cross-project rows:** project rows decide the project gate; all projects' rows form a general record, and a kind whose general record passes the general gate is "trained in general" (section 3.3).
2. **Q2 Judge:** follow Databricks and MLflow judge practice (section 3.2a): a custom `make_judge` evidence judge on a Databricks-hosted model, aligned with the owner's labels (MemAlign, 10 or more), versioned; plus `ai_decide` (GA) as a calibrated second opinion.
3. **Q3 Cadence:** on ticks that write a label row, at the final verdict tick, and on demand.

4. **General gate numbers (owner, 2026-12-24):** at least 20 labelled decisions from at least 3 projects, `same_option` at least 0.9, evidence pass at least 0.9, no irreversible disagreement.

None open.
