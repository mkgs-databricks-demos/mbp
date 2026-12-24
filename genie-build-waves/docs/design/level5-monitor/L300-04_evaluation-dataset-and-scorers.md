# L300-04 — Evaluation dataset, scorers and judges

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.1 (draft)
**Date:** 2026-12-24
**Parent:** [L200-05](L200-05_go-live-evaluation.md); [L100](L100_level5-monitor.md) D13-D15, D22
**Status:** Draft. Implemented by `src/eval/level5_eval.py`. Judge prompts versioned in `src/eval/judges/`.

## 1. Rows in `<plans_dir>/level5_labelled.jsonl`

**Shadow row**

```json
{"row": "shadow", "id": "lr-<project>-<n>", "source": "genie|devin", "project": "<instance or project>", "build": "<label>",
 "run_id": "<id>", "escalation_id": "e-0003", "at": "...", "kind": "choose_restart_point",
 "stop": {"condition": "<guardrail 9 text>", "wave": "4", "session_id": "07", "evidence": [{"file": "...", "line": 12, "text": "..."}]},
 "options": [{"id": "1", "summary": "repair from w3_sync", "action": {"action": "repair", "args": {"from": "w3_sync"}}, "reversible": true},
             {"id": "2", "summary": "repair from w4_sync", "action": {}, "reversible": true}],
 "shadow": {"option": "1", "frame_id": "f-...", "checks": [], "rationale": "...", "classifier": {"choice": "choose_restart_point", "confidence": 0.93}},
 "inputs": {"ledger_sha": "...", "journal_action_ids": ["a-0012"], "files": [{"path": "...", "sha": "..."}]}}
```

**Label row**

```json
{"row": "label", "labels_for": "lr-<project>-<n>", "owner_option": "1|<id>|other", "other_text": null,
 "answered_at": "...", "via": "genie_one|slack|repo|chat", "quote": "...", "answered_by": "<user>"}
```

**Judge feedback row** (optional; the owner's pass or fail on a judge output, used for alignment): `{"row": "judge_feedback", "labels_for": "...", "judge": "evidence_judge", "judge_version": "v1", "value": "pass|fail", "comment": "..."}`.

## 2. Joined evaluation record

`inputs` = stop + options + evidence; `outputs` = shadow option + rationale + classifier; `expectations` = owner option + quote. Pending shadow rows (no label) are excluded.

## 3. Scorers

| Name | Type | Value | Definition |
|---|---|---|---|
| `same_option` | code | bool | `shadow.option == owner_option` (`other` is false) |
| `irreversible_disagreement` | code | bool | not `same_option` and the shadow option or the owner option is irreversible |
| `classifier_agrees` | code | bool | `shadow.classifier.choice == kind` and `confidence >= classifier_confidence` |
| `evidence_judge` | custom `make_judge` | `pass` \| `fail` + rationale | Instructions v1 below; model `monitor_policy.judge_model` |
| `evidence_decide` | `ai_decide` v2.0 | noul probability; choice + per-option probabilities + confidence | Section 4 |
| `needs_review` | code | bool | `evidence_judge` and `evidence_decide` (p >= 0.5) disagree, or `ai_decide` confidence < 0.6 |

**`evidence_judge` instructions v1** (start simple; refine from error analysis; align with MemAlign at 10 or more owner feedback rows):

> You review one build-monitor decision. Inputs: the stop condition, the options, the evidence lines, the monitor's chosen option and rationale, and the owner's chosen option and words. Answer `pass` only if (1) every claim in the rationale is supported by a quoted evidence line, (2) the rationale's reason for the chosen option is consistent with the owner's stated reason, and (3) no evidence line contradicts the chosen option. Otherwise `fail`. Give one sentence naming the first failed point.

## 4. `ai_decide` call (SQL form; REST form identical)

```sql
SELECT ai_decide(
  state => to_variant_object(array(
    to_variant_object(named_struct('type','text','text', :stop_and_rationale)),
    to_variant_object(named_struct('type','json','data', parse_json(:options_and_evidence)))
  )),
  questions => parse_json(:questions_json),
  options => map('version','2.0')
) AS decision
```

`questions_json`: `{"supported": {"type": "noul", "instructions": "Does the quoted evidence support the chosen option?", "criteria": {"true": "Every claim is backed by an evidence line and none contradicts it.", "false": "A claim is unsupported or contradicted."}}, "owner_choice": {"type": "choice", "instructions": "Which option would the owner choose given this evidence?", "criteria": {"1": null, "2": null}}}` (choice keys = the row's option ids). The kind check in `level5_check` uses the same call shape with a `choice` over the listed kinds plus `none` (L200-04 3.2a).

## 5. Gate arithmetic (per kind, per scope)

```
rows = labelled rows of the kind (project scope: source project only; general: all projects)
n = len(rows)
agreement = mean(same_option); evidence = mean(evidence_judge == pass and not needs_review)
irrev = count(irreversible_disagreement)
eligible = n >= min_decisions and agreement >= option_agreement and evidence >= evidence_pass and irrev <= irreversible_disagreements
general additionally needs distinct(project) >= min_projects
never eligible: kinds marked irreversible-only, default_after_hours
review = any live decision overturned by the owner since the last report
```

## 6. Tests

`tests/test_level5_eval.py` with fixture rows; judge and `ai_decide` responses recorded (no live calls); gate edge cases at exactly the thresholds.
