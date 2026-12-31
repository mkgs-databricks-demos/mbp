#!/usr/bin/env python3
"""Start, inspect and stop the Level 5 monitor of one instance (design L200-01 3.6). Owner actions only:
the monitor itself never runs this.

    python scripts/monitor_ctl.py start  --monitor-job <id> --build-root <path> --manifest <path> --level 1 [--observe]
    python scripts/monitor_ctl.py status --monitor-job <id> --build-root <path> --manifest <path>
    python scripts/monitor_ctl.py stop   --monitor-job <id>
    python scripts/monitor_ctl.py answer --monitor-job <id> --build-root <path> --manifest <path> --text "..." [--escalation e-0001]

start: sets the monitor job's parameter defaults (level, max_repairs, level5_mode, agent_mode), creates
the tick journal's `monitor` block when there is no journal yet, unpauses the hourly schedule and pushes
one tick with reason `owner`. --observe sets agent_mode=observe: ticks decide and record
(`would_run_agent` in monitor/last_check.json) but never start the agent, which is how C1 and C3 are
checked before the monitor's Genie Code task exists.
stop: pauses the schedule and sets level to 0 (every push becomes a no-op).
answer: records the owner's answer on the newest open escalation (or --escalation) in the journal and
pushes one `owner` tick; tick_check sees the answered escalation and starts the agent, which acts on it
and closes it. A stand-in until the owner channels (Genie One thread, Slack; L200-06) are built.

Start it from a terminal, a notebook or interactive Genie Code. A run started from a Databricks Sandbox
was the one launch path that failed every attempt from 2026-12-25 to 12-28 (L200-01).
"""

import argparse
import getpass
import json
import os
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src", "notebooks"))

SETTABLE = ("level", "max_repairs", "level5_mode", "agent_mode")


def updated_parameters(parameters, **values) -> list:
    """The job's parameter list with the given defaults replaced (unknown names refused)."""
    names = {p.get("name") for p in parameters or []}
    for k, v in values.items():
        if k not in SETTABLE:
            raise ValueError(f"{k} cannot be set by monitor_ctl")
        if k not in names:
            raise ValueError(f"the monitor job has no parameter {k!r}; redeploy the instance")
    return [{**p, "default": str(values[p["name"]])} if p.get("name") in values and values[p["name"]] is not None
            else dict(p) for p in parameters or []]


def start_settings(job: dict, level: int, max_repairs=None, level5_mode=None, observe=False) -> dict:
    """new_settings for jobs/update: parameter defaults plus the schedule unpaused."""
    if not 1 <= int(level) <= 5:
        raise ValueError("level must be 1-5 (use stop for 0)")
    if level5_mode not in (None, "shadow", "live"):
        raise ValueError("level5_mode must be shadow or live")
    s = (job or {}).get("settings") or {}
    out = {"parameters": updated_parameters(s.get("parameters"), level=int(level), max_repairs=max_repairs,
                                            level5_mode=level5_mode, agent_mode="observe" if observe else "on")}
    if s.get("schedule"):
        out["schedule"] = {**s["schedule"], "pause_status": "UNPAUSED"}
    return out


def stop_settings(job: dict) -> dict:
    s = (job or {}).get("settings") or {}
    out = {"parameters": updated_parameters(s.get("parameters"), level=0)}
    if s.get("schedule"):
        out["schedule"] = {**s["schedule"], "pause_status": "PAUSED"}
    return out


def journal_skeleton(job: dict, level: int, build_root: str, started_by: str, now=None, max_repairs=None,
                     level5_mode=None) -> dict:
    """A new journal (L300-02 section 1) with only the `monitor` block; C14 owns everything after this."""
    now = now or datetime.now(timezone.utc)
    params = {p.get("name"): p.get("default") for p in ((job or {}).get("settings") or {}).get("parameters") or []}
    return {"schema": 1,
            "monitor": {"level": int(level), "level5_mode": level5_mode or params.get("level5_mode") or "shadow",
                        "max_repairs": int(max_repairs if max_repairs is not None else params.get("max_repairs") or 3),
                        "started_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "started_by": started_by,
                        "build_job_id": str(params.get("build_job_id") or ""), "build_root": build_root},
            "cursor": {}, "actions": [], "escalations": [], "budget_used": {"repairs": 0, "fresh_runs": 0, "spikes": 0}}


def answered_journal(journal: dict, text: str, who: str, escalation_id=None, now=None) -> tuple:
    """(new journal, escalation id) with the answer recorded; raises when there is nothing to answer."""
    import copy
    now = now or datetime.now(timezone.utc)
    new = copy.deepcopy(journal or {})
    opened = [e for e in new.get("escalations") or [] if not e.get("closed_at") and not e.get("answered_at")]
    esc = next((e for e in opened if e.get("id") == escalation_id), None) if escalation_id else (opened[-1] if opened else None)
    if esc is None:
        raise ValueError(f"no open, unanswered escalation{' ' + escalation_id if escalation_id else ''}")
    esc.update(answered_at=now.strftime("%Y-%m-%dT%H:%M:%SZ"), answer=str(text)[:4000], answered_by=who,
               via="monitor_ctl")
    return new, esc["id"]


