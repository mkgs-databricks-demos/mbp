"""Restart point after a fix (backlog item 40, design L300-03) and the restart plan."""

import copy

from restart_point import choose_restart_point, manifest_diff_hits, restart_plan
from session_status import reuse_decision, rerun_session_ids


def S(sid, owned, plan=None, depends=None, targets=None):
    s = {"session_id": sid, "title": sid, "owned_paths": owned, "plan_file": plan or f"{sid}.md"}
    if depends:
        s["depends_on"] = depends
    if targets:
        s["runtime_targets"] = targets
    return s


def M():
    return {
        "status_dir": ".build-status", "sessions_dir": "docs/sessions", "plans_dir": "docs/plans",
        "context_files": ["PROJECT_MEMORY.md"], "test_roots": ["tests"], "workflow": {"mode": "git"},
        "runtime_targets": {"space": {"type": "genie_space", "id": "x", "source_file": "resources/space.json"}},
        "waves": [
            {"wave_id": "0", "archived": True, "sessions": [S("00", ["legacy/**"])]},
            {"wave_id": "1", "sessions": [S("01", ["src/a/**"]), S("02", ["src/b/**"])]},
            {"wave_id": "2", "sessions": [S("03", ["src/schema.py"])]},
            {"wave_id": "3", "sessions": [S("04", ["src/c/**"], depends=["03"])]},
            {"wave_id": "4", "sessions": [S("05", ["src/d/**"], targets=["space"])]},
        ],
    }


def test_bakehouse_shape_fix_in_an_earlier_wave():
    r = choose_restart_point(M(), ["src/schema.py"], failed_wave="4")
    assert r["status"] == "ok" and r["wave"] == "2" and r["skipped_waves"] == ["1"]
    assert {a["session"] for a in r["affected"]} == {"03", "04"}  # 04 depends_on 03


def test_fix_only_in_the_failed_wave():
    r = choose_restart_point(M(), ["src/d/x.py"], failed_wave="4")
    assert r["wave"] == "4"


def test_never_later_than_the_failure():
    r = choose_restart_point(M(), ["src/d/x.py"], failed_wave="2")
    assert r["wave"] == "2"


def test_plan_file_and_context_file():
    assert choose_restart_point(M(), ["docs/plans/02.md"], failed_wave="3")["wave"] == "1"
    r = choose_restart_point(M(), ["PROJECT_MEMORY.md"], failed_wave="3")
    assert r["wave"] == "1" and len(r["affected"]) == 5


def test_test_file_of_an_owned_module():
    r = choose_restart_point(M(), ["tests/test_schema.py"], failed_wave="4")
    assert r["wave"] == "2"


def test_runtime_target_source():
    r = choose_restart_point(M(), ["resources/space.json"], failed_wave="4")
    assert r["wave"] == "4" and r["affected"][0]["session"] == "05"


def test_status_and_session_notes_are_ignored():
    r = choose_restart_point(M(), [".build-status/123/01.json", "docs/sessions/x.md"], failed_wave="3")
    assert r["status"] == "ok" and r["wave"] == "3" and r["affected"] == []


def test_unknown_paths():
    assert choose_restart_point(M(), ["README.md"], failed_wave="3")["status"] == "unknown"
    r = choose_restart_point(M(), ["legacy/x.py"], failed_wave="3")
    assert r["status"] == "unknown" and "archived" in r["unknown"][0]
    assert choose_restart_point(M(), ["src/a/x"], failed_wave="9")["status"] == "unknown"


def test_manifest_changes():
    before, after = M(), M()
    after["waves"][4]["sessions"][0]["scope"] = "new scope"
    r = choose_restart_point(after, ["docs/plans/waves.json"], "3", manifest_path="docs/plans/waves.json",
                             manifest_before=before)
    assert r["wave"] == "3"  # wave 4 scope change, failure in wave 3
    assert choose_restart_point(after, ["docs/plans/waves.json"], "3",
                                manifest_path="docs/plans/waves.json")["status"] == "unknown"
    reordered = M()
    reordered["waves"][1], reordered["waves"][2] = reordered["waves"][2], reordered["waves"][1]
    assert manifest_diff_hits(before, reordered)["unknown"]
    gate = M()
    gate["waves"][2]["gate"] = ["new check"]
    assert manifest_diff_hits(before, gate)["sessions"] == {"03": ["manifest: wave 2 gate fields changed"]}
    blackout = M()
    blackout["blackout_windows"] = [{"start": "x"}]
    assert manifest_diff_hits(before, blackout)["every"]
    desc = M()
    desc["description"] = "changed"
    assert manifest_diff_hits(before, desc) == {"sessions": {}, "every": [], "unknown": []}


def test_sync_disabled_uses_the_sessions_task():
    m = M()
    m["workflow"] = {"mode": "workspace"}
    point = choose_restart_point(m, ["src/d/x.py"], failed_wave="4")
    plan = restart_plan(m, point, {"05": {"status": "blocked", "iteration_failed": True, "pass": "first"}}, 7)
    assert plan["mode"] == "repair" and plan["task_key"] == "w4_sessions"


