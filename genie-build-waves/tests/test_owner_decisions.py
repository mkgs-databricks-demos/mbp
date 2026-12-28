"""Owner decisions recorded in Git (backlog item 10, W1)."""

import json

from gate_helpers import owner_decision_note, required_check_problems
from owner_decisions import (active_decisions, active_summary, decisions_path, load_decisions,
                             validate_decisions, wave_decisions)

M = {"plans_dir": "docs/plans", "waves": [
    {"wave_id": "1", "build": "b2", "sessions": [{"session_id": "01"}, {"session_id": "02"}]},
    {"wave_id": "2", "build": "b2", "sessions": [{"session_id": "03"}]}]}


def E(i, kind, **kw):
    e = {"id": f"od-{i}", "at": "2026-12-28T10:00:00Z", "build": "b2", "wave": "1", "decision": kind,
         "reason": "owner said so", "decided_by": "owner"}
    e.update(kw)
    return e


def test_load(tmp_path):
    p = decisions_path(str(tmp_path), M)
    assert p.endswith("docs/plans/owner_decisions.json")
    assert load_decisions(p) == ([], [])
    (tmp_path / "docs" / "plans").mkdir(parents=True)
    with open(p, "w") as f:
        f.write("{}")
    assert "must be a JSON array" in load_decisions(p)[1][0]
    with open(p, "w") as f:
        f.write("[")
    assert "unreadable" in load_decisions(p)[1][0]
    with open(p, "w") as f:
        json.dump([E(1, "pass_deferred", session_id="02")], f)
    assert len(load_decisions(p)[0]) == 1


def test_validate():
    good = [E(1, "pass_deferred", session_id="02"), E(2, "waive_check", check="tsc"),
            E(3, "waive_gate_line", gate_line="No stray files", wave="2"),
            E(4, "level5", decided_by="monitor_level5", frame_id="f1", policy_kind="listed_path_fix")]
    assert validate_decisions(good, M, build="b2") == ([], [])
    bad = [E(1, "pass_deferred"), E(1, "nope"), E(3, "pass_deferred", session_id="03"),
           E(4, "waive_check"), E(5, "waive_gate_line", wave="9"), E(6, "level5"),
           E(7, "pass_deferred", session_id="01", decided_by="monitor_level5"),
           {"id": "od-8"}, E(9, "waive_check", check="x", supersedes="od-99"), "x"]
    errors, _ = validate_decisions(bad, M, build="b2")
    for frag in ("needs session_id", "duplicate id", "decision must be one of", "not in wave 1",
                 "waive_check needs check", "wave '9' is not in the manifest", "needs frame_id",
                 "only they are", "missing at", "supersedes unknown id", "must be an object"):
        assert any(frag in e for e in errors), frag
    _, warnings = validate_decisions([E(1, "waive_check", check="x", build="b1"),
                                      E(2, "waive_check", check="y", expires_build="b2")], M, build="b2")
    assert any("inactive" in w and "od-1" in w for w in warnings)
    assert any("expired" in w for w in warnings)


def test_active_and_wave_decisions():
    entries = [E(1, "pass_deferred", session_id="02"), E(2, "waive_check", check="tsc"),
               E(3, "waive_check", check="eslint", build="b1"), E(4, "waive_check", check="old"),
               E(5, "waive_check", check="new", supersedes="od-4"),
               E(6, "waive_gate_line", gate_line="No stray files", wave="2"),
               E(7, "level5", decided_by="monitor_level5", frame_id="f", policy_kind="k"),
               E(8, "waive_check", check="exp", expires_build="b2")]
    act = active_decisions(entries, "b2")
    assert [e["id"] for e in act] == ["od-1", "od-2", "od-5", "od-6"]
    w1 = wave_decisions(act, "1")
    assert set(w1["deferred"]) == {"02"} and set(w1["waived"]) == {"tsc", "new"}
    assert set(wave_decisions(act, "2")["waived"]) == {"No stray files"}
    assert active_decisions([E(1, "waive_check", check="x", build=None)], None)  # no build labels
    lines = active_summary(act)
    assert lines[0].startswith("wave 1: session 02 deferred: od-1")


def test_required_checks_honour_waivers():
    wave = {"required_checks": ["tsc", "lint"]}
    gate = {"checks": [{"name": "tsc", "result": "fail"}, {"name": "lint", "result": "pass"}]}
    assert required_check_problems(wave, gate)
    assert required_check_problems(wave, gate, waived={"tsc"}) == []
    missing = {"checks": [{"name": "lint", "result": "pass"}]}
    assert required_check_problems(wave, missing, waived={"tsc"})  # waived but not reported: still a problem


def test_verdict_note():
    results = {"1": {"owner_decisions": {"deferred": {"02": "od-1"}, "waived": {"tsc": "od-2"}}},
               "2": {"status": "pass"}}
    note = owner_decision_note(results)
    assert note.startswith(" | OWNER_DECISIONS: 1 deferred: w1 02 (od-1); 1 waived: w1 'tsc' (od-2)")
    assert owner_decision_note({"1": {"status": "pass"}}) is None
