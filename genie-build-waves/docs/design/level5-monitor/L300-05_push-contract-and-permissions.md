# L300-05 — Push contract and permissions

**Author:** Matthew Giglia | Databricks Field Engineering
**Version:** 0.1 (draft)
**Date:** 2026-12-24
**Parent:** [L200-01](L200-01_monitor-job-and-tick.md) 3.1-3.2; [L100](L100_level5-monitor.md) D1, D2
**Status:** Draft. Implemented by `src/notebooks/monitor_push.py`; wired by setup.

## 1. Function

```python
def push_tick(api, monitor_job_id: str | None, *, build_run_id: str, reason: str, wave: str | None,
              level_default: int | None = None) -> dict:
    """Start one monitor tick (fire-and-forget). Never raises.
    reason: run_start | wave_end | verdict
    Returns {"status": "pushed", "run_id": ...} | {"status": "skipped", "why": ...} | {"status": "error", "error": ...}"""
```

* `skipped` when `monitor_job_id` is empty, or the monitor job's `level` parameter default is `"0"` (one `jobs/get`, cached for the task run).
* Calls `jobs_api.run_now(api, monitor_job_id, job_parameters={"build_run_id": build_run_id, "reason": reason, "wave": wave or ""})`. Other parameters keep the monitor job's defaults (set by `monitor_ctl start`).
* Catches every exception; the error text is capped at 500 characters.

## 2. Callers and where the result goes

| Caller | When | `reason` | Result recorded in |
|---|---|---|---|
| First runnable wave's `w<w>_sync` | before it pulls | `run_start` | `wave_<w>_sync.json` -> `monitor_push` |
| `build_start` notebook (only when branch sync is off) | first task of the graph | `run_start` | its task value and output |
| `w<w>_gate` | after the gate file is written | `wave_end` | gate result -> `monitor_push`; ledger wave entry |
| `build_verdict` | after the ledger is written | `verdict` | verdict output; ledger `monitor_pushes[]` |

A failed push never changes a task's result.

## 3. Setup wiring

* Setup job base parameter `monitor_job_id: ${resources.jobs.build_waves_monitor.id}` (empty in bundles without the monitor resource).
* `generate_wave_tasks(..., monitor_job_id=...)` adds `monitor_job_id` to the first sync task's, every gate task's and the verdict task's notebook parameters, and adds `build_start` when `sync_enabled(m)` is false.
* Setup patches the monitor job: restores the `monitor` Genie Code task, keeps `queue.enabled: true`, `max_concurrent_runs: 1`, the paused hourly schedule.

## 4. Queue behaviour

**Clean origin required (2026-12-28):** a push only works if its chain did not start with the Databricks Sandbox credential (see L200-01 'Start paths must have a clean origin'); a sandbox-started build or pusher makes every downstream Genie Code task fail. (Observed 2026-12-25 to 12-28; not reproduced since 2026-12-29, see L200-01. The rule stays as a default.)

Spike S8 (2026-12-25) results: queue on, three pushes 2 s apart all ran in order (waits 0, 72, 142 s behind a 60 s tick); queue off, pushes 2 and 3 got run ids from `run_now` but ended `SKIPPED` (`MAXIMUM_CONCURRENT_RUNS_REACHED`, termination `MAX_CONCURRENT_RUNS_EXCEEDED`) within about 1 s. Therefore: `status: pushed` means **queued**, not ticked; the heartbeat (`last_check.json`) is the proof that a tick ran; latency is measured as `start_time + queue_duration` (a queued run's `start_time` is its queue time).


With `max_concurrent_runs: 1` and the queue on, a push during a running tick is queued and starts when the tick ends. Several queued pushes each run `tick_check`; only the first after a state change starts the agent (same signature afterwards). Spike S8 confirms queued runs are kept (not skipped) and measures the delay.

## 5. Identities and permissions

| Case | Build identity | Monitor identity | Permission needed | Who grants |
|---|---|---|---|---|
| Now (A4) | developer | developer | owner of both jobs: implicit `CAN_MANAGE` | none |
| Later: build as a service principal, monitor as the developer | SP | developer | SP needs `CAN_MANAGE_RUN` on the monitor job | setup (additive, like `monitor_grants.jobs`) |
| Later: both as service principals | SP1 | SP2 | SP1 `CAN_MANAGE_RUN` on the monitor job | setup |

Item 43 (session jobs take `run_as`) ships before any service principal case.

## 6. Failure handling

| Error | `status` | Effect |
|---|---|---|
| 403 permission | `error` | recorded; the hourly tick still runs; setup's next run reports the missing grant |
| 404 monitor job | `error` | recorded; setup needed after a redeploy |
| 429 / 5xx | `error` | one retry after 5 s, then recorded |
| Timeout over 10 s | `error` | recorded |

## 7. Tests (`tests/test_monitor_push.py`)

skip paths; parameters; error capture and truncation; retry on 429; recorded results in gate and sync files; graph wiring for sync on and off.


**Audit identities, confirmed live (MC2, 2026-12-29):** monitor agent actions through C14 appear in `system.access.audit` (`service_name = jobs`) with the Genie Code agent's delegated `run_by`, client `databricks-sdk-py`, `auth/runtime`; pushes and `status_check` starts appear as the run-as identity with `auth/runtime`; builder-sandbox starts as the sandbox's delegated `run_by` with `auth/pat`. Requests rejected while the API parses them (HTTP 400) are not audited: the C14 journal records them.
