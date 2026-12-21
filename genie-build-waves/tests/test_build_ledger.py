"""Build ledger (backlog 12, 26, 31, P5): derived build state across runs."""

import json
import os

import build_ledger as bl

MANIFEST = {
    "status_dir": ".build-status",
    "branch": "feature",
    "waves": [
        {"wave_id": "1-0", "build": "1", "archived": True, "sessions": [{"session_id": "01"}]},
        {"wave_id": "2-0", "build": "2", "sessions": [{"session_id": "10"}, {"session_id": "11"}]},
        {"wave_id": "2-1", "build": "2", "sessions": [{"session_id": "12"}]},
        {"wave_id": "2-2", "build": "2", "sessions": [{"session_id": "13"}]},
    ],
}


def _write(root, run_id, name, payload, mtime):
    d = os.path.join(root, run_id)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    with open(p, "w") as f:
        if isinstance(payload, str):
            f.write(payload)
        else:
            json.dump(payload, f)
    os.utime(p, (mtime, mtime))


def _gate(wave, status, sessions, commit="abc1234", problems=None, **extra):
    return dict({"wave": wave, "status": status, "commit_sha": commit,
                 "sessions": {s: {"outcome": "complete"} for s in sessions},
                 **({"problems": problems} if problems else {})}, **extra)


def _api_run(run_id, start, repairs=()):
    return {"run_id": int(run_id), "start_time": start, "end_time": start + 1000,
            "state": {"result_state": "FAILED", "life_cycle_state": "INTERNAL_ERROR"},
            "repair_history": [{"type": "ORIGINAL", "start_time": start}]
            + [{"type": "REPAIR", "id": rid, "start_time": t, "end_time": t + 10, "state": {"result_state": "SUCCESS"}}
               for rid, t in repairs]}


def _two_run_build(root):
    """Run 100: 2-0 pass, 2-1 fail (session 12 blocked). Run 200 (fresh): 2-1 pass. 2-2 never runs."""
    _write(root, "100", "wave_2-0_sync.json", {"ok": True, "after": "s1"}, 1000)
    _write(root, "100", "wave_2-0_gate_result.json", _gate("2-0", "pass", ["10", "11"], "c20"), 1100)
    _write(root, "100", "wave_2-1_gate_result.json", _gate("2-1", "fail", ["12"], "", ["session 12 blocked"]), 1200)
    _write(root, "100", "wave_2-1_gate.json", {"carryover_files": [{"path": "docs/x.md", "kind": "summary"}],
                                               "stray_files": ["tmp/y"], "requests": []}, 1200)
    _write(root, "100", "12.json", {"status": "blocked", "blocking": "needs owner", "files_changed": ["src/a.py"],
                                    "progress": {"next": "rerun", "wait_id": ""},
                                    "requests": [{"from": "12", "to": "owner", "change": "approve"}]}, 1190)
    _write(root, "200", "wave_2-1_sync.json", {"ok": True, "after": "s2"}, 2000)
    _write(root, "200", "wave_2-1_gate_result.json", _gate("2-1", "pass", ["12"], "c21"), 2100)
    _write(root, "200", "12.json", {"status": "pass", "files_changed": ["src/a.py"]}, 2090)
    runs = bl.runs_from_api([_api_run("100", 1_000_000), _api_run("200", 2_000_000, [("r1", 2_500_000)])])
    return runs


def _ledger(root, runs=None, **kw):
    return bl.compute_ledger(MANIFEST, bl.read_status_root(str(root), MANIFEST), runs, now=0, **kw)


