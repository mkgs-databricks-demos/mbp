# Session 72: Run Kit Plans, README and Recommendations Wave (B7, B11, B27, B39, B40)

## Scope
Run kit plan text and README for every build-2 change not already written by its feature session, plus the new recommendations plan `19_preview_recommendations.md` and the local metric view backlog template (B27).

## Context
* [REQUESTS B27](REQUESTS.md#b27-recommendations-wave-and-local-metric-view-suggestions), [B7](REQUESTS.md#b7-pre-deploy-guard-against-another-projects-bundle-state), [B11](REQUESTS.md#b11-uc-skills-load-by-id-in-unattended-child-sessions), [B39](REQUESTS.md#b39-benchmark-defect-review-and-re-baseline), [B40](REQUESTS.md#b40-scaffold-and-pages-gaps-from-a-consumer-project-build) item 2.
* Session 71 (same wave) owns `templates/run/waves.json` and `INDEX.md`; use the plan file names in its plan.
* Do not rewrite plan content the feature sessions wrote; only add B7 / B11 / B39 / B40 text and fix cross-references.

## Tasks
1. Deploying plans (06, 09, 11-13, 20): run `setup_project.deploy_guard` on `bundle plan` JSON before deploy (B7).
2. Skill id text in every plan that loads a skill (B11: id format and the `check_prereqs` probe).
3. Plans 11 and 12: the owner request point for benchmark corrections (B39).
4. New `templates/run/plans/19_preview_recommendations.md` and `templates/run/recommendations/local_mv_backlog.md` (template rows per B27).
5. `templates/run/README.md`: the scaffold commit is the owner's and must precede the first build (B40 item 2); preview modes; `templates/run/PROJECT_MEMORY.md` "Preview features" section.

## Acceptance Criteria
- [ ] Every plan referenced by the run kit exists and every deploying plan names the guard (gate check `run_kit_plans`).

## Owned Paths
- `templates/run/plans/**`, `templates/run/README.md`, `templates/run/PROJECT_MEMORY.md`, `templates/run/recommendations/**`

## Dependencies
- Sessions 51, 57-70.
