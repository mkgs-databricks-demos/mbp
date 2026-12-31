"""Level 5 pipeline and build-1 kind helpers (L200-04 3.2-3.5, plan 2026-12-31)."""

import copy
from datetime import datetime, timezone

import level5
import level5_kinds as lk


def S(sid, owned, depends=None):
    s = {"session_id": sid, "title": sid, "owned_paths": owned, "plan_file": f"{sid}.md"}
    if depends:
        s["depends_on"] = depends
    return s


def M(policy=None, **extra):
    m = {"status_dir": ".build-status", "sessions_dir": "docs/sessions", "plans_dir": "docs/plans", "test_roots": ["tests"],
         "workflow": {"mode": "git", "sync_branch": True}, "branch": "f",
         "waves": [{"wave_id": "1", "sessions": [S("01", ["src/a/**"])]},
                   {"wave_id": "2", "sessions": [S("02", ["src/schema.py"])],
                    "preconditions": [{"name": "flag", "check": "file_exists", "path": "flags/ok", "hint": "create it"}]},
                   {"wave_id": "3", "sessions": [S("03", ["src/c/**"], depends=["02"])]}]}
    if policy is not False:
        m["authorization_policy"] = {"monitor_policy": policy or {"kinds": {
            "choose_restart_point": {}, "clear_owner_stop": {}, "accept_identical_artifact": {}, "run_named_job": {"jobs": ["j"]}}}}
    m.update(extra)
    return m


KEYS = ["w1_sync", "w1_sessions", "w1_gate", "w2_sync", "w2_preconditions", "w2_sessions", "w2_gate",
        "w3_sync", "w3_sessions", "w3_gate", "build_verdict"]
NOW = datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc)


def P(kind, action, args, stop=None):
    return {"kind": kind, "stop": stop or {}, "options": [{"id": "1", "action": action, "args": args},
                                                           {"id": "2", "action": "none", "args": {}}], "chosen": "1", "evidence": []}


def ctx(manifest, inputs, journal=None, **kw):
    return {"manifest": manifest, "journal": journal or {}, "tick_run_id": "77", "now": NOW, "at": "2026-12-31T12:00:00Z",
            "build_key": "100", "inputs": inputs, **kw}


RP_INPUTS = {"changed_paths": ["src/c/x.py"], "failed_wave": "3", "run_id": "100", "task_keys": KEYS,
             "session_runs": {"03": {"status": "fail", "iteration_failed": True, "pass": "first"}}}


def test_restart_point_shadow_frame():
    f = level5.check(P("choose_restart_point", "repair", {"run_id": "100", "rerun_tasks": ["w3_sync"],
                                                           "rerun_dependent_tasks": True}), ctx(M(), RP_INPUTS))
    assert f["verdict"] == "shadow" and f["allowed_action"] == {"action": "repair", "args": {"run_id": "100", "rerun_tasks": ["w3_sync"]}}
    assert f["frame_id"] == "f-77-1" and f["policy_line"] == "kinds.choose_restart_point (shadow, 0 of 5 used)"
    assert [c["name"] for c in f["checks"]][:3] == ["guard.protected", "guard.blackout", "policy.per_build"]


def test_restart_point_earlier_wave_like_bakehouse3():
    # a fix in wave 2's file after wave 3 failed: restart from w2, not w3 (L300-03)
    inputs = {**RP_INPUTS, "changed_paths": ["src/schema.py"],
              "session_runs": {"02": {"status": "pass"}, "03": {"status": "fail", "iteration_failed": True, "pass": "first"}}}
    wrong = level5.check(P("choose_restart_point", "repair", {"rerun_tasks": ["w3_sync"]}), ctx(M(), inputs))
    assert wrong["verdict"] == "escalate" and "differs from the restart point" in wrong["reasons"][0]
    det = next(c for c in wrong["checks"] if c["name"] == "helper.choose_restart_point")["detail"]
    assert det["wave"] == "2" and det["plan"]["mode"] == "fresh_run"


def test_unknown_change_escalates():
    inputs = {**RP_INPUTS, "changed_paths": ["somewhere/else.txt"]}
    f = level5.check(P("choose_restart_point", "repair", {"rerun_tasks": ["w3_sync"]}), ctx(M(), inputs))
    assert f["verdict"] == "escalate" and f["reasons"][0].startswith("restart point unknown")


def test_guard_runs_before_helpers():
    m = M(protected_resources=[{"type": "job", "name_pattern": "prod*", "reason": "prod"}])
    f = level5.check(P("choose_restart_point", "repair", {"rerun_tasks": ["w3_sync"]}), ctx(m, RP_INPUTS, targets=["prod-x"]))
    assert f["verdict"] == "escalate" and f["checks"][-1]["name"] == "guard.protected"
    m = M(blackout_windows=[{"start": "2026-12-31T06:00", "end": "2026-12-31T08:00", "tz": "America/New_York", "reason": "r"}])
    f = level5.check(P("choose_restart_point", "repair", {"rerun_tasks": ["w3_sync"]}), ctx(m, RP_INPUTS))
    assert f["verdict"] == "escalate" and f["checks"][-1]["name"] == "guard.blackout"