def status_summary(job: dict, heartbeat, journal) -> dict:
    s = (job or {}).get("settings") or {}
    params = {p.get("name"): p.get("default") for p in s.get("parameters") or []}
    open_esc = [e.get("id") for e in (journal or {}).get("escalations") or [] if not e.get("closed_at")]
    used = (journal or {}).get("budget_used") or {}
    repairs, fresh = int(used.get("repairs") or 0), int(used.get("fresh_runs") or 0)
    limit = params.get("max_repairs")
    return {"level": params.get("level"), "agent_mode": params.get("agent_mode"),
            "schedule": (s.get("schedule") or {}).get("pause_status"),
            "last_check": heartbeat, "repairs_used": repairs, "fresh_runs_used": fresh,
            # MC3c F9: restarts = repairs + fresh runs (the first run is free), against max_repairs
            "budget": f"{repairs + fresh} of {limit}" if limit else str(repairs + fresh),
            "open_escalations": open_esc, "actions": len((journal or {}).get("actions") or []),
            "frames": frame_counts(journal)}


def frame_counts(journal) -> dict:
    """Level 5 frames by kind and verdict, for example {"choose_restart_point": {"shadow": 2}}."""
    out = {}
    for f in (journal or {}).get("frames") or []:
        k = out.setdefault(str(f.get("kind")), {})
        k[str(f.get("verdict"))] = k.get(str(f.get("verdict")), 0) + 1
    return out


def level5_start_problem(manifest: dict, level: int):
    """Level 5 needs a valid monitor_policy in the manifest; None when the start may go ahead."""
    if level < 5:
        return None
    from monitor_policy import get_policy, validate_monitor_policy
    if get_policy(manifest) is None:
        return "level 5 needs authorization_policy.monitor_policy in the manifest (none found)"
    errors, _ = validate_monitor_policy(manifest)
    return f"monitor_policy is invalid: {errors[0]}" if errors else None


def labelled_rows(text) -> list:
    """The shadow rows and their labels from labelled.jsonl text (bad lines skipped)."""
    out = []
    for line in (text or "").splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def _is_not_found(e) -> bool:
    """A Workspace API "no such file" error, whatever its wording (MC4 F1: the SDK says "doesn't exist")."""
    try:
        from databricks.sdk.errors import NotFound, ResourceDoesNotExist
        if isinstance(e, (NotFound, ResourceDoesNotExist)):
            return True
    except Exception:
        pass
    s = str(e).lower()
    return any(m in s for m in ("resource_does_not_exist", "does not exist", "doesn't exist", "doesn\u2019t exist",
                                "not found", "404"))


class WorkspaceFiles:
    """Monitor files through the Workspace API, never the caller's file view (MC3c F10: a sandbox's view
    of /Workspace can miss a file a job wrote, so a journal read there may be stale and a write would
    overwrite the agent's newer journal). `api` is an ApiClient-like object with do(method, path, ...)."""

    def __init__(self, api):
        self.api = api

    @staticmethod
    def _p(path: str) -> str:
        return path[len("/Workspace"):] if path.startswith("/Workspace/") else path

    def read(self, path: str):
        """The file's text, or None when it does not exist."""
        import base64
        try:
            r = self.api.do("GET", "/api/2.0/workspace/export", query={"path": self._p(path), "format": "AUTO"})
        except Exception as e:
            if _is_not_found(e):
                return None
            raise
        return base64.b64decode((r or {}).get("content") or "").decode("utf-8")

    def write(self, path: str, text: str) -> None:
        import base64
        self.api.do("POST", "/api/2.0/workspace/mkdirs", body={"path": os.path.dirname(self._p(path))})
        self.api.do("POST", "/api/2.0/workspace/import", body={
            "path": self._p(path), "format": "AUTO", "overwrite": True,
            "content": base64.b64encode(text.encode("utf-8")).decode("ascii")})

    def read_json(self, path: str):
        text = self.read(path)
        return None if text is None else json.loads(text)


def _paths(files, build_root, manifest_path):
    m = files.read_json(manifest_path)
    if m is None:
        raise FileNotFoundError(manifest_path)
    d = os.path.join(build_root, m["status_dir"], "monitor")
    return d, os.path.join(d, "journal.json"), os.path.join(d, "last_check.json")


