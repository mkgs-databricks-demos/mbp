"""Freshness baseline per runtime target (backlog items 1 and 14, W4)."""

from datetime import datetime, timezone

from gate_helpers import fresh_since_problem, freshness_baseline, parse_iso, wave_start_ms
from waves_manifest import validate_manifest

RUN = datetime(2026, 12, 28, 10, 0, tzinfo=timezone.utc)
WAVE = datetime(2026, 12, 28, 11, 0, tzinfo=timezone.utc)


def test_baseline_values():
    assert freshness_baseline({}, RUN, WAVE) == (RUN, "run_start")
    assert freshness_baseline({"fresh_since": "run_start"}, RUN, WAVE) == (RUN, "run_start")
    assert freshness_baseline({"fresh_since": "wave_start"}, RUN, WAVE) == (WAVE, "wave_start")
    assert freshness_baseline({"fresh_since": "wave_start"}, RUN, None) == (RUN, "run_start (wave start unknown)")
    at, basis = freshness_baseline({"fresh_since": "2026-12-27T09:30:00Z"}, RUN, WAVE)
    assert at == datetime(2026, 12, 27, 9, 30, tzinfo=timezone.utc) and basis.startswith("fixed")
    assert freshness_baseline({"fresh_since": "yesterday"}, RUN, WAVE)[1].startswith("run_start (invalid")


def test_parse_iso_and_problems():
    assert parse_iso("2026-12-27T09:30:00") == datetime(2026, 12, 27, 9, 30, tzinfo=timezone.utc)
    assert parse_iso("nope") is None and parse_iso(None) is None
    assert fresh_since_problem(None) is None and fresh_since_problem("wave_start") is None
    assert fresh_since_problem("2026-12-27T09:30:00+01:00") is None
    assert "fresh_since must be" in fresh_since_problem("soon")


def test_wave_start_ms_reads_sync_preconditions_and_sessions():
    tasks = [{"task_key": "w2_sync", "start_time": 300}, {"task_key": "w2_sessions", "start_time": 200},
             {"task_key": "w2_preconditions", "start_time": 250}, {"task_key": "w1_sync", "start_time": 100},
             {"task_key": "w2_gate", "start_time": 50}, {"task_key": "w2_sync"}]

    class T:
        def __init__(self, k, s):
            self.task_key, self.start_time = k, s

    assert wave_start_ms(tasks, "2") == 200
    assert wave_start_ms([T("w3_sessions", 900)], "3") == 900
    assert wave_start_ms(tasks, "9") is None and wave_start_ms(None, "1") is None


def _m(target):
    return {"version": 1, "status_dir": ".build-status", "plans_dir": "docs/plans", "branch": "b",
            "runtime_targets": {"t": target},
            "waves": [{"wave_id": "1", "gate": ["x"], "runtime_gate": ["t"],
                       "sessions": [{"session_id": "01", "title": "a", "plan_file": "01.md", "scope": "s",
                                     "owned_paths": ["a/**"]}]}]}


def test_validator_checks_fresh_since():
    errors, _ = validate_manifest(_m({"type": "job", "name": "j", "fresh_since": "later"}))
    assert any("fresh_since must be" in e for e in errors)
    errors, warnings = validate_manifest(_m({"type": "job", "name": "j", "fresh_since": "wave_start",
                                             "require_fresh_deployment": False}))
    assert not any("fresh_since" in e for e in errors)
    assert any("fresh_since is ignored" in w for w in warnings)
    errors, warnings = validate_manifest(_m({"type": "job", "name": "j", "fresh_since": "wave_start"}))
    assert not any("fresh_since" in x for x in errors + warnings)
