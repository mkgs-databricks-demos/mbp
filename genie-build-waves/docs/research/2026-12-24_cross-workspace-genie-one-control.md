# Driving another workspace from one Genie One

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.1
**Date:** 2026-12-24
**Applies to:** any organisation where the workspace people chat in (Genie One) is not the workspace where builds, jobs and sandboxes run.
**Validated with:** documentation review and read-only checks; the patterns marked *spike* are not yet tested end to end (genie-build-waves spikes S0 and S15).

## 1. The situation

Many organisations end up with two kinds of workspace:

* a **control workspace**: the production or company-wide workspace where users work in Genie One (often a different cloud, region or account);
* one or more **target workspaces**: development, build, sandbox or regional workspaces where code is deployed, jobs run and sandboxes live.

The goal is one Genie One conversation, in the control workspace, that can deploy to, run and monitor work in a target workspace **as the signed-in user**, without copying long-lived credentials around.

## 2. What does not work out of the box

| Limit | Why it matters |
|---|---|
| Genie One's own code execution uses a credential scoped to **its own workspace**, with a reduced set of API scopes (for example no Jobs scope), no Databricks CLI, and sessions that reset after inactivity | It cannot call a target workspace, and cannot keep state between turns |
| A Databricks Sandbox (Beta) belongs to **its creator, in the workspace where it was created**; its built-in credential is the creator in that workspace | A sandbox in the target workspace is invisible to Genie One in the control workspace |
| The `system.ai.sandbox` MCP service works with sandboxes in its own workspace, and the Sandbox preview must be enabled per workspace | The control workspace may not even offer sandboxes |
| Each sandbox command call returns within about 45 seconds; a sandbox runs at most 24 hours per start; its credential refreshes for up to 24 hours | Long steps must run detached with a log; sessions need a restart path |
| Workspaces often have IP access lists, and serverless egress may be restricted by network policy | A connection can be blocked even when credentials are right |

## 3. Patterns

| # | Pattern | Identity in the target | Setup effort | Best for |
|---|---|---|---|---|
| P1 | **Use Genie One in the target workspace** | the user (native) | none | Teams that can work in the target workspace directly |
| P2 | **Builder sandbox in the target workspace**, driven by Genie One in that same workspace | the user (sandbox credential) | one notebook run | Hands-on deploys and spikes with the CLI |
| P3 | **Unity Gateway MCP service in the control workspace**, backed by a schema-level HTTP connection to the target workspace's MCP endpoint | the user (per-user OAuth), or a shared identity | connection + service + one OAuth app | One Genie One spanning workspaces (*spike*) |
| P4 | **OAuth device code** sign-in from a headless sandbox or VM to a different workspace | the user | admin enables device code once | CLI work in a workspace the sandbox does not belong to |
| P5 | **Token federation**: exchange an identity provider token for a Databricks token | the user (account federation policy) or a service principal (workload federation) | account admin policy | Organisations with one identity provider across workspaces and automation outside Databricks |

### P1. Genie One in the target workspace

Nothing to build. Keep design notes, plans and decisions in Git so a conversation in either workspace can pick them up.

### P2. Builder sandbox in the target workspace

