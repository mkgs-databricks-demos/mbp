# Genie Code Agent-Task Failures — Investigation Summary

* **Date:** 2026-12-27
* **Author:** Matt Giglia (field engineering), investigation compiled by Genie Code
* **Purpose:** Share verified findings on the Genie Code job-task start failures and coordinate the investigations — Issue A with the Sandbox (`execution-sandbox-manager`) and Lakeflow Jobs owners plus the Genie Code service, Issue B with eng-assistant-team (`genie-code-service`). All claims below were verified on 2026-12-27 against `system.access.audit`, `system.lakeflow.job_task_run_timeline`, and the Jobs/run APIs in this workspace unless marked unverified.

## TL;DR

Two separate issues in this workspace (**fevm-hls-fde.cloud.databricks.com, workspace `7474657291520070`, AWS us-east-1**), both making Genie Code tasks inside Jobs ("Agent scheduled task") fail with `INTERNAL_ERROR` and no conversation:

**Issue A — deterministic sandbox-credential failures (confirmed 2026-12-27).** Genie Code job runs launched with a **Databricks Sandbox credential fail every attempt**. A controlled A/B on job `280812597496325` (`capability_probe` only) — 12 alternating launches over 77 minutes — had sandbox `jobs run-now` (S1–S3) and sandbox `api post` (R1–R3) fail **18/18 attempts** while browser (B1–B3) and interactive Genie Code (C1–C3) **passed 6/6 on the first attempt**. Audit: sandbox launches carry a delegated `run_by` (`bb16928a…` for run-now, `7f09336b…` for api post) and pat auth; passing launches are the owner with session auth. In failed attempts the agent loads tools (~22 MCP calls in 15 s), goes quiet, never writes a response, and is killed at ~55 s.

**Issue B — incident window (2026-12-25 07:07Z → Dec 27).** From **2026-12-25 07:07:31Z**, launches of **every type** failed for hours — **43 failed / 8 succeeded** agent-task attempts that day — tapering by Dec 26 (1 failure, which succeeded on retry), with 3 more failures on Dec 27. **Dec 20–24 had none of these failures** (one unrelated 87 s failure on Dec 23 that succeeded on retry). Same 53–58 s signature; no code executed. Failures and successes occurred with **every launcher type observed** — browser UI, interactive Genie Code, service principal, SDK runtime, and Genie One delegated — so no launcher type was immune during the window.

**Issue B audit verdict (Dec 27):** failed attempts were **cut off at a fixed 53–58 s from task start regardless of activity** — two were continuously busy with no audit gap >8 s, one had been idle for its last 39 s — indicating a **fixed deadline or server-side termination, not an activity timeout**. **No failed attempt executed code** (no `runCodeInSandbox`, no notebook commands), so the 12 s execution-safety-check timeout seen in the westus workspace does not explain either issue.

## Background

I run unattended SDK builds via **genie-build-waves**: Jobs whose tasks are Genie Code agent tasks (integrator, gate checks, per-session workers), plus a smoke job whose Genie Code task is a read-only capability probe (bundle validate, apps/jobs/SQL reads — no writes). Genie-task launches succeeded end-to-end Dec 20–24. (Genie Code tasks were identified via `genie_task` config on surviving jobs, and by task-key patterns `w*_integrate` / `capability_probe` for deleted jobs — the timeline table has no task-type column.)

## Failure signature (verified on every failed attempt)

* Task result `INTERNAL_ERROR` after **53–60 s** of execution.
* **No conversation created** — get-run-output shows no conversation id on any failed attempt.
* Identical message: `System error occurred during execution of task Agent scheduled task: Genie Code ran into an unexpected problem. Try again later, and if it keeps failing, contact Databricks support with the run ID.`
* **No safety, guard, or timeout text appears in any failure output.**
* Precursor: 2026-12-23 07:30:44Z, bakehouse3 build job `570254609566374` run `780404945425020`, task `w13_integrate` — same message but **87 s**; succeeded on retry at 07:32:25Z.

