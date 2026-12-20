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

## Benchmark Version 4 (b-056 fix) and Flash/Agent Review

**b-056 (owner-approved, version 4):** expected SQL now ends `LIMIT 1`; returns cacao 2790 (tie check: next cocoa butter 2514, almonds 2502). Set version 3 -> 4, `frozen_changes` [] against HEAD (all benchmark files, chains included), coverage problems []. `splits.json` benchmark_version 4 (splits unchanged). Agent JSON: one-line change, equal to `to_space_benchmarks`, formatting kept. Rendered (no tokens left), `bundle validate` OK, `bundle plan` 1 change (genie space only), `bundle deploy --target dev` deployment version 7; live space has 139 benchmarks and the new b-056 SQL. The v3 runs above used the old b-056.

**Flash miss (run 01f1fc4db5021ffaa39f7b982a5c91ff):**

* b-025 "How do sales per store compare by store country?" judged BAD (`EMPTY_RESULT`). Rerunning Genie's SQL returns the same 9 rows and values as expected; the only difference is that expected also returns Store Count, which the question does not ask for (observation 22 pattern). Benchmark defect candidate: drop Store Count or ask for it. Not changed (needs owner approval).

**Agent misses (run 01f1fc4e16fb1ad19c2835be7356bf6c), one root cause:**

* a-024 (lowest revenue per customer by state, at least 5 active customers): Genie grouped by Customer Country and State and answered Hawaii (Australia) 166; expected groups by state only and answers Mississippi 172.2 (Hawaii combined across countries: 7 customers, about 172.7).
* x-024 (spend by customer state at stores without a supplier): Genie grouped by country and state (131 rows) and said so in its answer; expected is state only (98 rows).
* Cause: 33 Customer State names appear under two Customer Countries in the source data (synthetic). The agent chose the finer grain.

## Benchmark Version 5 (state names repeat across countries)

**Owner decision:** Genie should not add a state name up across countries; it should break out by country and state, say the state name repeats, and let the user name the country in a follow-up. Fix in the semantic layer and the benchmark, not in Genie space instructions (instructions go against the SDK approach). The Agent-mode answers to a-024 and x-024 were the wanted behavior; the benchmark was wrong.

* **Benchmark v5:** a-008 now "Which 9 customer states ..." grouped by Customer Country + Customer State (at that grain ranks 3-9 tie at 5 active customers, so top 6 was arbitrary; top 9 ends at 5 vs 4); a-024 country + state (Hawaii, Australia, 166, 6 active customers; next 183.6); x-024 country + state (131 rows). Set version 5, `frozen_changes` [] against HEAD and v4, coverage ok (139 questions, 53 cross-view). `splits.json` benchmark_version 5 (splits unchanged).
* **Metric view:** `Customer State` comment in `mv_bakehouse_retail_sales_customer_activity` now says 33 names repeat under more than one Customer Country, a state is country + state, never add up across countries, and break out by country and say so when no country is named (same pattern as the `Franchise Name` comment). `mv_yaml.validate_file` clean; scratch dry run 3/3 pass (dropped). Re-registered by running the deployed `register_metric_views` job (run 396866674922051, SUCCESS: register, smoke, cardinality; relationships excluded, as on every earlier run); live comment confirmed in `information_schema.columns`. The metric-views bundle was not redeployed: it is source-linked, and its plan would also have moved the job wheel 0.2.1 -> 0.2.2 with an older CLI (1.31.0) than the one that wrote the state (1.32.0).
* **Agent:** 3 benchmark entries changed (equal to `to_space_benchmarks`, formatting kept); rendered, validated, planned (1 change) and deployed, deployment version 8; live space 139 benchmarks equal to the rendered file.
* **Chat eval on v5 (run 01f1fc7e229b10c79d24094cf636d816):** 128/139 (92.1%); tuning 100/106 (94.3%), holdout 28/33 (84.8%), cross-view 48/53 (90.6%). a-008, a-024, x-024 and b-056 all judged correct; Chat now groups by Customer Country + Customer State on all three state questions. Wrong: a-012, b-013, b-024, b-025, b-047, x-028, x-034, x-035, x-036, x-046, x-052 (a-012 and x-052 also wrong on v3 Chat; the other 9 are new). None of the 11 touches Customer State, 7 use only the sales or supplier-coverage views (unchanged since v3), and the share of Genie SQL with added `IS NOT NULL` filters is similar (81/139 vs 88/139 on v3), so the drop from 133 is not from the v5 change. It is larger than the earlier noise estimate of about 3 questions (Chat has now ranged 122-133 on near-identical spaces); a Chat rerun is needed before reading it as a regression. Most reasons are `RESULT_MISSING_COLUMNS` (observation 22 pattern: b-025 expects an unrequested Store Count).
* **Build 3:** [observation 24](../build-2-observations.md), owner build-3 priority, generic (any categorical column, not only geography; for example GPI levels in pharmacy data): deep EDA in data discovery tests every pair of candidate dimensions per table and classifies it as strict hierarchy, local key (child repeats under different parents), alias or unrelated, including code-prefix hierarchies; a per-dimension design gate during metric view creation repeats the check against the joined view (repeats can appear only after joins bring dimensions from two tables together) and must pass before any Genie agent is deployed; synthesis writes the comment; authoring uses the parent + child grain.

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
