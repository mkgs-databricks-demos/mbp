# L200-06 — Owner channels

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.2 (owner answers Q1-Q3, 2026-12-24)
**Date:** 2026-12-23
**Parent:** [L100](L100_level5-monitor.md) sections 5, 9 and 11 (component C12); item 37 M4 and M9, decision Q5 of the item 37 plan
**Status:** Building (2026-12-29). Spike S6 passed (S6.1-S6.5; cost per post S6.6 open). Built: the Genie One thread channel: `src/notebooks/owner_channels.py` (marker posts with the ACK footer, cut at 25,000 bytes; answer detection: any unmarked user item after the last monitor post; 409 retry once after 60 s; streamed POST; item paging), C14 `act.report` and `act.escalate` post to the build's thread (created on the first post, id kept in the journal's `genie_one`), `act.owner_answers()`, the cursor's `last_owner_item_id`, `tick_check` reads the thread so an owner answer wakes the agent, and `tick_report`'s ESCALATION text names the conversation id and the "Genie API" list filter. `monitor_ctl.py answer` stays as the fallback. Not yet: Slack (S3, S3b), the repo escalation file, the daily digest.

## 1. Overview

The monitor reaches the owner, and reads the owner's answers, through four channels, in the item 37 Q5 order:

1. **Repo escalation file** (always);
2. **Slack** (when a channel is set);
3. **Job failure message** (always, through `tick_report`);
4. **Genie One thread** (always when the Genie One API is enabled; the answer channel `tick_check` reads).

This document fixes what is posted where, how answers are recognised, and what counts as the owner's authority.

## 2. Dependencies

| Needs | Why | State |
|---|---|---|
| Genie One API (Beta) | Thread posts and owner answers | Confirmed in the public docs 2026-12-29 (responses, conversation items, conversations; admin turns on the preview); live behaviour: S6 (runbook) |
| Slack connector inherited by Genie Code job tasks | Slack posts | Documented for MCP connections (research F2); S3 |
| `tick_report` notebook | Failure message | L200-01 |
| C14 `escalate`, `post`, `answer` actions | Every post and answer goes through C14 | L200-04 |
| Base skill guardrail 10 | Report format, who can answer, goal over mechanism | Exists |

## 3. Design

### 3.1 What is posted

| Event | Repo file | Slack | Failure message | Genie One thread |
|---|---|---|---|---|
| First tick (start checks, effective level, policy summary) | No | Yes (test post) | No | Yes (creates the thread) |
| Wave report (changed waves only) | No | Optional (`slack_reports: true`) | No | Yes |
| Escalation (stop condition, shadow decision) | Yes | Yes | Yes | Yes |
| Level 5 live decision (notify, no wait) | Yes (decision file) | Yes | No | Yes |
| Reminder at half of `max_wait_hours` | No | Yes | No | Yes |
| Kind eligible / review recommended (L200-05) | No | Yes | No | Yes |
| Final verdict and code review summary | Yes (session summary) | Yes | No | Yes |

One post per channel per tick at most; a tick with several events posts one combined message.

### 3.2 Message format

* First line: `[gbw-monitor tick <tick_run_id>]` (the marker), then `ESCALATION:` / `LEVEL5:` / `REPORT:` / `VERDICT:`.
* Body: the base skill's guardrail 10 report: run id, wave, stop condition, quoted evidence (file and line), what was done (repairs used, commits), numbered options with the recommendation, and for a shadow decision "what level 5 would have done".
* Genie One posts end with: "Monitor post for the owner. Reply only ACK. Do not take any action or run code." (item 37 M9 mitigation; S6 checks Genie One does not call tools on these posts.)
* Size: Genie One questions are limited to 25,000 bytes; longer content is cut and points to the repo file. No tokens, secrets or credentialed URLs; evidence lines only (base guardrail 10).

### 3.2a Post content (owner feedback after S6, 2026-12-29)

Every post carries its context so the reviewer and the monitor agent can act without opening anything else (`owner_channels.context_lines`, `escalation_body`, `report_body`): the **project** it monitors (the manifest's `name`, else the project part of the build job's name) and its build root; the build label (the waves' `build`), instance and build job; run id with a link (and the repair id); wave and session; restarts used of the budget; monitor level. An escalation adds: **What happened** (one sentence), **Evidence** (quoted status, gate or error lines with their file), **What the monitor already did**, the numbered **Options** each with its **Effect** (which tasks and sessions re-run, restarts used), **How to answer** (reply with the option number; say what changed outside Git), and a `monitor-data` JSON block (escalation id, run, wave, each option's C14 `action` and `args`), so the next tick maps "1" to exactly the action that was offered. The journal keeps the same options with their `effect`, `action` and `args`.

### 3.3 Genie One thread

* **One thread per monitored build** (created on the first tick after `monitor start`), titled `genie-build-waves monitor: <instance> build <build>`; its `conversation_id` is stored in the journal. Fresh runs of the same build post in the same thread with their run id.
* Posts use `POST /api/2.0/genie/one/responses` with the stored conversation id. `409 ALREADY_EXISTS` (another response active in the conversation): wait up to 60 s for it to finish, then skip and post next tick (noted in the journal). `429`: exponential back-off, then skip. Stream errors: the post is retried once, by response id (dropped-connection recovery).
* **Answers:** `tick_check` reads the conversation items after the last monitor post. A user message without the marker is an owner message: it wakes the agent (L200-01 rule 5). Authority: the monitor runs as the owner (A4), so only the owner can write to the owner's conversation; an unmarked user message in the conversation whose id is in the journal is therefore the owner's. Genie One's own replies (assistant items) are ignored.

