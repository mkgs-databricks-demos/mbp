"""C14, the guarded executor (design L200-04 3.4): the only route for a monitor acting step, at every
level. It re-checks the guard, acts, and writes the journal entry in the same call, so a step cannot
happen without its record.

Runs in the monitor agent's own Python session (spike S11: a child process does not inherit the task's
login), with the session's SDK client:

    import sys; sys.path.insert(0, "<bundle>/src/notebooks")
    from monitor_act import Act
    act = Act.open(api, build_root, manifest_path, params, tick_run_id)   # params: the monitor job's
    act.report("wave 1 passed")                                           # parameters (level, ...)
    act.repair(run_id, ["w1_sync"], reason="blocked session's cause is gone")
    act.end_tick(run)                                                     # advance the cursor

Every action returns {"ok": bool, "result": ..., "action_id": ...}; a refusal names the failed check.
Budget: `max_repairs` caps restarts per monitored build, repairs and fresh runs together; the build's
first run (the job had no runs) is not a restart and is not charged.
Level 5 (build 1, shadow only; plan 2026-12-31): `level5_check(proposal, inputs)` runs the decision
pipeline (level5.py), writes the frame, the journal's `frames` entry and a shadow row; `escalate(...,
frame_id=)` recommends the frame's choice; `answer` labels the row. No action is taken on a frame: a
`repair` or `fresh_run` with a frame_id is refused. Without a frame a level 5 monitor acts as level 4.
"""

import re
from datetime import datetime, timezone

import jobs_api
import monitor_journal as mj
import owner_channels as oc
from protection import active_blackout
from tick_state import cursor_for, signature, signature_inputs

try:
    from build_ledger import build_label
except Exception:  # pragma: no cover
    build_label = lambda manifest: None

MIN_LEVEL = {"report": 1, "escalate": 1, "answer": 1, "lesson": 1, "repair": 2, "fresh_run": 2, "level5_check": 5}
ACTIVE = {"PENDING", "QUEUED", "RUNNING", "TERMINATING", "BLOCKED"}


_NUM = re.compile(r"^\s*(?:option\s*)?\d+\s*[.):-]\s*", re.I)
_REC = re.compile(r"\(\s*recommended\s*\)\s*", re.I)


def _option(i: int, o) -> dict:
    """One escalation option: numbering is added by the journal, so a leading "1." in the text is dropped,
    and "(Recommended)" in the text sets `recommended` (MC2 finding F3)."""
    text = str(o.get("summary") if isinstance(o, dict) else o)
    rec = bool(o.get("recommended")) if isinstance(o, dict) else False
    text = _NUM.sub("", text, count=1)
    if _REC.search(text):
        rec, text = True, _REC.sub("", text, count=1)
    out = {"id": str(i + 1), "summary": text.strip(), "recommended": rec}
    if isinstance(o, dict):
        out.update({k: o[k] for k in ("effect", "action", "args") if o.get(k) is not None})
    return out


_ANSWER = re.compile(r"^\s*(?:option\s*)?#?(\d+)\s*(?:$|[.):,;!-]|\s)", re.I)


def answer_option(answer, options) -> str | None:
    """The option number an owner answer starts with ("1", "option 2", "1. go ahead"), only when it is one
    of the escalation's option ids; None for an answer in words (MC4 F5: "I created mc4/flags/..." was
    read as option 4)."""
    m = _ANSWER.match(str(answer or ""))
    if not m:
        return None
    ids = {str(o.get("id")) for o in options or []}
    return m.group(1) if (not ids or m.group(1) in ids) else None


def repair_parameters(run: dict) -> dict:
    """The run's own job parameters for runs/repair: each parameter's value, else its default; a
    parameter with neither (or an empty one) is left out, because runs/repair rejects an entry without a
    value (MC2 finding F5) and an omitted parameter keeps the run's value or the job default."""
    out = {}
    for p in run.get("job_parameters") or []:
        name = p.get("name")
        value = p.get("value") if p.get("value") is not None else p.get("default")
        if name and value not in (None, ""):
            out[name] = str(value)
    return out