## Issue A: deterministic sandbox-credential failures — controlled A/B (2026-12-27 06:13–07:30Z)

**Test design.** 12 launches of job `280812597496325` (`capability_probe` only), alternating launchers, each after the previous run ended:

* **S1–S3 (sandbox CLI):** `databricks jobs run-now` with `{"job_id":280812597496325,"only":["capability_probe"]}` from the persisted builder sandbox `gbw-builder-matthew-giglia`
* **B1–B3 (browser):** owner clicks Run now with different settings → only `capability_probe`
* **C1–C3 (Genie Code interactive):** owner prompts a fresh Genie Code chat; the agent chose `POST /api/2.1/jobs/run-now` with `{job_id, only}`
* **R1–R3 (raw API POST from sandbox):** `databricks api post /api/2.1/jobs/run-now` — same API path and body as C, but with the sandbox credential

**Results — sandbox launches failed 18/18 attempts (`INTERNAL_ERROR`, 55–60 s, no conversation); browser and Genie Code launches passed 6/6 on the first attempt:**

| Launch | Launcher | Run id | Start (UTC) | Attempts | Run result | Audit `run_by` | Audit client | Auth |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | sandbox CLI | `1103762792025481` | 06:13:27 | 55 s FAIL × 3 | **FAILED** | `bb16928a…` | cli run-now | pat |
| B1 | browser | `760886440816050` | 06:22:54 | 69 s PASS | **SUCCESS** | owner | browser | session |
| S2 | sandbox CLI | `955325160816874` | 06:25:10 | 55 / 60 / 55 s FAIL | **FAILED** | `bb16928a…` | cli run-now | pat |
| B2 | browser | `3029594029394` | 06:30:41 | 58 s PASS | **SUCCESS** | owner | browser | session |
| S3 | sandbox CLI | `308701384164823` | 06:33:09 | 56 s FAIL × 3 | **FAILED** | `bb16928a…` | cli run-now | pat |
| B3 | browser | `963274539023934` | 06:38:22 | 59 s PASS | **SUCCESS** | owner | browser | session |
| C1 | Genie Code | `646588360530288` | 06:46:59 | 59 s PASS | **SUCCESS** | owner | browser | session |
| C2 | Genie Code | `494627635683766` | 06:52:04 | 59 s PASS | **SUCCESS** | owner | browser | session |
| C3 | Genie Code | `1081955318197880` | 06:59:31 | 57 s PASS | **SUCCESS** | owner | browser | session |
| R1 | sandbox api post | `920087417270425` | 07:19:35 | 56 / 56 / 55 s FAIL | **FAILED** | `7f09336b…` | cli api-post | pat |
| R2 | sandbox api post | `592826740488791` | 07:23:07 | 55 / 55 / 56 s FAIL | **FAILED** | `7f09336b…` | cli api-post | pat |
| R3 | sandbox api post | `963622276720457` | 07:27:06 | 55 / 56 / 56 s FAIL | **FAILED** | `7f09336b…` | cli api-post | pat |

**Audit identity comparison (`runNow` rows):**