* A bootstrap notebook (genie-build-waves `scripts/create_builder_sandbox`) run **in the target workspace** creates or reuses one persistent sandbox per user, clones the project branch into its home directory, runs checks (CLI, identity, network, a read-only Jobs call, `bundle validate --strict`) and writes the sandbox id and check results to a **gitignored state file**. No secret is stored: the sandbox's own credential is the user (`auth_mode=native`).
* **Git:** the sandbox comes with a Databricks-provided Git credential helper that uses the sandbox's own Databricks credential to fetch the user's linked Git credential (the same one Git folders use), so commits and pushes run as the user with no token to manage (observed 2026-12-24: local commit and an authenticated `push --dry-run` worked). It lasts as long as the sandbox credential (up to 24 hours per start).
* Genie One in the same workspace runs commands in it by id with `system.ai.sandbox` `run_code`; anything longer than one call runs detached with a log file read on a later turn.
* The sandbox MCP connector offers create, run code and delete only (observed 2026-12-24: no list, stop or start), so stop, start and status stay in the notebook (or the SDK).
* The CLI's credential file is supplied by the platform at runtime rather than stored in the persistent home; it is supplied again after a stop and start (observed 2026-12-25).
* **Do not launch or repair Genie Code job runs from the sandbox** (observed 2026-12-25/26): runs started or repaired with the sandbox's credential (a delegated, sandbox-issued token) failed on every Genie Code attempt (`INTERNAL_ERROR` about 55 s after start, no conversation), while the same jobs launched from the browser, interactive Genie Code, a job notebook task or a service principal worked. Use the sandbox to read, create and edit jobs; launch Genie Code work from a notebook task (a push job), the UI, or Genie Code. **Confirmed 2026-12-27 by a controlled A/B test:** the same single-task Genie Code job was launched 12 times, alternating launchers, each after the previous run ended, over 77 minutes. All 6 sandbox launches (3 with `databricks jobs run-now`, 3 with `databricks api post` to the same endpoint and body Genie Code used) failed every attempt (18 of 18, `INTERNAL_ERROR` at 55-60 s); all 6 browser and interactive Genie Code launches passed on the first attempt. The audit log shows the sandbox launches with a delegated `run_by` (not the owner) and `pat` auth. In the failed attempts the agent loaded its tools (about 22 MCP calls in the first 15 s), went quiet, and never wrote a response. Separately, a platform failure window from 2026-12-25 07:07Z also failed launches of every type for some hours (43 failed attempts that day); that window and this sandbox-credential failure are two different problems. **Origin rule (spike results 2026-12-25 to 12-28):** a Genie Code task fails on every attempt when the event that started its run chain was made with the Databricks Sandbox credential: the sandbox started the run, started a pusher job that called `run_now`, or wrote the file that fired a file-arrival trigger (0 of 14 sandbox-origin runs, 0 of 42 attempts). The same chains pass when they start from the owner's browser, interactive Genie Code, a cron schedule (9 of 9) or a file the owner uploaded (17 of 17 clean-origin runs). The taint survives hops and is not visible on the chained `run_now` in the audit log. So the sandbox must never originate a chain that contains a Genie Code task (no `run_now`, `repair_run`, pusher start or trigger-file write); its other work (repo, bundle validate and deploy, read-only checks, notebook-only jobs) is unaffected. **Not reproduced since 2026-12-29 ~00:30Z (L5P T6, T6 repeat, T6b):** five sandbox-launched runs (audit: the same delegated `run_by` and `auth/pat`), including the 2026-12-27 A/B shape (single `capability_probe`, three launches), started every Genie Code task normally; the likely cause is a platform-side change we cannot see. **Owner decision 2026-12-29:** the builder sandbox may start Genie Code runs again (setup, smoke, builds, repairs). Safeguards: it makes no other calls while a run's Genie Code tasks start (first 2 minutes; F3, unconfirmed), and if a Genie Code task fails every attempt at about 55 s with no conversation it stops, reports the run and the audit launch row, and falls back to the owner or interactive Genie Code starting runs. **First data point (MC1, 2026-12-29 06:02Z):** the first sandbox-started setup's smoke failed every Genie Code attempt with that signature; a second sandbox-started setup 6 minutes later, with no sandbox calls during start-up, passed with the same automations, and every later sandbox-started run in MC1 passed on its first attempt. So the failure is intermittent now, not gone: keep the tripwire, and on a hit retry once after a few quiet minutes before falling back. The MC1 audit rows show the launch identity does not explain it: the failed setup, its passing retry and the passing MC1 build were all launched with the same delegated sandbox identity (and the sandbox's delegated `run_by` changed mid-session with no effect); the build's own pushes run as the owner (`auth/runtime`).
* **A stop is not a lock:** `run_code` on a stopped sandbox starts it again by itself (observed 2026-12-25, about 20 s). Anything that can call `run_code` keeps the sandbox running and billing; to make sure it stays off, delete it, or stop it and stop calling it. Check state with the notebook's `status` action.
* Re-run the notebook to restart after the 24-hour limit. Data in the sandbox home may be purged once at the end of the Beta, so keep nothing there that the notebook cannot recreate.

### P3. Unity Gateway MCP service across workspaces (*spike*)

Flow: Genie One (control) -> Unity Catalog MCP service -> HTTP connection -> target workspace OAuth -> control workspace callback -> target workspace MCP endpoint.

1. **Schema.** Create (or use) a schema you own in the control workspace, for example a personal or team schema. As owner you can create a **schema-level connection** (`connections/<catalog>.<schema>.<name>`), an **MCP service** (`CREATE SERVICE`), Unity Catalog **secrets** and **skills** in it; no metastore-level privilege is needed.
2. **Authentication**, in order of preference:
   * **Per-user OAuth (U2M)**: an HTTP connection of type OAuth user-to-machine per user, manual configuration with the target workspace's OIDC endpoints (`https://<target-host>/oidc/v1/authorize`, `/oidc/v1/token`). It needs a **custom OAuth app integration in the target workspace's account**: public client with PKCE (no secret), scopes such as `all-apis offline_access openid email profile`, an access and refresh token policy, and redirect URLs `https://<control-host>/login/oauth/http.html` (each host name the control workspace is reached by). Only an **account admin** of the target account can create it. Create **one app per integration and owner**; do not reuse another team's client, whose scopes, redirects and lifetime you do not control. An account-level app works for every workspace in that account.
   * **Bearer token** from a Unity Catalog secret in the same schema: simplest, but every caller shares the token's identity. Acceptable only when the service's `EXECUTE` is granted to that one user; use a short-lived token and rotate by updating the secret.
   * **OAuth machine-to-machine** with a service principal in the target workspace: headless and long-lived, but the target sees the service principal, not the user.
3. **Service.** Register the MCP service on the connection with a **tool allowlist** (expose only what the workload needs; read-only first). Grant callers `USE CATALOG`, `USE SCHEMA` and `EXECUTE` on the service; **never** `USE CONNECTION`, which bypasses the service's tool selection, policies and audit.
4. **Network.** Add the control workspace's serverless egress addresses to the target workspace's IP access list if it has one, and allow the target host in the control workspace's serverless network policy.
5. **Use.** Add the service to Genie One or Genie Code; each user signs in once; usage is recorded in `system.ai_gateway.usage`.

Open points to settle in the spike: the exact MCP endpoint of the target's sandbox (and Jobs) services, whether they accept calls through a Unity Gateway connection, and the round trip of a long-running command.

**What the builder sandbox did reliably throughout the spikes (2026-12-24 to 12-29, audit log):** the builder Genie One worked through the owner's persisted Databricks Sandbox, so every call was the owner's identity through the sandbox's delegated credential (`auth/pat`, a delegated `run_by`, sandbox source addresses; Genie One's own calls outside the sandbox carry a different delegated `run_by`). About 3,150 write calls went through it and all succeeded, apart from expected "not found" replies on existence checks and one expected refusal on another principal's Genie Code task: jobs (23 created, reset or updated 12 times, 23 deleted, 28 permission changes), Genie Code automations (created, prompts updated, 67 deleted), bundle deploys and destroys and project files (about 2,800 workspace file writes and notebook imports), Git folders (created, pulled, deleted), Unity Catalog cleanup (schemas, a table, volumes) and folder permissions. Automations created through it ran normally on their first cleanly started run. It never started a repair; catalog objects and skills were created by the setup and session jobs under their own identity. **Only starting Genie Code runs was affected:** all 17 runs started from the sandbox on 2026-12-25 and 12-27, and the Genie Code runs that notebook jobs started from the sandbox started, failed every attempt (the last such failure was a sandbox-written trigger file on 2026-12-28 at 14:37Z); from 2026-12-29 the identical path (same delegated identity, client and auth) started normally.