### 3.3a S6 findings (2026-12-29)

* Monitor posts and owner replies are both `role: user` items from the owner's identity with no source field: the marker first line is the only way to tell them apart, so every monitor post starts with it and any unmarked user item after the last post is an answer, with no required wording ("option 1, repair from w1_sync" worked).
* Genie One renamed the thread after the owner's reply: the monitor uses the conversation id only.
* API-created conversations appear in the owner's Genie One list only with the "Genie API" source filter: the escalation email and the posts say so and give the id.
* Genie One answered only ACK and ran no tools on five monitor posts and on the owner's answer.
* A post while a response was active got 409 `ALREADY_EXISTS`; one retry after 60 s succeeded.
* A Genie Code job task (the monitor agent) can post and read with its own session credential, so C14 posts from the agent's session; `tick_check` (a notebook) reads.
* Audit: every post, read and 409 is a `genieChat` row in `system.access.audit` under the owner's email; posts from the agent carry the Genie Code agent's `run_by`. Cost cannot be separated per post (hourly per-user rows, UI channel only): the one-post-per-tick rule is the cost control.

### 3.3b One thread per project (owner decision 2026-12-30)

Bundle variable `genie_one_conversation_id` (monitor job parameter of the same name) names the project's thread. Empty: the first monitor post creates a thread and C14 writes its id into the instance's vars file (`vars_file`, set by `deploy_instance.py` to the `--vars` path) only if that file has no id yet, so the next deploy reuses it and the owner can rename and pin it. Set: every post goes to that thread; if it was deleted (400/404), C14 creates a new one and replaces the id in the vars file. The journal keeps the id in use (`genie_one.source`: `vars` or `created`). The ACK footer also covers the owner's replies, after MC3b showed Genie One saving a memory in answer to an owner reply.

### 3.4 Slack

* Posted by the monitor task through the owner's Slack connector (inherited MCP connection) in one thread per build, mentioning `owner_slack_user_id`; only that user's replies count (base guardrail 10).
* **Reading Slack answers** (Q1, decided by spike **S3b**; the Slack MCP connector is enabled): `tick_check` is a notebook and cannot use the connector. S3b tries both: (a) **answer-check mode**, where the hourly tick starts the agent while an escalation is open and a Slack channel is set, to read the Slack thread only and record an answer through C14; (b) a direct read of the Slack thread from `tick_check` (if a notebook can reach the Slack MCP server or API with the owner's connection). The faster working option is used; the Genie One thread stays the answer channel that wakes the agent at once.

### 3.5 Repo escalation file

`<build_root>/docs/monitor/escalations/<run_id>-<n>.md`, written by C14 with the guardrail 10 report; answers and the action taken are appended in later commits. Commit rules from L200-03 3.2 (trailers; pending while a run is active, committed in the next gap). The owner may answer by editing the file's `Answer:` line and pushing; the next tick that sees a new commit touching the file reads it.

### 3.5a Daily digest (owner decision Q3)

An optional Genie One scheduled task, set up by `monitor_ctl start --digest HH:MM`: once a day it summarises the journal's open escalations, level 5 decisions and kinds that became eligible, posts the summary as a thread and an email, and reaches the owner's phone through Genie mobile push notifications (Public Preview). It is notify-only; answers still go to the build's thread or Slack.

### 3.6 Job failure message

`tick_report` fails with `ESCALATION: <build_run_id> wave <w>: <stop condition>; options: <1..n>; answer in the Genie One thread "<title>" or <repo file>` (L200-01 3.5). The job's failure email reaches the owner.

### 3.7 Recording answers

Every answer goes through C14 `answer --escalation <id> --option <k> --via <channel> --quote "<text>"`: it closes the escalation in the journal, writes the label row for a shadow decision (L200-05), records an owner decision when the answer states one (`monitor_may_record_decisions`, default on, D8), and posts a one-line confirmation on the channels.

## 4. Non-functional requirements

* An answer in the Genie One thread starts the agent within one push or schedule interval; an answer in Slack within one hour (answer-check mode).
* Each post costs one Genie One chat response (billed as chat) at most per tick.

## 5. Testing

* `tests/test_owner_channels.py`: message builders (marker, sections, truncation at 25,000 bytes), answer detection (marker, role, ordering), 409 and 429 handling, one combined post per tick.
* `tests/test_escalation_file.py`: file format, appended answers, owner-edited `Answer:` line parsing.
* Spikes S3 (Slack post from a Genie Code job task through the inherited connector), S3b (Slack answers: answer-check mode against a direct read from `tick_check`), a digest dry run (scheduled task posts and pushes), S6 (thread create, post, owner reply from the Genie One UI read by `tick_check`, Genie One does not run tools on monitor posts, cost per post).

## 6. Deployment

* Parameters on the monitor job: `escalation_channel`, `owner_slack_user_id`, `slack_reports`, `max_wait_hours`. No new resources.

## 7. Decisions (owner, 2026-12-24)

1. **Q1 Slack answers:** spike S3b decides between answer-check mode and a direct read (section 3.4).
2. **Q2 Thread scope:** one Genie One thread per build.
3. **Q3 Daily digest:** included (section 3.5a).

Open: S3b result.