KEYS = ["w1_sync", "w1_sessions", "w1_gate", "w2_sync", "w2_sessions", "w2_gate", "w3_sync", "w3_sessions",
        "w3_gate", "w4_sync", "w4_sessions", "w4_continue", "w4_gate", "build_verdict"]


def test_plan_repair_when_only_first_pass_failures_rerun():
    point = choose_restart_point(M(), ["src/d/x.py"], failed_wave="4")
    runs = {"05": {"status": "blocked", "iteration_failed": True, "pass": "first"}}
    plan = restart_plan(M(), point, runs, 7, KEYS)
    assert plan == {"mode": "repair", "task_key": "w4_sync", "rerun_dependent_tasks": True,
                    "rerun_sessions": ["05"], "reason": "every session to re-run failed its iteration in the first pass"}


def test_plan_fresh_run_when_a_passed_session_is_affected():
    point = choose_restart_point(M(), ["src/schema.py"], failed_wave="4")
    runs = {"03": {"status": "pass"}, "04": {"status": "pass"},
            "05": {"status": "fail", "iteration_failed": True, "pass": "first"}}
    plan = restart_plan(M(), point, runs, 7, KEYS)
    assert plan["mode"] == "fresh_run"
    assert plan["rerun_sessions"] == ["03", "04", "05"]
    assert plan["job_parameters"] == {"skip_passed_from_run": "7", "rerun_sessions": "03,04,05"}
    assert plan["only"][0] == "w2_sync" and plan["only"][-1] == "build_verdict" and "w1_sync" not in plan["only"]
    assert "passed session" in plan["reason"]


def test_plan_fresh_run_for_a_continuation_pass_block():
    # Spike S1: the blocked status came from w1_continue; a repair from w1_sync would not re-run it.
    point = choose_restart_point(M(), ["src/b/fix.py"], failed_wave="1")
    runs = {"01": {"status": "pass"}, "02": {"status": "blocked", "iteration_failed": True, "pass": "continuation"},
            "03": {"status": None}, "04": {"status": None}, "05": {"status": None}}
    plan = restart_plan(M(), point, runs, 7, KEYS)
    assert plan["mode"] == "fresh_run" and "continuation" in plan["reason"]
    assert "01" not in plan["rerun_sessions"] and plan["rerun_sessions"][0] == "02"


def test_plan_inline_runner_is_always_a_fresh_run():
    point = choose_restart_point(M(), ["src/d/x.py"], failed_wave="4")
    runs = {"05": {"status": "blocked", "iteration_failed": False, "pass": "first"}}
    assert restart_plan(M(), point, runs, 7, KEYS, session_jobs=False)["mode"] == "fresh_run"


def test_plan_escalates_when_unknown():
    point = choose_restart_point(M(), ["README.md"], failed_wave="3")
    assert restart_plan(M(), point, {}, 7)["mode"] == "escalate"


def test_rerun_sessions_are_never_reused():
    facts = {"head": "abc", "not_committed": [], "plan_changed": False}
    ok = reuse_decision("7", "8", "0", {"status": "pass"}, facts=facts)
    assert ok["reuse"]
    forced = reuse_decision("7", "8", "0", {"status": "pass"}, facts=facts, forced=True)
    assert not forced["reuse"] and "rerun_sessions" in forced["reason"]
    assert rerun_session_ids("03, 04 05") == {"03", "04", "05"} and rerun_session_ids("") == set()


def test_plan_repair_runs_waves_after_the_failure_that_never_ran():
    point = choose_restart_point(M(), ["src/schema.py"], failed_wave="2")
    runs = {"03": {"status": "fail", "iteration_failed": True, "pass": "first"}, "04": {"status": None},
            "05": {"status": None}}
    plan = restart_plan(M(), point, runs, 7, KEYS)
    assert plan["mode"] == "repair" and plan["task_key"] == "w2_sync" and plan["rerun_sessions"] == ["03", "04", "05"]


def test_rerun_sessions_in_manifest_order_and_stable_only():
    # L5P T4: rerun_sessions came out as "02,01"; it follows the manifest order now.
    m = M()
    m["waves"][1]["sessions"].append(S("06", ["src/e/**"]))
    point = choose_restart_point(m, ["docs/plans/01.md"], failed_wave="1")
    runs = {"01": {"status": "pass"}, "02": {"status": "blocked", "iteration_failed": True, "pass": "first"},
            "06": {"status": "pass"}, "03": {"status": None}, "04": {"status": None}, "05": {"status": None}}
    plan = restart_plan(m, point, runs, 7, list(reversed(KEYS)))
    assert plan["rerun_sessions"][:2] == ["01", "02"]
    assert plan["only"] == restart_plan(m, point, runs, 7, KEYS)["only"]