### P3b. Launcher App with its own MCP (option)

A Databricks App in the target workspace exposes a small set of named MCP tools (status, push a tick, start or repair a build, answer an escalation). The App's own service principal makes the launch calls, so runs still execute as the job's `run_as` while the launcher is a real principal rather than a delegated or sandbox token; launches by a service principal started Genie Code runs normally where sandbox launches did not (2026-12-27). Genie One reaches the App's MCP directly in the same workspace, or through a Unity Gateway MCP service with per-user OAuth from another workspace (P3). The App checks the forwarded caller identity and applies the same guard rules as the job-based monitor. Costs: an always-on App, a principal to grant, and tools to build and test. Avoid the App's on-behalf-of-user token for launches until tested.

### P4. OAuth device code from a headless machine

`databricks auth login --host <target-host> --profile <name> --use-device-code` shows a verification URL and code; the user approves in a browser on any device and enters the confirmation code back. Requirements: **Workspace Device Code Authorization** enabled in the target workspace, CLI 1.29.0 or later, the default `databricks-cli` client. The token refreshes for up to 24 hours, then the user signs in again. Treat the user code and confirmation code like passwords and only enter a code for a sign-in you started. The bootstrap notebook supports this (`auth_mode=device_code`) by running the login detached in the sandbox and passing the confirmation code through a named pipe.