def test_latest_wins_across_runs_and_incomplete_build(tmp_path):
    runs = _two_run_build(str(tmp_path))
    led = _ledger(tmp_path, runs, generated_by_run="200", generated_by_task="build_verdict")
    by_wave = {w["wave"]: w for w in led["waves"]}
    assert [w["wave"] for w in led["waves"]] == ["2-0", "2-1", "2-2"]  # archived 1-0 left out
    assert by_wave["2-0"]["status"] == "pass" and by_wave["2-0"]["run_id"] == "100"
    assert by_wave["2-1"]["status"] == "pass" and by_wave["2-1"]["run_id"] == "200"
    assert by_wave["2-1"]["history"] == ["fail", "pass"] and by_wave["2-1"]["tried_in_runs"] == ["100", "200"]
    assert by_wave["2-2"]["status"] == "not_run"
    assert led["verdict"] == "BUILD_INCOMPLETE"
    assert bl.ledger_verdict_line(led) == "BUILD_INCOMPLETE: waves 2-2 not passed (2-2: never run)"
    assert led["build"] == "2" and led["generated_by_task"] == "build_verdict"
    assert led["branch"] == {"name": "feature", "last_synced_commit": "s2", "last_wave_commit": "c21"}


def test_budget_counts_fresh_runs_and_repairs(tmp_path):
    runs = _two_run_build(str(tmp_path))
    led = _ledger(tmp_path, runs)
    assert [r["kind"] for r in led["runs"]] == ["first", "fresh"]
    assert led["budget"] == {"fresh_runs": 1, "repairs": 1, "total": 2}
    assert led["runs"][1]["repairs"][0]["repair_id"] == "r1"


def test_pass_then_fail_is_incomplete(tmp_path):
    root = str(tmp_path)
    for w, s in (("2-0", ["10", "11"]), ("2-1", ["12"]), ("2-2", ["13"])):
        _write(root, "100", f"wave_{w}_gate_result.json", _gate(w, "pass", s), 1000)
    _write(root, "200", "wave_2-1_gate_result.json", _gate("2-1", "fail", ["12"], problems=["regressed"]), 2000)
    led = _ledger(tmp_path)
    assert led["verdict"] == "BUILD_INCOMPLETE"
    assert "2-1: fail, last tried in run 200" in bl.ledger_verdict_line(led)


def test_all_passed_is_complete(tmp_path):
    root = str(tmp_path)
    for w, s in (("2-0", ["10", "11"]), ("2-1", ["12"]), ("2-2", ["13"])):
        _write(root, "100", f"wave_{w}_gate_result.json", _gate(w, "pass", s), 1000)
    led = _ledger(tmp_path)
    assert led["verdict"] == "BUILD_COMPLETE"
    assert bl.ledger_verdict_line(led) == "BUILD_COMPLETE: 3 wave(s) passed across 1 run(s)"
    assert led["budget"]["total"] == 0


def test_checked_at_beats_mtime(tmp_path):
    root = str(tmp_path)
    # The older-looking file (by mtime) carries the newer checked_at, e.g. a restored folder.
    _write(root, "100", "wave_2-0_gate_result.json",
           _gate("2-0", "pass", ["10", "11"], checked_at="2026-12-19T10:00:00Z"), 1000)
    _write(root, "200", "wave_2-0_gate_result.json",
           _gate("2-0", "fail", ["10", "11"], checked_at="2026-12-19T09:00:00Z"), 5000)
    led = _ledger(tmp_path)
    w = led["waves"][0]
    assert w["status"] == "pass" and w["run_id"] == "100" and w["checked_at"] == "2026-12-19T10:00:00Z"


def test_stale_wave_when_sessions_changed(tmp_path):
    _write(str(tmp_path), "100", "wave_2-0_gate_result.json", _gate("2-0", "pass", ["10"]), 1000)
    led = _ledger(tmp_path)
    w = led["waves"][0]
    assert w["status"] == "stale" and w["problems"][0].startswith("stale:")
    assert led["verdict"] == "BUILD_INCOMPLETE"


def test_gate_sessions_as_list_are_accepted(tmp_path):
    g = _gate("2-1", "pass", [])
    g["sessions"] = [{"session_id": "12"}]
    _write(str(tmp_path), "100", "wave_2-1_gate_result.json", g, 1000)
    assert {w["wave"]: w["status"] for w in _ledger(tmp_path)["waves"]}["2-1"] == "pass"