def test_no_policy_unlisted_kind_and_limit():
    assert level5.check(P("choose_restart_point", "repair", {}), ctx(M(False), RP_INPUTS))["reasons"] == [
        "no monitor_policy in the manifest: level 5 is off"]
    assert "not listed" in level5.check(P("rerender_setup", "x", {}), ctx(M(), {}))["reasons"][0]
    j = {"frames": [{"kind": "choose_restart_point", "verdict": "shadow", "build_key": "100"}] * 5}
    f = level5.check(P("choose_restart_point", "repair", {"rerun_tasks": ["w3_sync"]}), ctx(M(), RP_INPUTS, journal=j))
    assert f["reasons"] == ["choose_restart_point: per-build limit used (5 of 5)"]
    off = M({"kinds": {"choose_restart_point": {"per_build": 0}}})
    assert "limit used (0 of 0)" in level5.check(P("choose_restart_point", "repair", {}), ctx(off, RP_INPUTS))["reasons"][0]


def test_listed_but_not_built_escalates():
    f = level5.check(P("run_named_job", "run_job", {"name": "j"}), ctx(M(), {}))
    assert f["verdict"] == "escalate" and f["reasons"][0].startswith("helper not built for run_named_job")


def test_live_is_shadow_in_build_1():
    m = M({"level5_mode": "live", "kinds": {"choose_restart_point": {"mode": "live"}}})
    f = level5.check(P("choose_restart_point", "repair", {"rerun_tasks": ["w3_sync"]}), ctx(m, RP_INPUTS))
    assert f["verdict"] == "shadow"


def test_classifier_recorded_not_gating():
    f = level5.check(P("choose_restart_point", "repair", {"rerun_tasks": ["w3_sync"]}),
                     ctx(M(), RP_INPUTS, classifier={"choice": "none", "confidence": 0.95}))
    c = next(c for c in f["checks"] if c["name"] == "classifier.ai_decide")
    assert c["ok"] is False and c["gating"] is False and f["verdict"] == "shadow"


def test_clear_owner_stop():
    prop = P("clear_owner_stop", "repair", {"rerun_tasks": ["w2_preconditions"]}, stop={"wave": "2", "precondition": "flag"})
    ok = {"run_id": "100", "precondition_results": [{"name": "flag", "result": "pass", "detail": "flags/ok exists"}]}
    assert level5.check(prop, ctx(M(), ok))["verdict"] == "shadow"
    bad = {"run_id": "100", "precondition_results": [{"name": "flag", "result": "fail", "detail": "flags/ok not found", "hint": "create it"}]}
    f = level5.check(prop, ctx(M(), bad))
    assert f["verdict"] == "escalate" and "hint: create it" in f["reasons"][0]
    other = P("clear_owner_stop", "repair", {"rerun_tasks": ["w2_preconditions"]}, stop={"wave": "2", "precondition": "nope"})
    assert "no precondition of wave 2" in level5.check(other, ctx(M(), ok))["reasons"][0]


def test_identical_artifact():
    prop = P("accept_identical_artifact", "accept_artifact", {"target": "space", "wave": "2"}, stop={"target": "space"})
    art = {"space": {"compared": True, "differences": [], "checked_at": "2026-12-31T11:00:00Z",
                     "inputs_changed_at": "2026-12-31T10:00:00Z", "wave": "2"}}
    assert level5.check(prop, ctx(M(), {"artifacts": art}))["verdict"] == "shadow"
    diff = copy.deepcopy(art); diff["space"]["differences"] = ["/instructions/0"]
    assert "deployed differs" in level5.check(prop, ctx(M(), {"artifacts": diff}))["reasons"][0]
    old = copy.deepcopy(art); old["space"]["checked_at"] = "2026-12-31T09:00:00Z"
    assert "not newer than its inputs" in level5.check(prop, ctx(M(), {"artifacts": old}))["reasons"][0]


def test_frame_ids_sha_and_helper_errors():
    a = {"kind": "k", "options": [], "chosen": "1"}
    assert level5.proposal_sha(a) == level5.proposal_sha({"chosen": "1", "options": [], "kind": "k"})
    j = {"frames": [{"tick_run_id": "77"}]}
    assert level5.next_frame_id(j, "77") == "f-77-2" and level5.next_frame_id(j, "78") == "f-78-1"
    assert lk.run_helper("choose_restart_point", {}, {"failed_wave": None}, None)["ok"] is False


def test_replay_of_mc3_stops_never_gives_another_action():
    # MC3 e-0001 (session blocked on a gitignored flag) and a platform window: no listed kind fits,
    # so level 5 escalates and the owner's level 4 choice stands.
    for kind in ("none", "platform_window"):
        f = level5.check({"kind": kind, "options": [{"id": "1", "action": "repair", "args": {"rerun_tasks": ["w1_sessions"]}}],
                          "chosen": "1"}, ctx(M(), {}))
        assert f["verdict"] == "escalate" and f["allowed_action"] is None


def test_classifier_sql_and_parse():
    import base64, json, re
    sql = level5.classifier_sql({"stop": {"wave": "2", "text": "it's a 'quoted' stop"}, "evidence": ["x"], "options": []},
                                ["choose_restart_point"])
    assert "ai_decide(" in sql and "map('version', '2.0')" in sql and "'quoted'" not in sql
    q = json.loads(base64.b64decode(re.findall(r"unbase64\('([^']+)'\)", sql)[1]))
    assert set(q["kind"]["criteria"]) == {"choose_restart_point", "none"} and q["kind"]["type"] == "choice"
    res = {"response": {"answers": {"kind": {"type": "choice", "choice": "none", "confidence": 0.9}}}}
    assert level5.parse_classifier(json.dumps(res)) == {"choice": "none", "confidence": 0.9, "probabilities": None}
    assert level5.parse_classifier("not json") is None
