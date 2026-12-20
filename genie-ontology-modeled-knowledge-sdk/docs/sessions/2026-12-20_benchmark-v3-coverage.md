# Session: Benchmark v3 — Coverage Expansion + Chat Eval

**Date:** 2026-12-20  
**Child project:** bakehouse2 (branch `genie-build-bakehouse2`)  
**SDK version:** 0.2.2  
**Preceding session:** 2026-12-20_sdk-0.2.2-chain-tokens.md  

## Context

Following child run 557758343291315 (verdict BUILD_PASSED at iteration 6; Chat 125/134, Chat-rerun 122/134, Agent 132/134, Flash 132/134), three benchmark defects were corrected in v2 (a-008, x-054, b-054). Two additional questions (x-034, x-045) were identified as single-view questions incorrectly placed in cross_view.yml, and the coverage CLI reported three uncovered dimension/measure groups on the sales view (Unique Customers, Transactions per Customer, Units per Customer; Supplier Size/Continent/Ingredient; Has Supplier Record) and two on customer_activity (Franchise Name/City, Franchise Country/Size). This session creates benchmark version 3 to fix x-034 and x-045 and add five coverage questions.

## Changes Made

### x-034 (benchmark_version: 3)
- **Old question:** cross-view question asking for revenue and customer count by quarter across customer_activity and sales views
- **New question:** `"By quarter, what were total sales revenue and unique customer count?"` — single-view on `mv_bakehouse_retail_sales_sales`
- **Rationale:** x-034 is answerable entirely from the sales view (Gross Sales Revenue + Unique Customers by Transaction Quarter Label). Moving it out of cross_view.yml to a single-view question removes false cross-view pressure. Cross-view count drops from 54 to 53.
- **Expected SQL:** `SELECT \`Transaction Quarter Label\`, MEASURE(\`Gross Sales Revenue\`) AS revenue, MEASURE(\`Unique Customers\`) AS unique_customers FROM ... GROUP BY ALL ORDER BY \`Transaction Quarter Label\``
- **Verified answer:** 2024-Q2 → revenue 66471, unique_customers 300 (5 quarters × 1 row each)

### x-045 (benchmark_version: 3)
- **Old formulation:** asked for a percentage (0–100 scale); judge answered in 0–1 fraction and was marked wrong
- **New question:** `"...what fraction (between 0 and 1) have a supplier on file?"` — reworded to expect a 0–1 value
- **Rationale:** Chat answered `0.5555...` correctly on two separate runs; judge inconsistency caused wrong judgement. Owner correction aligns expected answer with the actual SQL result.
- **Expected SQL:** unchanged (MEASURE(`Supplier Coverage`) returns fraction 0–1)
- **Verified answer:** 0.5555555555555556 (5 of 9 stores)

### a-027 (new, benchmark_version: 3)
- **Question:** `"How do active customers break down by franchise country and store size?"`
- **View:** `mv_bakehouse_retail_sales_customer_activity`
- **SQL:** GROUP BY `Franchise Country`, `Franchise Size` ORDER BY both
- **Verified:** 19 rows; first = Australia / L / 115
- **Coverage closed:** Franchise Country, Franchise Size dimensions on customer_activity

### a-028 (new, benchmark_version: 3)
- **Question:** `"Which franchise stores had more than 72 active customers? List the store name and city."`
- **View:** `mv_bakehouse_retail_sales_customer_activity`
- **SQL:** HAVING MEASURE(`Active Customers`) > 72 ORDER BY active_customers DESC, `Franchise Name`
- **Verified:** 4 rows — Chiba Chews (76), Sweet Temptations New Orleans (76), Aomori Appetites (74), Butter Babies Miami (73). Ties at 76 handled by name tiebreak. 5th store at 72 (Sweet Temptations Seattle, The Crumbly Nook Sydney) cleanly excluded.
- **Coverage closed:** Franchise Name, Franchise City dimensions on customer_activity

### b-055 (new, benchmark_version: 3)
- **Question:** `"On average, how many transactions per customer and units per customer were there across all sales?"`
- **View:** `mv_bakehouse_retail_sales_sales`
- **SQL:** `SELECT MEASURE(\`Transactions per Customer\`) AS txns_per_customer, MEASURE(\`Units per Customer\`) AS units_per_customer FROM ...`
- **Verified:** txns_per_customer = 11.11, units_per_customer = 73.8566...
- **Coverage closed:** Transactions per Customer, Units per Customer measures on sales

### b-056 (new, benchmark_version: 3)
- **Question:** `"Which supplier ingredient drove the most revenue from stores that have a supplier on file?"`
- **View:** `mv_bakehouse_retail_sales_sales`
- **SQL:** WHERE `Has Supplier Record` = 'Yes' GROUP BY `Supplier Ingredient` ORDER BY revenue DESC
- **Verified:** 27 rows; cacao first at 2790, cocoa butter second at 2514 (no tie at top)
- **Coverage closed:** Supplier Ingredient, Has Supplier Record dimensions on sales

### b-057 (new, benchmark_version: 3)
- **Question:** `"Break down revenue by supplier continent and size for stores that have a supplier on file."`
- **View:** `mv_bakehouse_retail_sales_sales`
- **SQL:** WHERE `Has Supplier Record` = 'Yes' GROUP BY `Supplier Continent`, `Supplier Size` ORDER BY both
- **Verified:** 16 rows; Africa / M first
- **Coverage closed:** Supplier Continent, Supplier Size dimensions on sales

## Benchmark Set v3 Summary