class Act:
    def __init__(self, api, manifest: dict, journal_file: str, journal: dict, params: dict, tick_run_id,
                 now=None, build_root: str | None = None):
        self.api, self.manifest, self.path = api, manifest, journal_file
        self.build_root = build_root
        self.journal = journal
        self.params = params or {}
        self.tick_run_id = str(tick_run_id or "")
        self._now = now
        self.poster = None          # post(text, conversation_id) -> dict; set by open() (Genie One thread)
        self.host = None            # workspace URL, for run links in posts
        self.thread_items = None    # the thread's items as read when the tick opened (answers, cursor)

    # -- construction -----------------------------------------------------------------------
    @classmethod
    def open(cls, api, build_root: str, manifest_path: str, params: dict, tick_run_id, now=None,
             genie_one: bool = True):
        import json
        with open(manifest_path) as f:
            manifest = json.load(f)
        path = mj.journal_path(build_root, manifest)
        journal = mj.load(path)
        if journal is None:
            raise RuntimeError("no tick journal: run scripts/monitor_ctl.py start first")
        act = cls(api, manifest, path, journal, params, tick_run_id, now=now, build_root=build_root)
        if genie_one and str(params.get("genie_one", "on")) != "off":
            from databricks.sdk import WorkspaceClient
            _cfg = WorkspaceClient().config
            act.poster = oc.workspace_post(_cfg)
            act.host = _cfg.host
            cid = (journal.get("genie_one") or {}).get("conversation_id")
            if cid:
                try:
                    act.thread_items = oc.list_items(api, cid)
                except Exception:
                    act.thread_items = None  # unreadable this tick: no answers, no cursor change
        return act

    # -- helpers ----------------------------------------------------------------------------
    def now(self):
        return self._now or datetime.now(timezone.utc)

    @property
    def level(self) -> int:
        try:
            return int(str(self.params.get("level") or (self.journal.get("monitor") or {}).get("level") or 0))
        except ValueError:
            return 0

    def _record(self, kind: str, args: dict, result: str, reason: str, **extra) -> str:
        new = mj.copy_of(self.journal)
        aid = mj.next_id(new.get("actions"), "a")
        new.setdefault("actions", []).append({"id": aid, "at": mj.now_iso(self.now()), "tick_run_id": self.tick_run_id,
                                              "kind": kind, "args": args, "result": result, "reason": reason,
                                              "frame_id": None, "decision_id": None, **extra})
        mj.save(self.path, self.journal, new)
        self.journal = new
        return aid

    def _post_thread(self, kind: str, body: str) -> dict:
        """Post to the build's Genie One thread (creating it on the first post). Never raises: the
        result goes into the action entry; the journal keeps the conversation id (L200-06 3.3)."""
        if not self.poster:
            return {"status": "off"}
        cid = ((self.journal.get("genie_one") or {}).get("conversation_id")
               or str(self.params.get("genie_one_conversation_id") or "").strip() or None)
        text = oc.build_post(kind, self.tick_run_id, body)
        stale = False
        try:
            r = oc.post_with_retry(self.poster, text, cid)
            if cid and r.get("status") in (400, 404) and not (self.journal.get("genie_one") or {}).get("conversation_id"):
                # the configured thread is gone (deleted): start a new one and record it instead
                stale, cid = True, None
                r = oc.post_with_retry(self.poster, text, None)
        except Exception as e:
            return {"status": "error", "error": f"{type(e).__name__}: {str(e)[:200]}"}
        if r.get("status") == 200 and cid and not r.get("conversation_id"):
            r["conversation_id"] = cid
        if r.get("status") == 200 and not cid and not r.get("conversation_id"):
            try:  # MC3 F1/F3: the stream carried no id; find the thread this post created
                r["conversation_id"] = oc.find_conversation(self.api, text.splitlines()[0])
                r["found_by"] = "conversation list"
            except Exception as e:
                r["error"] = f"no conversation id in the stream, lookup failed: {type(e).__name__}: {str(e)[:150]}"
        stored = (self.journal.get("genie_one") or {}).get("conversation_id")
        if r.get("status") == 200 and r.get("conversation_id") and not stored:
            new = mj.copy_of(self.journal)
            new["genie_one"] = {"conversation_id": r["conversation_id"], "created_at": mj.now_iso(self.now()),
                                "source": "vars" if cid else "created"}
            mj.save(self.path, self.journal, new)
            self.journal = new
            if not cid:  # a new thread: record it for the next deploy (L200-06 3.3b)
                try:
                    r["vars_file"] = oc.record_conversation_id(str(self.params.get("vars_file") or ""),
                                                               r["conversation_id"], replace=stale)
                except Exception as e:
                    r["vars_file"] = f"error: {type(e).__name__}: {str(e)[:150]}"
        return {k: r.get(k) for k in ("status", "conversation_id", "response_id", "skipped", "error", "found_by",
                                      "vars_file") if r.get(k)}

    def project_name(self) -> str:
        """The monitored project: the manifest's `name`, else the project part of the build job's name
        (owner feedback after MC3 T1: every post names the project it monitors)."""
        if getattr(self, "_project", None) is None:
            name = self.manifest.get("name") or self.manifest.get("project") or ""
            if not name:
                bj = str(self.params.get("build_job_id") or (self.journal.get("monitor") or {}).get("build_job_id") or "")
                try:
                    name = oc.project_from_job_name(((jobs_api.get_job(self.api, bj) or {}).get("settings") or {}).get("name"))
                except Exception:
                    name = ""
            self._project = name
        return self._project

    def post_context(self, run_id=None, wave=None, session=None, repair_id=None) -> dict:
        """Context lines every post carries (owner feedback 2026-12-29: who, what, where, budget)."""
        mon = self.journal.get("monitor") or {}
        used = self.journal.get("budget_used") or {}
        bj = str(self.params.get("build_job_id") or mon.get("build_job_id") or "")
        limit = self.params.get("max_repairs") or mon.get("max_repairs")
        return {"project": self.project_name(), "project_root": self.build_root or mon.get("build_root"),
                "build": build_label(self.manifest) or self.manifest.get("build") or mon.get("build"),
                "instance": mon.get("instance_suffix"),
                "build_job_id": bj, "run_id": run_id, "repair_id": repair_id,
                "run_url": oc.run_url(self.host, bj, run_id), "wave": wave, "session": session,
                "budget": f"{int(used.get('repairs') or 0) + int(used.get('fresh_runs') or 0)} of {limit}" if limit else "",
                "level": str(self.level)}

    def owner_answers(self) -> list:
        """Owner messages in the thread after the last monitor post that no tick has acted on yet."""
        if self.thread_items is None:
            return []
        seen = (self.journal.get("cursor") or {}).get("last_owner_item_id")
        return oc.owner_answers(self.thread_items, after_item_id=seen)

    def _refuse(self, kind, args, check, reason):
        aid = self._record(kind, args, f"refused: {check}", reason)
        return {"ok": False, "result": f"refused: {check}", "action_id": aid}

    def is_first_run(self) -> bool:
        """The followed build job has no runs at all: starting one is the build's first run, not a restart."""
        bj = str(self.params.get("build_job_id") or (self.journal.get("monitor") or {}).get("build_job_id") or "")
        return bool(bj) and not jobs_api.list_runs(self.api, bj, max_runs=1)

    def guard(self, kind: str, run: dict | None = None, first_run: bool = False) -> str | None:
        """The first failed check for an acting step, or None."""
        if self.level < MIN_LEVEL.get(kind, 99):
            return f"level {self.level} does not allow {kind} (needs {MIN_LEVEL.get(kind)})"
        if kind in ("repair", "fresh_run"):
            bj = str(self.params.get("build_job_id") or (self.journal.get("monitor") or {}).get("build_job_id") or "")
            if run is not None and bj and str(run.get("job_id")) != bj:
                return f"run {run.get('run_id')} belongs to job {run.get('job_id')}, not the followed job {bj}"
            b = active_blackout(self.manifest.get("blackout_windows") or [], self.now())
            if b:
                return f"blackout window in force until {b.get('clear_utc')}"
            used = self.journal.get("budget_used") or {}
            if first_run:
                used = {}  # the first run is not charged against max_repairs (monitor skill section 8)
            limit = int(str(self.params.get("max_repairs") or (self.journal.get("monitor") or {}).get("max_repairs") or 0))
            if int(used.get("repairs") or 0) + int(used.get("fresh_runs") or 0) >= limit:
                return f"budget: {used.get('repairs', 0)} repair(s) and {used.get('fresh_runs', 0)} fresh run(s) of {limit} used"
            if bj:
                active = jobs_api.list_runs(self.api, bj, max_runs=5, active_only="true")
                if active and kind == "fresh_run":
                    return f"a build run is active ({active[0].get('run_id')})"
            life = ((run or {}).get("state") or {}).get("life_cycle_state")
            if kind == "repair" and life in ACTIVE:
                return f"run {run.get('run_id')} is still {life}: repair only a finished run"
        return None

    def structure_check(self, run: dict) -> str | None:
        """A run whose tasks the job no longer has (the job was redeployed or set up again since the run
        started) cannot be repaired: Jobs refuses with "job structure has changed" (MC2 finding F7)."""
        try:
            job_keys = {t.get("task_key") for t in jobs_api.get_job_tasks(self.api, run.get("job_id"))}
        except Exception:
            return None  # let runs/repair decide
        gone = sorted({t.get("task_key") for t in run.get("tasks") or []} - job_keys - {None})
        if gone:
            return (f"job structure changed since run {run.get('run_id')} started (tasks {gone[:5]} no longer in the "
                    f"job): it cannot be repaired; use fresh_run with skip_passed_from_run={run.get('run_id')}")
        return None

    # -- actions ----------------------------------------------------------------------------
    def report(self, text: str, run_id=None, wave=None, status: str | None = None, title: str | None = None) -> dict:
        """Record a report (one post per tick at most) and post it with its context to the thread."""
        posted = [a for a in self.journal.get("actions") or [] if a.get("kind") == "post"
                  and a.get("tick_run_id") == self.tick_run_id]
        if posted:
            return {"ok": False, "result": "refused: one report per tick", "action_id": posted[0]["id"]}
        check = self.guard("report")
        if check:
            return self._refuse("post", {"text": text[:4000]}, check, "report")
        marker = f"[gbw-monitor tick {self.tick_run_id}]"
        thread = self._post_thread("REPORT", oc.report_body(self.post_context(run_id, wave), text,
                                                                   status=status, title=title))
        aid = self._record("post", {"text": f"{marker}\n{text}"[:4000], "genie_one": thread}, "ok", "report")
        return {"ok": True, "result": "recorded", "action_id": aid, "genie_one": thread}

    def escalate(self, run_id, wave, stop: str, options: list, reason: str = "", evidence: list | None = None,
                 done: list | None = None, session=None, frame_id=None, level5_skip: str | None = None) -> dict:
        """Open an escalation; tick_report then fails the tick with ESCALATION: ... (failure email).

        frame_id: a level 5 frame from level5_check this tick. Its choice (the option whose action and
        args equal the frame's allowed_action) is marked recommended, the post shows a Level 5 block, and
        the owner's answer later labels the frame's shadow row."""
        check = self.guard("escalate")
        if check:
            return self._refuse("escalate", {"stop": stop}, check, reason)
        # MC4 F3: at level 5 with a policy, every escalation either carries this tick's frame or says
        # why no listed kind covers the stop (enforced here, not only in the skill).
        if self.level >= 5 and not frame_id and not (level5_skip or "").strip():
            from monitor_policy import effective_policy
            if effective_policy(self.manifest) is not None:
                kinds = ", ".join(sorted(((effective_policy(self.manifest) or {}).get("kinds") or {}).keys()))
                return self._refuse("escalate", {"stop": stop}, "level 5: call act.level5_check first and pass "
                                    f"frame_id=, or pass level5_skip=<why no listed kind ({kinds}) covers this stop>",
                                    reason)
        frame = self.load_frame(frame_id) if frame_id else None
        opts = [_option(i, o) for i, o in enumerate(options or [])]
        l5 = None
        if frame:
            import level5_kinds as lk
            want = frame.get("allowed_action")
            match = next((o for o in opts if want and lk.norm_action(o) and lk._same(want, lk.norm_action(o))), None)
            if match:
                for o in opts:
                    o["recommended"] = o is match
            l5 = {"frame_id": frame.get("frame_id"), "kind": frame.get("kind"), "verdict": frame.get("verdict"),
                  "choice": match["id"] if match else None, "reasons": frame.get("reasons") or [],
                  "policy_line": frame.get("policy_line"),
                  "checks": [f"{c.get('name')}: {'ok' if c.get('ok') else ('not run' if c.get('ok') is None else 'failed')}"
                             for c in frame.get("checks") or []]}
        new = mj.copy_of(self.journal)
        eid = mj.next_id(new.get("escalations"), "e")
        new.setdefault("escalations", []).append({
            "id": eid, "opened_at": mj.now_iso(self.now()), "run_id": str(run_id or ""), "wave": str(wave or ""),
            "stop": stop, "options": opts, "shadow_row_id": (frame or {}).get("frame_id"),
            "channels": {"failure": self.tick_run_id}, "reminded_at": None, "answered_at": None, "answer": None,
            "answered_by": None, "via": None, "closed_at": None})
        aid = mj.next_id(new.get("actions"), "a")
        new.setdefault("actions", []).append({"id": aid, "at": mj.now_iso(self.now()), "tick_run_id": self.tick_run_id,
                                              "kind": "escalate", "args": {"escalation": eid, "stop": stop,
                                                                           **({"level5_skip": level5_skip} if level5_skip else {})},
                                              "result": "ok", "reason": reason,
                                              "frame_id": (frame or {}).get("frame_id"), "decision_id": None})
        mj.save(self.path, self.journal, new)
        self.journal = new
        from datetime import timedelta
        wait = float(self.params.get("max_wait_hours") or 24)
        remind = (self.now() + timedelta(hours=wait / 2)).strftime("%Y-%m-%dT%H:%MZ")  # tick_state rule 6
        body = oc.escalation_body(self.post_context(run_id, wave, session), stop, list(evidence or []),
                                  list(done or []), opts, eid, reminder_at=remind, level5=l5)
        thread = self._post_thread("ESCALATION", body)
        return {"ok": True, "result": eid, "action_id": aid, "genie_one": thread}

    # -- level 5 (build 1: shadow only) ------------------------------------------------------
    def monitor_dir(self) -> str:
        import os
        return os.path.dirname(self.path)

    def load_frame(self, frame_id: str):
        import json, os
        p = os.path.join(self.monitor_dir(), "frames", f"{frame_id}.json")
        if not os.path.isfile(p):
            return None
        with open(p) as f:
            return json.load(f)

    def shadow_frame_for(self, esc: dict):
        """The shadow frame an answer to `esc` labels (MC4 F5): the escalation's own frame when it is a
        shadow frame, else the newest shadow frame recorded after the escalation opened for the same run
        (the agent re-checked after an answer in words and reported instead of escalating again)."""
        own = self.load_frame(esc["shadow_row_id"]) if esc.get("shadow_row_id") else None
        if own and own.get("verdict") == "shadow":
            return own
        opened = str(esc.get("opened_at") or "")
        for f in reversed(self.journal.get("frames") or []):
            if f.get("verdict") == "shadow" and str(f.get("at") or "") >= opened:
                fr = self.load_frame(f.get("frame_id"))
                if fr and str(((fr.get("proposal") or {}).get("stop") or {}).get("run_id") or esc.get("run_id")) == str(esc.get("run_id")):
                    return fr
        return None

    @staticmethod
    def frame_option(frame: dict, options: list):
        """The id of the option whose action and args the frame allows, or None."""
        import level5_kinds as lk
        want = frame.get("allowed_action")
        for o in options or []:
            na = lk.norm_action(o)
            if want and na and lk._same(want, na):
                return str(o.get("id"))
        return None

    def _append_labelled(self, row: dict) -> None:
        """One line of <status_dir>/monitor/labelled.jsonl (B3: gitignored, next to the journal)."""
        import json, os
        with open(os.path.join(self.monitor_dir(), "labelled.jsonl"), "a") as f:
            f.write(json.dumps(row, sort_keys=True, default=str) + "\n")

    def build_key(self) -> str:
        """The followed build for per-build limits (B5): one journal is one build."""
        mon = self.journal.get("monitor") or {}
        return str(mon.get("started_at") or mon.get("build_job_id") or "journal")

    def precondition_results(self, wave, uc_exists=None) -> list:
        """Run wave `wave`'s preconditions now (W2 checks, seconds), for clear_owner_stop."""
        from preconditions import run_preconditions
        wv = next((w for w in self.manifest.get("waves") or [] if str(w.get("wave_id")) == str(wave)), None)
        if wv is None or not self.build_root:
            return []
        if uc_exists is None:
            from databricks.sdk import WorkspaceClient
            from databricks.sdk.errors import NotFound, PermissionDenied
            w = WorkspaceClient()
            getters = {"catalog": w.catalogs.get, "schema": w.schemas.get, "table": w.tables.get, "volume": w.volumes.read}

            def uc_exists(object_type, name):
                try:
                    getters[object_type](name)
                    return True
                except (NotFound, PermissionDenied):
                    return False
        return run_preconditions(wv.get("preconditions") or [], self.build_root, uc_exists)["results"]

    def level5_check(self, proposal: dict, inputs: dict | None = None, classifier: dict | None = None,
                     targets: list | None = None, run: dict | None = None, run_sql=None) -> dict:
        """Run the level 5 pipeline on the agent's proposal and record the frame (never acts).

        proposal: {kind, stop, options[{id, action, args, summary}], chosen, evidence[]}.
        inputs: what the kind helper needs (see level5_kinds); C14 adds run_id, task_keys and
        failed_wave from `run` and the proposal when missing. classifier: {"choice", "confidence"} from
        ai_decide (recorded only, B2). targets: names the chosen action touches (protection guard)."""
        import json, os
        import level5
        check = self.guard("level5_check")
        if check:
            return self._refuse("level5_check", {"kind": (proposal or {}).get("kind")}, check, "level 5")
        inp = dict(inputs or {})
        stop = (proposal or {}).get("stop") or {}
        if classifier is None and run_sql is not None:  # B2: ai_decide kind check, recorded only
            try:
                from monitor_policy import effective_policy
                kinds = list(((effective_policy(self.manifest) or {}).get("kinds") or {}).keys())
                classifier = level5.parse_classifier(run_sql(level5.classifier_sql(proposal or {}, kinds)))
            except Exception as e:
                classifier = None
                inp["classifier_error"] = f"{type(e).__name__}: {str(e)[:200]}"
        if run:
            inp.setdefault("run_id", str(run.get("run_id")))
            inp.setdefault("task_keys", sorted({t.get("task_key") for t in run.get("tasks") or [] if t.get("task_key")}))
        inp.setdefault("failed_wave", stop.get("wave"))
        if (proposal or {}).get("kind") == "clear_owner_stop" and "precondition_results" not in inp and stop.get("wave"):
            try:
                inp["precondition_results"] = self.precondition_results(stop["wave"])
            except Exception as e:  # recorded: the helper then escalates "not checked this tick"
                inp["precondition_error"] = f"{type(e).__name__}: {str(e)[:200]}"
        frame = level5.check(proposal or {}, {"manifest": self.manifest, "journal": self.journal,
                                              "tick_run_id": self.tick_run_id, "now": self.now(),
                                              "at": mj.now_iso(self.now()), "build_key": self.build_key(),
                                              "inputs": inp, "classifier": classifier, "targets": targets or []})
        d = os.path.join(self.monitor_dir(), "frames")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, f"{frame['frame_id']}.json"), "w") as f:
            json.dump(frame, f, indent=2, default=str)
        new = mj.copy_of(self.journal)
        new.setdefault("frames", []).append({k: frame.get(k) for k in (
            "frame_id", "at", "tick_run_id", "build_key", "kind", "verdict", "allowed_action", "proposal_sha")}
            | {"reasons": (frame.get("reasons") or [])[:3]})
        mj.save(self.path, self.journal, new)
        self.journal = new
        if frame["verdict"] in level5.COUNTED:
            self._append_labelled({"source": "monitor", "frame_id": frame["frame_id"], "at": frame["at"],
                                   "kind": frame["kind"], "build_key": frame["build_key"],
                                   "shadow_option": str((proposal or {}).get("chosen") or ""),
                                   "shadow_action": frame.get("allowed_action"), "proposal_sha": frame["proposal_sha"],
                                   "classifier": next((c for c in frame["checks"] if c["name"] == "classifier.ai_decide"), None)})
        aid = self._record("level5_check", {"kind": frame["kind"]}, frame["verdict"], "; ".join(frame["reasons"])[:500],
                           frame_id=frame["frame_id"])
        return {"ok": True, "result": frame["verdict"], "frame_id": frame["frame_id"], "frame": frame, "action_id": aid}

    def answer(self, escalation_id: str, answer: str, answered_by: str, via: str, close: bool = True) -> dict:
        """Record the owner's answer to an escalation (the agent then acts on the chosen option)."""
        new = mj.copy_of(self.journal)
        esc = next((e for e in new.get("escalations") or [] if e.get("id") == escalation_id), None)
        if esc is None:
            return {"ok": False, "result": f"refused: no escalation {escalation_id}", "action_id": None}
        esc.update(answered_at=mj.now_iso(self.now()), answer=str(answer)[:4000], answered_by=answered_by, via=via)
        if close:
            esc["closed_at"] = esc["answered_at"]
        mj.save(self.path, self.journal, new)
        self.journal = new
        frame = self.shadow_frame_for(esc)
        owner_option = answer_option(answer, esc.get("options") or [])
        if frame and owner_option:  # label the level 5 shadow row (L200-03 3.6) with the owner's option number
            frame_choice = self.frame_option(frame, esc.get("options") or [])
            self._append_labelled({"labels_for": frame["frame_id"], "at": mj.now_iso(self.now()),
                                   "escalation": escalation_id, "owner_option": owner_option,
                                   "frame_option": frame_choice, "answered_by": answered_by, "via": via,
                                   "same_option": frame_choice is not None and owner_option == frame_choice})
        aid = self._record("answer", {"escalation": escalation_id, "via": via}, "ok", "owner answer")
        return {"ok": True, "result": escalation_id, "action_id": aid}

    def close_escalation(self, escalation_id: str, outcome: str) -> dict:
        """Close an answered escalation once this tick has acted on the answer."""
        new = mj.copy_of(self.journal)
        esc = next((e for e in new.get("escalations") or [] if e.get("id") == escalation_id), None)
        if esc is None or esc.get("closed_at"):
            return {"ok": False, "result": f"refused: no open escalation {escalation_id}", "action_id": None}
        esc["closed_at"] = mj.now_iso(self.now())
        mj.save(self.path, self.journal, new)
        self.journal = new
        aid = self._record("answer", {"escalation": escalation_id, "outcome": str(outcome)[:500]}, "ok", "closed")
        return {"ok": True, "result": escalation_id, "action_id": aid}

    def repair(self, run_id, rerun_tasks: list, reason: str, rerun_dependent_tasks: bool = True, frame_id=None) -> dict:
        """Repair a finished run from the named task(s) with the run's own job parameters."""
        args = {"run_id": str(run_id), "rerun_tasks": list(rerun_tasks or []), "rerun_dependent_tasks": rerun_dependent_tasks}
        if frame_id:
            return self._refuse("repair", {**args, "frame_id": frame_id}, "live level 5 actions not built: frames are "
                                "shadow only (escalate with the frame)", reason)
        if not rerun_tasks:
            return self._refuse("repair", args, "no rerun_tasks", reason)
        run = jobs_api.get_run(self.api, run_id, include_history="true")
        check = self.guard("repair", run) or self.structure_check(run)
        if check:
            return self._refuse("repair", args, check, reason)
        history = [h for h in run.get("repair_history") or [] if h.get("type") == "REPAIR"]
        body = {"run_id": int(run_id), "rerun_tasks": list(rerun_tasks), "rerun_dependent_tasks": rerun_dependent_tasks}
        if history:
            body["latest_repair_id"] = int(history[-1]["id"])
        params = repair_parameters(run)
        if params:
            body["job_parameters"] = params
        try:
            resp = self.api.do("POST", f"{jobs_api.JOBS_API}/runs/repair", body=body)
        except Exception as e:
            msg = f"{type(e).__name__}: {str(e)[:300]}"
            if "job structure has changed" in str(e):
                msg = (f"refused: job structure changed since run {run_id} started; use fresh_run with "
                       f"skip_passed_from_run={run_id} ({msg})")
            aid = self._record("repair", args, msg if msg.startswith("refused") else f"error: {msg}", reason)
            return {"ok": False, "result": "refused" if msg.startswith("refused") else "error", "action_id": aid}
        new = mj.copy_of(self.journal)
        used = new.setdefault("budget_used", {})
        used["repairs"] = int(used.get("repairs") or 0) + 1
        mj.save(self.path, self.journal, new)
        self.journal = new
        aid = self._record("repair", {**args, "repair_id": resp.get("repair_id")}, "ok", reason)
        return {"ok": True, "result": resp.get("repair_id"), "action_id": aid}

    def fresh_run(self, job_parameters: dict | None, only: list | None, reason: str, frame_id=None) -> dict:
        """Start a fresh build run (for example restart_point.restart_plan's fresh_run)."""
        bj = str(self.params.get("build_job_id") or (self.journal.get("monitor") or {}).get("build_job_id") or "")
        args = {"job_id": bj, "job_parameters": dict(job_parameters or {}), "only": list(only or [])}
        if frame_id:
            return self._refuse("fresh_run", {**args, "frame_id": frame_id}, "live level 5 actions not built: frames "
                                "are shadow only (escalate with the frame)", reason)
        first = self.is_first_run()
        check = self.guard("fresh_run", first_run=first)
        if check:
            return self._refuse("fresh_run", args, check, reason)
        body = {}
        if job_parameters:
            body["job_parameters"] = {k: str(v) for k, v in job_parameters.items()}
        if only:
            body["only"] = list(only)
        try:
            resp = jobs_api.run_now(self.api, bj, **body)
        except Exception as e:
            aid = self._record("fresh_run", args, f"error: {type(e).__name__}: {str(e)[:300]}", reason)
            return {"ok": False, "result": "error", "action_id": aid}
        if not first:
            new = mj.copy_of(self.journal)
            used = new.setdefault("budget_used", {})
            used["fresh_runs"] = int(used.get("fresh_runs") or 0) + 1
            mj.save(self.path, self.journal, new)
            self.journal = new
        aid = self._record("fresh_run", {**args, "new_run_id": resp.get("run_id"), "first_run": first}, "ok", reason)
        return {"ok": True, "result": resp.get("run_id"), "action_id": aid}

    def lesson(self, text: str) -> dict:
        aid = self._record("lesson", {"text": str(text)[:2000]}, "ok", "lesson")
        return {"ok": True, "result": "recorded", "action_id": aid}

    def end_tick(self, run: dict | None, branch_head=None, ledger_updated_at=None, final_verdict=None) -> dict:
        """Advance the cursor to the state this tick saw (the next tick compares against it).

        The ledger time and branch head are read here with tick_check's own function, not taken from the
        caller, so the signature matches the next tick's (MC2 F10: an agent-supplied head or a missing
        ledger time made every later tick see "state changed" and never pause). The arguments are used
        only when the build root is unknown (tests)."""
        if self.build_root:
            ledger_updated_at, branch_head = signature_inputs(self.build_root, self.manifest,
                                                              str(self.params.get("branch") or ""))
        new = mj.copy_of(self.journal)
        if run:
            sig = signature(run, ledger_updated_at, branch_head)
            new["cursor"] = {**(new.get("cursor") or {}), **cursor_for(run, {"sig": sig}, branch_head),
                             "last_tick_at": mj.now_iso(self.now()), "last_tick_run_id": self.tick_run_id}
            seen_answers = self.owner_answers()
            if seen_answers:  # read when the tick opened: a later answer still wakes the next tick
                new["cursor"]["last_owner_item_id"] = seen_answers[-1]["id"]
            life = (run.get("state") or {}).get("life_cycle_state")
            # MC3c F8: build_verdict can finish while the run is still TERMINATING; all tasks ended is
            # enough (the signature covers task states, not the run's own state, so it still matches).
            tasks_done = bool(run.get("tasks")) and all(
                ((t.get("state") or {}).get("life_cycle_state") or "") in ("TERMINATED", "SKIPPED", "INTERNAL_ERROR")
                for t in run.get("tasks") or [])
            if final_verdict and (life in ("TERMINATED", "SKIPPED", "INTERNAL_ERROR") or tasks_done):
                new["final_report"] = {"run_id": str(run.get("run_id")), "at": mj.now_iso(self.now()),
                                       "verdict": final_verdict, "sig": sig,
                                       "repair_count": new["cursor"].get("repair_count")}
        else:  # no run yet (MC4 F2): record the tick so the next one is not a "first tick" again
            new["cursor"] = {**(new.get("cursor") or {}), "last_tick_at": mj.now_iso(self.now()),
                             "last_tick_run_id": self.tick_run_id}
        mj.save(self.path, self.journal, new)
        self.journal = new
        return {"ok": True, "result": (new.get("cursor") or {}).get("sig"), "action_id": None}