def save_journal(files, path: str, old, new: dict, retries: int = 3) -> None:
    """Write the journal only if it still equals `old` (re-read through the API right before the write),
    and only as an append to it (monitor_journal.check_append_only). A changed journal raises: re-run
    the command so it starts from the newer journal."""
    import monitor_journal as mj
    problems = mj.check_append_only(old or {}, new)
    if problems:
        raise ValueError("journal rewrite refused: " + "; ".join(problems))
    current = files.read_json(path)
    if (current or None) != (old or None):
        raise RuntimeError("journal changed since it was read (another writer, for example the monitor "
                           "agent): nothing written; run the command again")
    files.write(path, json.dumps(new, indent=2, default=str))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("command", choices=("start", "status", "stop", "answer", "export-labelled"))
    ap.add_argument("--text", help="answer: the owner's answer")
    ap.add_argument("--escalation", help="answer: escalation id (default: the newest open one)")
    ap.add_argument("--monitor-job", required=True)
    ap.add_argument("--build-root")
    ap.add_argument("--manifest")
    ap.add_argument("--level", type=int, default=1)
    ap.add_argument("--max-repairs", type=int)
    ap.add_argument("--level5-mode", choices=("shadow", "live"))
    ap.add_argument("--observe", action="store_true", help="decide and record, never start the agent")
    ap.add_argument("--no-tick", action="store_true",
                    help="start: set the level and unpause, but do not push the first tick (start it from the "
                         "Jobs UI with reason=owner, for example while sandbox-started Genie Code runs fail)")
    a = ap.parse_args(argv)

    from databricks.sdk import WorkspaceClient
    import jobs_api
    w = WorkspaceClient()
    api = w.api_client
    job = jobs_api.get_job(api, a.monitor_job)

    if a.command == "stop":
        api.do("POST", "/api/2.2/jobs/update", body={"job_id": int(a.monitor_job), "new_settings": stop_settings(job)})
        print("monitor stopped: level 0, schedule paused")
        return 0

    if not (a.build_root and a.manifest):
        ap.error("--build-root and --manifest are required for start and status")
    files = WorkspaceFiles(api)
    mdir, jpath, hpath = _paths(files, a.build_root, a.manifest)
    if a.command == "status":
        print(json.dumps(status_summary(job, files.read_json(hpath), files.read_json(jpath)), indent=2, default=str))
        return 0
    if a.command == "export-labelled":
        for row in labelled_rows(files.read(os.path.join(mdir, "labelled.jsonl"))):
            print(json.dumps(row, sort_keys=True))
        return 0
    if a.command == "answer":
        if not a.text:
            ap.error("answer needs --text")
        old = files.read_json(jpath)
        who = w.current_user.me().user_name or getpass.getuser()
        new, eid = answered_journal(old, a.text, who, a.escalation)
        save_journal(files, jpath, old, new)
        from monitor_push import push_tick
        r = push_tick(lambda j: jobs_api.get_job(api, j), lambda j, **kw: jobs_api.run_now(api, j, **kw), a.monitor_job,
                      build_run_id="", reason="owner")
        print(f"answer recorded on {eid}; tick: {r}")
        return 0 if r.get("status") == "pushed" else 1

    problem = level5_start_problem(files.read_json(a.manifest) or {}, a.level)
    if problem:
        print(f"refused: {problem}")
        return 2
    settings = start_settings(job, a.level, a.max_repairs, a.level5_mode, a.observe)  # validates first
    # MC4 F1: the journal exists before the job is armed, so a failure here leaves the monitor off.
    if files.read(jpath) is None:
        who = w.current_user.me().user_name or getpass.getuser()
        files.write(jpath, json.dumps(journal_skeleton(job, a.level, a.build_root, who, max_repairs=a.max_repairs,
                                                       level5_mode=a.level5_mode), indent=2))
        if files.read(jpath) is None:
            print(f"refused: journal not readable after writing {jpath}; monitor not started")
            return 2
        print(f"journal created: {jpath}")
    else:
        print(f"journal kept: {jpath}")
    api.do("POST", "/api/2.2/jobs/update", body={"job_id": int(a.monitor_job), "new_settings": settings})
    if a.no_tick:
        print(f"monitor started: level {a.level}{' (observe)' if a.observe else ''}, schedule unpaused; no tick pushed "
              f"(start job {a.monitor_job} from the Jobs UI with job parameter reason=owner)")
        return 0
    from monitor_push import push_tick
    r = push_tick(lambda j: jobs_api.get_job(api, j), lambda j, **kw: jobs_api.run_now(api, j, **kw), a.monitor_job,
                  build_run_id="", reason="owner")
    print(f"monitor started: level {a.level}{' (observe)' if a.observe else ''}, schedule unpaused; first tick: {r}")
    return 0 if r.get("status") == "pushed" else 1


if __name__ == "__main__":
    sys.exit(main())