def test_pass_without_commit_is_a_pass(tmp_path):
    _write(str(tmp_path), "100", "wave_2-1_gate_result.json", _gate("2-1", "pass", ["12"], commit=""), 1000)
    w = {w["wave"]: w for w in _ledger(tmp_path)["waves"]}["2-1"]
    assert w["status"] == "pass" and w["commit_sha"] is None


def test_unreadable_file_is_a_problem_not_a_crash(tmp_path):
    _write(str(tmp_path), "100", "wave_2-0_gate_result.json", "{not json", 1000)
    _write(str(tmp_path), "100", "wave_2-0_sync.json", {"ok": True, "after": "s1"}, 900)
    led = _ledger(tmp_path)
    assert any("unreadable" in p for p in led["problems"])
    assert led["waves"][0]["status"] == "not_run"
    assert [r["run_id"] for r in led["runs"]] == ["100"]  # the sync result still makes it a build run


def test_runs_without_build_files_are_not_members(tmp_path):
    _write(str(tmp_path), "050", "wave_1-0_gate_result.json", _gate("1-0", "pass", ["01"]), 500)  # archived wave
    _write(str(tmp_path), "100", "wave_2-0_gate_result.json", _gate("2-0", "pass", ["10", "11"]), 1000)
    led = _ledger(tmp_path)
    assert [r["run_id"] for r in led["runs"]] == ["100"] and led["budget"]["fresh_runs"] == 0


def test_uncommitted_files_for_waves_not_passed(tmp_path):
    root = str(tmp_path)
    _write(root, "100", "wave_2-1_gate_result.json", _gate("2-1", "fail", ["12"], ""), 1200)
    _write(root, "100", "wave_2-1_gate.json", {"carryover_files": [{"path": "docs/x.md"}], "stray_files": ["tmp/y"]}, 1200)
    _write(root, "100", "12.json", {"status": "blocked", "files_changed": ["src/a.py"],
                                    "requests": [{"from": "12", "to": "owner", "change": "approve"}]}, 1190)
    led = _ledger(tmp_path)
    kinds = sorted((u["kind"], u["path"]) for u in led["uncommitted"])
    assert kinds == [("carryover", "docs/x.md"), ("session_code", "src/a.py"), ("stray", "tmp/y")]
    assert led["requests"]["open"][0]["change"] == "approve" and led["requests"]["open"][0]["session_id"] == "12"
    s = {s["session_id"]: s for s in led["sessions"]}["12"]
    assert s["status"] == "blocked"


def test_passed_waves_leave_nothing_uncommitted(tmp_path):
    runs = _two_run_build(str(tmp_path))
    led = _ledger(tmp_path, runs)
    assert led["uncommitted"] == [] and led["requests"]["open"] == []
    assert {s["session_id"]: s["status"] for s in led["sessions"]} == {"12": "pass"}


def test_framework_requests_deduplicated_across_runs(tmp_path):
    root = str(tmp_path)
    req = {"from": "12", "to": "framework", "component": "Runner", "change": "document X", "why": "y"}
    _write(root, "100", "wave_2-1_gate_result.json", _gate("2-1", "fail", ["12"]), 1200)
    _write(root, "100", "12.json", {"status": "fail", "requests": [req]}, 1100)
    _write(root, "200", "wave_2-1_gate_result.json", _gate("2-1", "pass", ["12"]), 2200)
    _write(root, "200", "12.json", {"status": "pass", "requests": [req]}, 2100)
    led = _ledger(tmp_path)
    fw = led["requests"]["framework"]
    assert len(fw) == 1 and fw[0]["component"] == "runner" and fw[0]["first_run"] == "100" and fw[0]["count"] == 2
    assert bl.framework_requests_line(led) == "FRAMEWORK_REQUESTS: 1"
    assert led["requests"]["open"] == []  # framework requests never count as open project requests