| Launcher | `run_by` | Auth | Source IP | Request body |
| --- | --- | --- | --- | --- |
| Sandbox CLI (S1–S3) | `bb16928a-07ec-47f0-b859-221d5361e551` (delegated) | pat | sandbox (172.21.x) | `{job_id, only}` |
| Sandbox api post (R1–R3) | `7f09336b-a066-4337-922e-d742fd8577e9` (delegated; R3's audit row had not landed at capture time) | pat | sandbox (172.21.x) | `{job_id, only}` |
| Browser (B1–B3) | owner (`matthew.giglia@databricks.com`) | session | 75.125.237.17 | `{job_id, only, job_parameters}` |
| Genie Code (C1–C3) | owner (`matthew.giglia@databricks.com`) | session | 75.125.237.17 | `{job_id, only}` |

S and R sent the same request body as C; B additionally sent the job's default `job_parameters`. The body does not explain the results — C passed with the exact body S and R failed with. The two sandbox commands produce different delegated `run_by` values; both fail.

**Per-attempt audit findings (failed vs successful):**

* No failed attempt produces a `createGenieChatResponse`; every success does (at 21–59 s).
* Failed attempts log ~60–90 audit events; successes 155–332.
* Every failed attempt makes exactly **22 MCP calls (tool loading) in the first ~15 s**, then goes quiet for a single 12–37 s gap and never writes a response — the task is killed at ~55 s. Successes make 51 MCP calls and keep working to completion.
* No code execution in any attempt (the capability probe runs no code).
* The same four actor principals (owner, Genie Code agent, filesystem actor, delegated actor) appear in both failed and successful attempts — the difference is how far the agent gets, not who is present.

**Verdict.** Sandbox launches deterministically fail; browser and Genie Code interactive launches deterministically pass. Request body, API path, CLI command, job/task/automation, time of day (failures and successes interleaved over 77 minutes), agent behavior, and code execution are all ruled out — **the sandbox's `execution-sandbox-manager` delegated token is the only remaining variable; the only difference between R (fail) and C (pass) is the token.**

## Issue B: per-second audit of the incident window (2026-12-27, read-only)

Per-second audit timelines (`system.access.audit`) over the exact Jobs-API start/end of **12 attempts — 6 failed, 6 successful** (same jobs and runs; table below), filtered to my identity and the Genie Code agent principals (`b48431bc…`, `bb16928a…`, `fc7f8e52…`, `7f09336b…`, `24d2420c…`, `f18aee15…`).

**Verdict: failures are cut off by a fixed 53–58 s deadline or server-side termination from task start — not an activity timeout.**

* Two failed attempts (smoke `404866521327150` Dec 25, `230077652433973` Dec 27) were **continuously busy — no audit gap >8 s at all** (552 and 358 events) and still died on schedule.
* One failed attempt (task-monitor `428444474029588`) had been **idle for its last ~39 s** — agent-identity events stop at ~s17; only the driver's `jobs.getRunOutput` polls (every ~6 s, s18–s48) remain — and still died at 56.5 s. Termination time is independent of activity level.
* No failure ends with repeated ~12 s quiet gaps after a code-run attempt: the quiet gaps that exist are 9–10 s, occur mid-attempt, and successful attempts show the same or larger gaps (8–15 s).
* Successful attempts show the identical ~20 s startup burst (file/table reads, `createGenieChatResponse`, skill loads, MCP call bursts, file writes) and then continue past 60 s to completion (68–334 s). Same-job sibling pairs: smoke a0 failed 56.4 s vs smoke2 a0 succeeded 68.3 s; cap-probe a0 failed 57.1 s vs its retry succeeded 68.3 s; monitor a0 failed 56.5 s vs a1 succeeded 93.3 s.

**No failed attempt executed code.** Across all 6 failed attempts there are **no `genieChat.runCodeInSandbox` and no `notebook.submitCommand`/`runCommand` events** — only `executionSandboxManager.GetSandbox` requests and compute creation. There was therefore **no code execution for a safety check to time out**: the 12 s execution-safety-check timeout observed in the westus workspace **does not explain these failures** (separate issue, not applicable here).

**Lead for the service team:** in **5 of 6 failures the agent created compute (`clusters.create`) and polled `executionSandboxManager.GetSandbox` without ever running code**, while **every successful attempt started running code at ~27–62 s** (`notebook.submitCommand` at s27.0–s62.2; `runCodeInSandbox` at s104.6 in w2-19 a8) and then ran to completion.

* Is there a **code-sandbox readiness / code-start deadline of ~55 s** on the Genie Code job-task path that returns `INTERNAL_ERROR` with empty `genie_task_output` when the sandbox never becomes ready?
* Was **sandbox provisioning slow in AWS us-east-1 from 2026-12-25 07:07:31Z** (first signature failure) through the incident window?

**Attempts examined** (exact bounds from Jobs API `runs/get-output`; all times UTC):

| Task run id | Parent run (job) | Start | End | Result |
| --- | --- | --- | --- | --- |
| `1078194921526243` | `908825368352896` (`36911508402730`) | 2026-12-25 07:07:31.827 | 07:08:28.945 | FAILED 57.1 s |
| `658303105102290` | `858914245062436` (`419885870201924`) | 2026-12-25 08:11:38.167 | 08:12:33.675 | FAILED 55.5 s |
| `682024761089685` | `858914245062436` | 2026-12-25 08:16:48.831 | 08:17:42.803 | FAILED 54.0 s |
| `404866521327150` | `913886468637448` (`280812597496325`) | 2026-12-25 17:49:59.357 | 17:50:55.799 | FAILED 56.4 s |
| `428444474029588` | `484610713768152` (`188784334035852`) | **2026-12-26** 19:32:10.262 | 19:33:06.748 | FAILED 56.5 s |
| `230077652433973` | `1075994424556878` (`280812597496325`) | 2026-12-27 05:04:43.426 | 05:05:41.406 | FAILED 58.0 s |
| `684452360963042` | `858914245062436` | 2026-12-25 07:42:08.512 | 07:45:30.406 | SUCCESS 201.9 s |
| `319223276991623` | `858914245062436` | 2026-12-25 17:07:32.610 | 17:13:06.628 | SUCCESS 334.0 s |
| `867737998503859` | `858914245062436` | 2026-12-25 17:18:12.982 | 17:21:22.027 | SUCCESS 189.0 s |
| `211955242412795` | `278112933995714` (`280812597496325`) | 2026-12-25 17:54:44.085 | 17:55:52.341 | SUCCESS 68.3 s |
| `419539989412378` | `494681207421372` (`36911508402730`) | 2026-12-25 19:51:23.955 | 19:52:32.303 | SUCCESS 68.3 s |
| `216383978265907` | `484610713768152` | **2026-12-26** 19:33:12.080 | 19:34:45.380 | SUCCESS 93.3 s |

**Corrections and caveats:**

* The task-monitor run `484610713768152` (job `188784334035852`, now deleted — `jobs/get` returns "does not exist") is **2026-12-26**, not Dec 25 as earlier assumed; attempt a0 failed 19:32:10.262–19:33:06.748Z, a1 succeeded 19:33:12.080–19:34:45.380Z. Monitor a0 also shows a `createGenieChatResponse` audit event at s9.5 even though its get-output has **no conversation id** — the response was created but the session never advanced.
* `createGenieChatResponse` auditing is partial (present in-window for only some successes too — all successes have conversation ids via the Jobs API), so absence of that event is not proof of absence.
* Association: `jobs.*` audit events generally do not carry run ids in `request_params`, so window↔attempt association rests on exact bounds + identity + activity signature, except where anchored by `repairRun`/`getRunOutput` events carrying the run id (confirmed for `682024761089685`, `684452360963042`, `319223276991623`, `867737998503859`, `419539989412378`).

## Timeline (agent-task attempts, this workspace)

| Day (UTC) | Failed | Succeeded | Notes |
| --- | --- | --- | --- |
| Dec 20 | 0 | 25 | bakehouse2 / mon-e2e waves |
| Dec 21 | 0 | 23 | |
| Dec 22 | 0 | 11 | |
| Dec 23 | 1 | 11 | 87 s precursor; retry succeeded |
| Dec 24 | 0 | 2 | build-2 wave-2 initial tasks |
| Dec 25 | 43 | 8 | first signature failure 07:07:31Z |
| Dec 26 | 1 | 4 | failure retried successfully ~1 min later |
| Dec 27 | 3 | 0 | smoke run `1075994424556878` (3 attempts) |

## Launchers (verified from `system.access.audit`)

During the incident window, failures and successes occurred under every launcher type used, so the window itself is not attributable to any one launcher type — the earlier "delegated starts are the cause / manual Run now always succeeds" impressions are **not supported for the window**. (Delegated sandbox starts do fail deterministically — that is the separate Issue A, confirmed 2026-12-27, after the window:)

* **Browser UI (Jobs UI Run now):** run `908825368352896` (07:07:31Z — the first signature failure) failed 3/3; runs `534907049262080`, `128281522344632`, `182919028981129` succeeded on the first attempt.
* **Interactive Genie Code** (`acting_resource_type` "Genie Code", my identity, my browser-session IP): smoke runs `913886468637448` and `1075994424556878` failed 3/3; smoke run `278112933995714` succeeded.
* **Service principal `72bab3e9-303d-4443-b43e-9eaab474d8bb`** (CLI, `auth/oauth-m2m`, source IP 3.218.144.59): launched the build run and its first three repairs — which produced both successes (`w2-18_integrate` a0/a1) and failures (`w2-19_integrate` a2–a7). Whether this SP is a Databricks Sandbox identity is **unverified** (its audit rows carry no `acting_resource`).
* **SDK runtime** (`auth/runtime`, databricks-sdk-py, internal IPs): run `801304338334732` failed 3/3; identical launches succeeded Dec 20–23 and on Dec 26 01:47Z.
* **Genie One delegated** (`run_by` a Genie One service identity; one launch explicitly shows `acting_resource` `accounts/05d08df7-…/genieOne`, type "Genie One Service Principal"): runs `349289748712849`, `974280366194365`, `1056815652169004`, `912285216483763`, `121125535595314`, `728652676656899` failed 3/3 each; a delegated launch on Dec 20 (job `380289582519774`, `run_by` `1918013d-…`) succeeded.

## Build run `858914245062436` (job `419885870201924`) — repairs and per-attempt results

Started 2026-12-24 11:51:41Z by service principal `72bab3e9-…`; `run_as` `matthew.giglia@databricks.com`. Original `w2-18_integrate` attempt succeeded (232 s). Repairs, in order:

| Repair | Started (UTC) | Launcher | Genie Code task attempt | Duration | Result |
| --- | --- | --- | --- | --- | --- |
| `439135084286387` | 2026-12-25 07:38:27 | Service principal | rerun of `w2-18_gate` (not a Genie Code task; not covered by this verification) | — | — |
| `303783231394403` | 2026-12-25 07:42:09 | Service principal | `w2-18_integrate` a1 | 201.9 s | SUCCESS |
| `303783231394403` | (same repair) | — | `w2-19_integrate` a2–a4 (08:11–08:14) | 55–58 s | FAILED ×3 (`INTERNAL_ERROR`) |
| `739624577591041` | 2026-12-25 08:16:49 | Service principal | `w2-19_integrate` a5–a7 (08:16–08:18) | 54–56 s | FAILED ×3 (`INTERNAL_ERROR`) |
| `1049187032297888` | 2026-12-25 17:07:33 | Interactive Genie Code | `w2-19_integrate` a8 | 334.0 s | SUCCESS (conversation `3487867028730617`) |
| `773981850773533` | 2026-12-25 17:18:13 | Interactive Genie Code | `w2-19_integrate` a9 | 189.0 s | SUCCESS (conversation `3487867028730645`) |

`w2-19_integrate` failed 6/6 attempts (a2–a7) at 54–58 s, then succeeded on both later repairs; the build run finished SUCCESS (BUILD_PASSED).

## Smoke runs (job `280812597496325`) — corrected counts

All three runs were launched by **my own interactive Genie Code identity** (audit runNow rows: `acting_resource_type` "Genie Code", my user email, my browser-session IP) — not delegated starts. **7 attempts total, 6 failed** (the earlier "8 of 9 attempts / delegated starts" wording was incorrect):

| Run | Start (UTC) | Result |
| --- | --- | --- |
| `913886468637448` | 2026-12-25 17:49:59 | FAILED — 3 attempts, 55.0–56.4 s, all `INTERNAL_ERROR`, no conversation |
| `278112933995714` | 2026-12-25 17:54:44 | PASSED — 1 attempt, 68.3 s, conversation `3487867028730655` (~5 min after the failed run) |
| `1075994424556878` | 2026-12-27 05:04:43 | FAILED — 3 attempts, 57.5–60.0 s, all `INTERNAL_ERROR`, no conversation |

## Separate issue seen elsewhere (not this workspace)

Debug Copilot assessments (**AI-generated from alert data, not human-reviewed**) describe a 12-second job-task execution-safety-check timeout on **prod Azure westus, workspace `2548836972759138` — a different workspace** ([#unified-genie-backend-alerts thread](https://databricks.enterprise.slack.com/archives/C0CH0TAP94J/p1798291749243259?thread_ts=1798291405.638179&cid=C0CH0TAP94J), [ES-2457128](https://databricks.atlassian.net/browse/ES-2457128), GBE-1118). There is **no evidence of it in this workspace**: every failure here ran 53–60 s before erroring, no failure output mentions a safety check, guard, or timeout, and a safety-check timeout fails one tool call rather than preventing the session from starting — which does not match this signature. The per-second audit pass makes this explicit: **no failed attempt in this workspace executed code at all** — no `runCodeInSandbox`, no notebook commands, only `GetSandbox` requests — so there was no code execution for a safety check to interrupt. **Separate issue, not applicable here.**

## Asks

**Issue A — Sandbox (`execution-sandbox-manager`) and Lakeflow Jobs owners, plus Genie Code service:**

1. Why cannot a job run launched by a sandbox's delegated token (`bb16928a…` / `7f09336b…`, pat auth) run a Genie Code task — and is that intended?
2. Genie Code service: what happens to the agent after tool loading in the failed sandbox attempts — it goes quiet, never writes a response, and is killed at ~55 s?

**Issue B — eng-assistant-team (`genie-code-service`):**

3. Investigate Genie Code job-task **start failures in workspace `7474657291520070`** (fevm-hls-fde.cloud.databricks.com, AWS us-east-1) from **2026-12-25 07:07:31Z**. Run ids: build run `858914245062436` (repairs above); smoke runs `913886468637448` and `1075994424556878`. Failed and successful task run ids with exact bounds: the 12-attempt table in the per-second audit section; plus task-monitor run `484610713768152` (job `188784334035852`, deleted) — attempt a0 failed 2026-12-26 19:32:10Z, a1 succeeded 93.3 s.
4. **Is there a code-sandbox readiness / code-start deadline of ~55 s on the Genie Code job-task path?** In 5 of 6 audited failures the agent created compute and polled `GetSandbox` without ever running code, while every success started running code at ~27–62 s; failures return `INTERNAL_ERROR` with empty `genie_task_output` at 53–58 s regardless of activity.
5. Was **sandbox provisioning slow in AWS us-east-1 from 2026-12-25 07:07Z**, and does a **deployment or dependency incident in us-east-1** match the 2026-12-25 07:07Z → Dec 27 window?

## Workarounds that worked

* Retries (2 × 60 s) and run repairs recovered most failures once the window eased.

## References

* Build job `419885870201924`, run `858914245062436`, repairs `439135084286387` / `303783231394403` / `739624577591041` / `1049187032297888` / `773981850773533`
* Smoke job `280812597496325`, runs `913886468637448` / `278112933995714` / `1075994424556878`
* Controlled A/B/C/R re-test of job `280812597496325` (Issue A), 2026-12-27 06:13–07:30Z — 12 run ids in the Issue A results table; raw evidence in `scratch/level5-spikes/out/S1.md`
* Task-monitor job `188784334035852` (deleted), run `484610713768152` — task a0 failed / a1 succeeded, 2026-12-26 (per-second audit pass of 12 attempts, 2026-12-27)
* Evidence (read-only, queried 2026-12-27): `system.access.audit`, `system.lakeflow.job_task_run_timeline`, Jobs API runs/get-output — workspace `7474657291520070`
* Original findings discussion: Matt Giglia ↔ Brian Meyer DM, Dec 25–26 (both observed the failures; the manual-vs-delegated impressions from that discussion are superseded by the audit evidence above)