| Property | v1 (baseline) | v2 | v3 |
|---|---|---|---|
| Total questions (non-chain) | 134 | 134 | 139 |
| Chains | 8 (24 turns) | 8 (24 turns) | 8 (24 turns) |
| Cross-view | 54 (40.3%) | 54 (40.3%) | 53 (38.1%) |
| Tuning split | 101 | 101 | 114 |
| Holdout split | 33 | 33 | 33 |
| Coverage exit | 1 (3 problems) | 1 (3 problems) | 0 ✓ |
| frozen_changes | [] | [] | [] |
| Max group_a id | a-026 | a-026 | a-028 |
| Max group_b id | b-054 | b-054 | b-057 |

All new questions have `benchmark_version: 3` with version_reason. Coverage exit 0 confirmed before deploy.

## Deployment

- Rendered: `geniespace render --params docs/registration/resolved_target.json agents/ .rendered/` exit 0, 139 benchmarks
- Bundle validate: OK
- Bundle deploy `--target dev`: 1 changed (`genie_spaces.bakehouse_retail_sales_agent`), 1 unchanged (dashboard skipped)
- Space `01f1fbd4a723131597ab3ba313b0fddd` now has 139 benchmark questions

## Eval Runs

| Run ID | Mode | Questions | Status |
|---|---|---|---|
| 01f1fc4d442e16fca0f7a40f9729f934 | CHAT | 139 | DONE 08:38 UTC, 133/139 |
| 01f1fc4db5021ffaa39f7b982a5c91ff | FLASH (assumed: user started Flash first) | 139 | DONE, 138/139 (user, UI) |
| 01f1fc4e16fb1ad19c2835be7356bf6c | AGENT (assumed) | 139 | DONE, 137/139 (user, UI) |

The eval-runs API does not echo the mode, so the Flash/Agent labels follow the order the user started them.

### Chat v3 score (Genie judge, non-chain questions)

| Slice | v3 Chat | v1 Chat (it6 / rerun) |
|---|---|---|
| All | 133/139 (95.7%) | 125/134, 122/134 |
| Tuning | 103/106 (97.2%) | 95/101 (94.1%) |
| Holdout | 30/33 (90.9%) | 30/33 (90.9%) |
| Cross-view | 51/53 (96.2%) | 50/54 (92.6%) |

### Mode matrix on v3

| Slice | Chat | Flash | Agent |
|---|---|---|---|
| All | 133/139 (95.7%) | 138/139 (99.3%) | 137/139 (98.6%) |
| Tuning | 103/106 (97.2%) | 106/106 (100%) | 104/106 (98.1%) |
| Holdout | 30/33 (90.9%) | 32/33 (97.0%) | 33/33 (100%) |
| Cross-view | 51/53 (96.2%) | 53/53 (100%) | 52/53 (98.1%) |
| Wrong | a-012, b-014, b-031, b-056, x-052, x-054 | b-025 | a-024, x-024 |

No question is wrong in more than one mode. Flash and Agent differ by one question (noise). The Chat gap narrowed from about 7-10 questions on v1 to 4-5 on v3, mostly because the v2/v3 corrections removed benchmark defects.

`splits.json` lists the 8 chain ids too (counts 114 tuning / 33 holdout include them); the non-chain tuning split is 106.

Wrong on Chat v3: a-012 (holdout), b-014 (tuning), b-031 (holdout), b-056 (tuning), x-052 (holdout), x-054 (tuning).

* **b-056 is a v3 authoring defect.** The question asks which ingredient drove the most revenue; Genie answered with `LIMIT 1` (cacao, 2790), which is correct, but the expected SQL returns all 27 ingredients. This is the unrequested-rows case of observation 22. Proposed fix (needs owner approval, then redeploy): add `LIMIT 1` to the expected SQL (no tie: cacao 2790, cocoa butter 2514), or reword to "Rank supplier ingredients by revenue...".
* Flash and Agent both judged b-056 correct, so the judge is inconsistent on it too; the expected SQL should still be fixed.
* b-014 and x-054 were also wrong on earlier runs; a-012, b-031, x-052 are in the known Chat noise band (about 3 questions run to run).

## Build-3 Items Identified

1. **Tie-check for LIMIT/filter questions** — before committing a question with `> N` threshold, verify no tie at the cutoff using `= N` probe (a-028 required manual tie-check; automate). Add to authoring checklist in SKILL.md.
2. **Coverage must pass before baseline** — the v1/v2 coverage exits with 3 problems indicate the baseline was cut before coverage was enforced. Add `coverage exit 0` as a gate in the build (or document as a pre-baseline check). Currently exit 1 on coverage does not block the build.
3. **Unrequested expected columns** — x-034 v2 and b-054 v2 were corrected because the expected SQL returned more columns than the question asked for. Add an authoring lint: flag questions where SELECT columns don't match what the question text implies.
4. **Cross-view questions answerable from one view** — x-034 and x-054 were in cross_view.yml but answerable from a single view. Add a coverage check: for each cross_view question, verify it references ≥ 2 views in its tags.
5. **Per-question agent-mode runner** — responses endpoint supports FLASH/STANDARD via `execution_mode`; a per-question runner (not bulk eval run) was prototyped in the mode-matrix session. Generalise into the SDK for targeted debugging of failing questions.

## Open Items Carried Forward

- Splits.json `benchmark_version` now 3; new questions assigned to tuning split (5 new = 5 tuning).
- Devin child session devin-0feb2c45bc8f4a598a49de575d3c7f7f used 3/16 repairs; run BUILD_PASSED.
- Main build waves 2-18/2-19 still blocked on P2-5 (user go-ahead needed).
- Chain tuning: 3/8 chains correct on Chat; context carry-over still a priority for iteration 7.
- SDK design doc docs/design/tuning-cross-validation.md (38981cd) documents k-fold cross-validation for the tuning/holdout split — implement in build 3.