### P5. Token federation

An account federation policy lets users (mapped by a token claim to their Databricks user name) or a workload federation policy lets a service principal exchange a JWT from a trusted identity provider for a Databricks OAuth token (`POST https://<host>/oidc/v1/token`, grant type token exchange). It returns no refresh token. It fits automation that already holds an identity provider token; it does not help a Databricks sandbox that has none.

## 4. Choosing

* Start with **P1** or **P2**: no cross-workspace trust to set up.
* Use **P3** when one Genie One must serve users across workspaces; plan for the OAuth app request and the IP list change, and keep the bearer-token variant as a single-user stopgap.
* Use **P4** for occasional CLI work from a sandbox or VM in another workspace.
* Use **P5** when identity is managed centrally and the caller already has identity provider tokens.

## 5. Governance checklist

* Every call reaches the target **as the user** (P1-P4 U2M) unless a shared identity is deliberate and documented.
* Connections, secrets and services live in a schema with a named owner; personal schemas may have retention rules, so keep everything re-creatable from Git.
* No long-lived personal access tokens in code, notebooks or chat; secrets in Unity Catalog or secret scopes, short-lived, rotated.
* Tool allowlists on every MCP service; `EXECUTE` to groups, never `USE CONNECTION`.
* Audit from `system.ai_gateway.usage` and the target workspace's audit logs.
* Document which workspace is control and which is target in the project's README.

## 6. In genie-build-waves

* **S0** (P2): `scripts/create_builder_sandbox` with `auth_mode=native` in the build workspace; spikes S8 and S1 then run through it from Genie One in that workspace.
* **S15** (P3): one Genie One in the design workspace driving the build workspace's sandbox and jobs; per-user OAuth with its own app, bearer token as the stopgap.
* The level 5 monitor itself does not depend on either: it runs as a job inside the build workspace (L200-01) and its builder sandbox lives there (L200-07).

## Sources

* Databricks Sandbox; Create and manage sandboxes with the SDK; Sandbox quickstart (Databricks documentation).
* Authentication for the Databricks CLI; Authorize headless access with the OAuth device code flow.
* Authenticate with an identity provider token; Configure a federation policy.
* Unity Catalog connections; Secrets in Unity Catalog; Unity Catalog securable objects reference.
* Register external MCP servers in Unity Gateway; this repository's `unity-gateway/README.md` (schema-level connections, authentication options, permissions, pitfalls).