def test_framework_request_repeated_by_gate_counts_once_per_run(tmp_path):
    # Scratch Run A: the wave gate copies its session's requests, so one run has the request twice.
    root = str(tmp_path)
    req = {"from": "10", "to": "framework", "component": "docs", "change": "fix README", "why": "y"}
    _write(root, "100", "wave_2-0_gate_result.json", _gate("2-0", "pass", ["10", "11"]), 1200)
    _write(root, "100", "wave_2-0_gate.json", {"requests": [req]}, 1200)
    _write(root, "100", "10.json", {"status": "pass", "requests": [req]}, 1100)
    fw = _ledger(tmp_path)["requests"]["framework"]
    assert len(fw) == 1 and fw[0]["count"] == 1 and fw[0]["first_run"] == "100"


def test_iso_utc_zero_end_time_is_none():
    # The Jobs API reports end_time 0 while a run is still going; that is not 1970-01-01.
    assert bl.iso_utc(0) is None and bl.iso_utc(0.0) is None
    assert bl.iso_utc(1_000_000_000_000) == "2001-09-09T01:46:40Z"


def test_string_requests_are_owner_requests_and_problems(tmp_path):
    root = str(tmp_path)
    _write(root, "100", "wave_2-1_gate_result.json", _gate("2-1", "fail", ["12"]), 1200)
    _write(root, "100", "12.json", {"status": "fail", "requests": ["please decide X"]}, 1100)
    led = _ledger(tmp_path)
    assert led["requests"]["open"][0]["to"] == "owner" and led["requests"]["open"][0]["change"] == "please decide X"
    assert sum("plain string" in p for p in led["problems"]) == 1  # reported once, not per loop


def test_string_requests_in_passed_waves_still_reported(tmp_path):
    _write(str(tmp_path), "100", "wave_2-1_gate_result.json", _gate("2-1", "pass", ["12"]), 1200)
    _write(str(tmp_path), "100", "12.json", {"status": "pass", "requests": ["note for owner"]}, 1100)
    led = _ledger(tmp_path)
    assert any("plain string" in p for p in led["problems"]) and led["requests"]["open"] == []


def test_framework_request_without_component_is_reported(tmp_path):
    norm, problem = bl.normalise_request({"to": "framework", "change": "x"}, "here")
    assert norm["component"] is None and "without a known component" in problem
    norm, problem = bl.normalise_request({"to": "07", "change": "x"}, "here")
    assert problem is None and norm["to"] == "07"


def test_no_api_data_orders_runs_by_files(tmp_path):
    root = str(tmp_path)
    _write(root, "900", "wave_2-0_gate_result.json", _gate("2-0", "fail", ["10", "11"]), 1000)
    _write(root, "100", "wave_2-0_gate_result.json", _gate("2-0", "pass", ["10", "11"]), 2000)
    led = _ledger(tmp_path, runs=None)
    assert [r["run_id"] for r in led["runs"]] == ["900", "100"] and led["budget"] == {"fresh_runs": 1, "repairs": 0, "total": 1}


def test_missing_status_root_gives_empty_incomplete_ledger(tmp_path):
    led = bl.compute_ledger(MANIFEST, bl.read_status_root(str(tmp_path / "nope"), MANIFEST), {}, now=0)
    assert led["verdict"] == "BUILD_INCOMPLETE" and led["runs"] == [] and led["budget"]["total"] == 0


def test_write_ledger_round_trip(tmp_path):
    runs = _two_run_build(str(tmp_path))
    led = _ledger(tmp_path, runs, monitor_journal=[{"kind": "lesson", "text": "t"}])
    path = bl.ledger_path(str(tmp_path), ".")
    bl.write_ledger(path, led)
    with open(path) as f:
        assert json.load(f) == json.loads(json.dumps(led, default=str))
    assert not os.path.exists(path + ".tmp")
    assert led["monitor_journal"][0]["kind"] == "lesson"


