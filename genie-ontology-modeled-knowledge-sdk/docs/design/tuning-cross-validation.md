# Tuning Cross-Validation (draft, build 3)

Status: **draft for owner review**, 2026-12-20. Extends [tuning-protocol.md](tuning-protocol.md) (holdout, asymptote, MV-first). Nothing here is implemented. Source: build-2 observations 18 and 19 and the P2-5 child run.

## Problem

The protocol has one guard against overfitting: a fixed 20% holdout (`HOLDOUT_SHARE`, hash of the question id), checked by `HOLDOUT_TOLERANCE_PP` at the asymptote. In the build-2 child that guard was thin and late:

* The holdout was 33 questions, so one question is 3.0 pp. Two Chat runs of the same final agent differed by 3 questions of 134 (125 vs 122, Genie's judge), so some answers flip between runs without any change; on a 33-question holdout a move of one or two questions (3-6 pp) may be just that.
* The only overfitting signal came after the fact: iteration 4's agent instruction raised tuning accuracy and cost 6.1 pp of holdout. Iteration 5 had to spend itself reverting it.
* Every tuning failure is triaged, so the tuning-split accuracy rises partly because the questions it measures are the ones being fixed. There is no out-of-sample number inside the tuning split.

Classical k-fold cross-validation trains k models. Here there is one agent context that every edit changes globally, so the useful form is a rotating blind fold: each iteration, one fold's failures are withheld from triage, and its accuracy after the edits estimates how well those edits generalize.

## Constraints (verified 2026-12-20)

* The eval-runs API runs Chat mode only (Agent and Flash: "not yet supported for benchmark evaluation runs"); Agent and Flash runs come from the UI, or per question through `POST /api/2.0/genie/agents/{id}/responses` with `execution_mode` `STANDARD` or `FLASH`.
* `benchmark_question_ids` limits a run to named questions; they must be benchmarks in the agent, at most `MAX_SPACE_BENCHMARKS` (500). Benchmarks do not change the agent's answers (each runs as a new conversation), so the whole set can stay loaded.
* Two small Chat runs on one agent can run at the same time. Two full-size concurrent runs are untested.
* One full run scores every question, so folds are labels on one run. Cross-validation needs no extra evaluation runs.

## Design

### Three tiers

| Tier | Share | Assigned by | Seen by triage | Purpose |
|---|---|---|---|---|
| Lockbox holdout | 20% (as today) | hash of id, never changes | never per question | final generalization number; asymptote holdout check |
| Blind fold | 1 of K folds of the tuning pool, rotating | iteration number mod K | not in the iteration it is blind | per-iteration out-of-sample estimate |
| Triage folds | the other K-1 folds | | yes | failures drive the tuning plan, MV-first |

K by benchmark size (owner decision, 2026-12-20): **K = 3 below 250 benchmark questions, K = 5 at 250 or more** (`fold_k(n)`, chains not counted). The build-2 child (134 questions, about 100 tuning) gets K = 3: folds of about 34, each blind twice in 6 iterations. K = 5 keeps folds of 40 or more at 250+.

### Fold assignment

* `assign_folds(questions, k=fold_k(n), stratify=("view_group", "type", "cross_view"))`: deterministic, from a second hash of the question id (independent of the holdout hash), balanced within each stratum so every fold has a similar mix of views, question types and cross-view questions.
* Recorded in `docs/tuning/splits.json` next to `splits` as `folds: {question_id: 0..K-1}` and `fold_k`. Changing K or the strata is a new `benchmark_version` (the frozen-benchmark rule applies; the asymptote window restarts).
* Follow-up chains are not folded (owner decision, 2026-12-20); they get a holdout minimum instead (next section). Fold them once a benchmark has about 30 chains; then folds go by chain id and a chain is blind as a whole.

### Chain holdout minimum

The hash split can leave every chain in tuning: the build-2 child's 8 chains have holdout hashes 0.282 to 0.829, all above `HOLDOUT_SHARE` (0.2), so none was held out and no chain fix had an out-of-sample check. Context carry-over failures are likely to be fixed in the agent instructions, the layer that overfit in iteration 4; build 2 has no chain fixes yet to confirm this.

* Minimum holdout chains `chain_holdout_min(n)`: 0 for 1 chain, 1 for 2-3, `max(2, ceil(n / 4))` from 4 (4 and 8 chains: 2; 12: 3; 20: 5; 30: 8).
* `assign_splits` applies it after the hash split: chains with an explicit YAML `split` keep it and count toward the minimum; if the holdout still has fewer chains than the minimum, the tuning chains with the lowest holdout hash move to the holdout until it is met. Deterministic, and it never moves a chain from holdout to tuning.
* The child would get `x-c02` and `x-c01` (the two lowest hashes, 0.282 and 0.368) in the holdout and keep 6 tuning chains.
* Holdout chains are numbers-only, like the rest of the lockbox. Their accuracy (chains and turns) is reported apart from the single-question holdout, never pooled: chains are scored through the conversation API with the SDK's row judge, single questions by Genie's judge. With 2 chains one chain is 50 pp, so they are reported, not gated.
* Changing a project's chain splits is a new `benchmark_version` (the asymptote window restarts). Apply it from a run's baseline (plan 11), never mid-run; the build-2 child keeps its splits for run 1.

### Per iteration (plan 12)

1. Blind fold `b = (iteration - 1) mod K` (baseline: no blind fold).
2. The tuning plan lists failures from the triage folds only. `write_iteration_md` and the plan writer receive the blind fold's results as counts, never as question-level failures; the lockbox stays numbers-only, as the skill already requires ("Holdout is blind").
3. One Chat evaluation run of every question, scored once and reported by tier.
4. History entry adds `blind_fold`, `triage` and `blind` blocks (`n`, `correct`, `accuracy`) and `generalization_gap_pp` = triage-fold gain minus blind-fold gain since the previous iteration.

### Stop and guard rules

* Asymptote: unchanged (tuning-split gains over the window, holdout within tolerance).
* Overfit guard (new): if `generalization_gap_pp` exceeds `OVERFIT_GAP_PP` (start at 10 pp: about 3 questions in a 34-question fold at K = 3) and the iteration changed the agent layer (steps 9-10), the next plan's first action is to revert or narrow that change, as plan 05 did by hand in build 2. This turns the skill's existing rule (a falling holdout while the tuning split rises is overfitting: revert the latest agent-layer changes first) into a number checked every iteration. It is a recorded required action, not a gate failure.
* Noise rule: a change of 3 questions or fewer at 134 questions (scale linearly) is reported as noise, never as a regression or a gain.
* Report intervals: Wilson 90% intervals for lockbox, blind and triage accuracy in `iterations/<kk>.md` and the tuning summary.

### Pooled out-of-fold estimate

Each question's accuracy in the first iteration where its fold was blind is an out-of-sample measurement. After K iterations, pooling those first-blind results over all folds gives an out-of-fold accuracy for the whole tuning pool, a larger sample than the lockbox. The tuning summary reports it next to the lockbox number.

## More than 500 questions (phase 2)

Folds are labels, so they do not need more than 500 benchmarks. Larger pools need one of these, in order of preference:

1. **Per-question runner:** an SDK runner on the conversation API (Chat) and the Agent-mode responses endpoint (Agent, Flash) with our row-based judge, like `run_benchmark`. No 500 limit; bounded by Genie rate limits; scores differ from Genie's judge, so never mix the two in one curve.
2. **Benchmark set rotation:** the loaded set = lockbox + blind fold + a sample of triage folds, at most 500, swapped by redeploying the agent per iteration. Untested: whether replacing benchmarks keeps earlier eval runs readable.
3. **Sharded identical agents:** the pool split across copies of the agent, each at most 500. Every tuning change has to deploy to every copy, and concurrent full-size runs must be verified first.

## SDK changes (build 3)

* `benchmark.assign_folds`, `fold_k(n)` (3 below `FOLD_K_THRESHOLD` = 250 questions, else 5), `OVERFIT_GAP_PP` (10.0); `score(..., folds=, blind_fold=)` with `triage` and `blind` blocks; `history_entry(..., blind_fold=)`; `generalization_gap`; Wilson intervals in `write_iteration_md`.
* `chain_holdout_min(n)` and the top-up step in `assign_splits`; `score_chains` reports `tuning` and `holdout` chain blocks.
* Plan 11 writes folds and the chain splits into `splits.json`; plan 12 and the `ontology-tuning` skill: triage-fold-only plans, the overfit guard, the noise rule.
* Tests: deterministic, stratified folds; the blind fold never appears in a plan's failure list; the gap is computed from the right iterations; the chain minimum for 1, 2, 3, 4, 8 and 30 chains, an explicit `split` counted and kept, the lowest-hash chains topped up, no chain moved from holdout to tuning; replaying the build-2 child history flags iteration 4.

### Blind fold and Genie Code benchmark analysis

Owner decision, 2026-12-20: the blind fold is hidden from benchmark analysis by construction, not by instruction.

* Build sessions receive blind-fold and lockbox results as counts only, and never run Genie Code's benchmark analysis (UI "Analyze a benchmark run") on a full evaluation run: it reviews the whole run, blind fold included. If a session wants that analysis, it runs it on a triage-only run (`benchmark_question_ids` = the triage folds), at the cost of one more evaluation run.
* A blind-fold question may be tagged `benchmark_defect: <reason>` (that changes no agent context), but not fixed until its fold is a triage fold again; at K = 3 that is at most 2 iterations later.
* The owner may analyze any run by hand. The iteration file then records `owner_analysis: <run id>, blind fold seen` and the blind-fold accuracy of that iteration is marked contaminated and left out of the pooled out-of-fold estimate.

## Open questions

* Mode: folds are scored in Chat (the only API mode); an Agent or Flash comparison at the end uses the same tiers.

## Validation before adoption

* Replay the build-2 child `accuracy_history.json` with folds assigned after the fact, to check the guard would have flagged iteration 4. This only approximates the design: those plans saw every failure.
* Run the design in child run 2 (previews on) and compare the blind-fold curve with the lockbox.