def test_skills_list_the_same_framework_components():
    """Runner and integrator skills name exactly the components the ledger accepts."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    expected = ", ".join(f"`{c}`" for c in bl.FRAMEWORK_COMPONENTS)
    with open(os.path.join(root, "src", "skills", "genie-build-session-runner", "SKILL.md")) as f:
        runner = f.read()
    with open(os.path.join(root, "src", "skills", "genie-build-wave-integrator", "SKILL.md")) as f:
        integrator = f.read()
    assert f"one of {expected}" in runner
    assert ", ".join(f"`{c}`" for c in bl.FRAMEWORK_COMPONENTS[:-1]) + f" or `{bl.FRAMEWORK_COMPONENTS[-1]}`" in integrator
    assert '"to": "09 | owner | framework"' in runner and '"to": "09 | owner | framework"' in integrator


def test_read_status_root_ignores_ledger_and_verdict_files(tmp_path):
    root = str(tmp_path)
    _write(root, "100", "wave_2-0_gate_result.json", _gate("2-0", "pass", ["10", "11"]), 1000)
    _write(root, "100", "build_verdict.json", {"passed": True}, 1000)
    _write(root, "100", "99.json", {"status": "pass"}, 1000)  # not a manifest session
    with open(os.path.join(root, bl.LEDGER_FILE), "w") as f:
        f.write("{}")
    rec = bl.read_status_root(root, MANIFEST)
    assert list(rec) == ["100"] and rec["100"]["sessions"] == {}


# --- phase 2 and 3: checked_at ordering, refresh_ledger (Jobs API + write) --------------------------

def test_checked_at_beats_mtime(tmp_path):
    """A copied folder gives the older result the newer mtime; checked_at still orders them."""
    root = str(tmp_path)
    _write(root, "100", "wave_2-0_gate_result.json",
           _gate("2-0", "fail", ["10", "11"], checked_at="2026-12-01T10:00:00Z"), 5000)
    _write(root, "200", "wave_2-0_gate_result.json",
           _gate("2-0", "pass", ["10", "11"], checked_at="2026-12-02T10:00:00Z"), 1000)
    w = bl.compute_ledger(MANIFEST, bl.read_status_root(root, MANIFEST), {})["waves"][0]
    assert w["status"] == "pass" and w["run_id"] == "200" and w["checked_at"] == "2026-12-02T10:00:00Z"
    assert w["history"] == ["fail", "pass"]


class FakeJobsApi:
    """runs/get (with repair history) and runs/list for one job."""

    def __init__(self, runs, job_id=42, fail=False):
        self.runs = {str(r["run_id"]): dict(r, job_id=job_id) for r in runs}
        self.job_id = job_id
        self.fail = fail
        self.calls = []

    def do(self, method, path, query=None, body=None):
        self.calls.append((path, dict(query or {})))
        if self.fail:
            raise RuntimeError("PERMISSION_DENIED")
        if path.endswith("/jobs/runs/get"):
            assert query["include_history"] == "true"
            return dict(self.runs[str(query["run_id"])])
        if path.endswith("/jobs/runs/list"):
            assert query["job_id"] == str(self.job_id)
            return {"runs": [{"run_id": int(k)} for k in sorted(self.runs, reverse=True)]}
        raise AssertionError(path)


def _build_root(tmp_path):
    build_root = str(tmp_path / "proj")
    _two_run_build(os.path.join(build_root, MANIFEST["status_dir"]))
    mpath = os.path.join(build_root, "waves.json")
    with open(mpath, "w") as f:
        json.dump(MANIFEST, f)
    return build_root, mpath


def test_refresh_ledger_reads_api_and_writes_file(tmp_path):
    build_root, mpath = _build_root(tmp_path)
    api = FakeJobsApi([_api_run("100", 1_000_000, repairs=[("r1", 1_100_000)]),
                       _api_run("200", 2_000_000, repairs=[("r2", 2_100_000), ("r3", 2_200_000)]),
                       _api_run("300", 3_000_000)])
    led = bl.refresh_ledger(api, MANIFEST, build_root, run_id="200", task="build_verdict", manifest_path=mpath)
    assert [r["run_id"] for r in led["runs"]] == ["100", "200"]
    assert led["budget"] == {"fresh_runs": 1, "repairs": 3, "total": 4}
    assert led["generated_by_run"] == "200" and led["generated_by_task"] == "build_verdict"
    assert led["repair_id"] == "r3" and len(led["manifest"]["sha256"]) == 64
    assert not any("Jobs API" in p or "not from job" in p for p in led["problems"])
    with open(bl.ledger_path(build_root, MANIFEST["status_dir"])) as f:
        assert json.load(f) == json.loads(json.dumps(led, default=str))
    # Run 300 is the job's but has no status folder: not read.
    assert not any(c[1].get("run_id") == "300" for c in api.calls)


def test_refresh_ledger_copies_valid_journal_entries_in_order(tmp_path):
    build_root, mpath = _build_root(tmp_path)
    manifest = {**MANIFEST, "plans_dir": "custom/plans"}
    plans = tmp_path / "proj" / "custom" / "plans"
    plans.mkdir(parents=True)
    journal = plans / "monitor.journal.json"
    lesson = {"at": "2026-12-21T13:23:54Z", "monitor_session": "monitor-1",
              "run_id": "200", "kind": "lesson", "text": "Status can arrive after cancellation."}
    action = {**lesson, "at": "2026-12-21T13:24:00Z", "kind": "action", "text": "Reported stale status."}
    journal.write_text(json.dumps([lesson, {**lesson, "kind": "approval"}, action]), encoding="utf-8")
    led = bl.refresh_ledger(None, manifest, build_root, run_id="200", task="build_verdict", manifest_path=mpath)
    with open(bl.ledger_path(build_root, MANIFEST["status_dir"])) as f:
        persisted = json.load(f)
    assert persisted["monitor_journal"] == [lesson, action]
    assert "monitor.journal.json: invalid entry 2" in persisted["problems"]
    assert persisted["verdict"] == led["verdict"]


def test_monitor_journal_default_missing_invalid_and_outside_root(tmp_path):
    assert bl.read_monitor_journal(str(tmp_path), {}) == ([], [])
    plans = tmp_path / "docs" / "plans"
    plans.mkdir(parents=True)
    journal = plans / "monitor.journal.json"
    journal.write_text("not JSON", encoding="utf-8")
    assert bl.read_monitor_journal(str(tmp_path), {}) == (
        [], ["monitor.journal.json: unreadable (JSONDecodeError)"])
    assert bl.read_monitor_journal(str(tmp_path), {"plans_dir": "../other"}) == (
        [], ["monitor.journal.json: plans_dir must be relative to build_root"])


def test_refresh_ledger_without_api_still_writes_and_says_so(tmp_path):
    build_root, mpath = _build_root(tmp_path)
    for api in (None, FakeJobsApi([], fail=True)):
        led = bl.refresh_ledger(api, MANIFEST, build_root, run_id="200", task="w2-1_gate", manifest_path=mpath)
        assert led["budget"]["repairs"] == 0 and len(led["runs"]) == 2
        assert any("repairs not counted" in p for p in led["problems"])
        assert os.path.isfile(bl.ledger_path(build_root, MANIFEST["status_dir"]))


def test_refresh_ledger_reports_foreign_status_folders(tmp_path):
    build_root, mpath = _build_root(tmp_path)
    api = FakeJobsApi([_api_run("200", 2_000_000)])  # run 100's folder is not from this job
    led = bl.refresh_ledger(api, MANIFEST, build_root, run_id="200", task="build_verdict", manifest_path=mpath)
    assert any(p.startswith("status folders not from job 42: 100") for p in led["problems"])
    assert [r["run_id"] for r in led["runs"]] == ["100", "200"]  # still counted from its files
