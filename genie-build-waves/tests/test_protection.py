"""Tests for protection.py (P6 protected_resources / blackout_windows manifest validation)."""

import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "notebooks"))

from protection import (  # noqa: E402
    DEFAULT_MARGIN_MINUTES,
    RESOURCE_TYPES,
    margin_minutes,
    parse_local,
    pattern_matches,
    validate_protection,
)
from waves_manifest import validate_manifest  # noqa: E402

NOW = datetime(2026, 12, 22, 15, 0, tzinfo=timezone.utc)  # 10:00 America/New_York
FUTURE = {"start": "2027-01-04T08:00", "end": "2027-01-04T10:30", "tz": "America/New_York", "reason": "demo"}


def v(m):
    return validate_protection(m, now=NOW)


def test_all_eight_types_are_kept():
    assert RESOURCE_TYPES == ("uc_object", "volume_path", "clean_room", "job", "pipeline", "app",
                              "workspace_path", "serving_endpoint")


def test_absent_fields_are_fine():
    assert v({}) == ([], [])
    assert v({"protected_resources": [], "blackout_windows": []}) == ([], [])


def test_valid_entries_of_every_type_pass():
    m = {"protected_resources": [{"type": t, "name_pattern": f"demo-{t}-*", "reason": "r"} for t in RESOURCE_TYPES],
         "blackout_windows": [FUTURE], "blackout_margin_minutes": 15}
    assert v(m) == ([], [])


def test_resource_shape_errors():
    errs, _ = v({"protected_resources": {"type": "app"}})
    assert errs and "must be a list" in errs[0]
    errs, _ = v({"protected_resources": ["x", {"type": "table", "name_pattern": "a", "reason": "r"},
                                         {"type": "app", "name_pattern": "", "reason": "r"},
                                         {"type": "app", "name_pattern": " a", "reason": "r"},
                                         {"type": "app", "name_pattern": "a"}]})
    assert any("[0]: must be an object" in e for e in errs)
    assert any("[1]: type must be one of" in e and "'table'" in e for e in errs)
    assert any("[2]: name_pattern must be a non-empty string" in e for e in errs)
    assert any("[3]: name_pattern" in e and "whitespace" in e for e in errs)
    assert any("[4]: reason must be a non-empty string" in e for e in errs)


def test_resource_warnings_unknown_key_duplicate_and_match_all():
    _, warns = v({"protected_resources": [
        {"type": "uc_object", "name_pattern": "Cat.S.*", "reason": "r", "note": "x"},
        {"type": "uc_object", "name_pattern": "cat.s.*", "reason": "r"},
        {"type": "job", "name_pattern": "*", "reason": "r"}]})
    assert any("[0]: unknown keys ['note']" in w for w in warns)
    assert any("[1]: duplicate" in w for w in warns)  # uc_object patterns compare case-insensitively
    assert any("[2]: name_pattern '*' matches every job" in w for w in warns)


def test_pattern_matches_case_rules():
    assert pattern_matches("uc_object", "HLS_FDE.Demo_1.T", "hls_fde.demo_*.*")
    assert pattern_matches("clean_room", "demo-room-1", "demo-room-*")
    assert not pattern_matches("clean_room", "Demo-room-1", "demo-room-*")  # other types are case-sensitive
    assert not pattern_matches("app", None, "*")


def test_window_shape_errors():
    errs, _ = v({"blackout_windows": "soon"})
    assert errs and "must be a list" in errs[0]
    errs, _ = v({"blackout_windows": [
        {"start": "2027-01-04 08:00", "end": "2027-01-04T10:30", "tz": "America/New_York", "reason": "r"},
        {"start": "2027-01-04T08:00-05:00", "end": "2027-01-04T10:30", "tz": "America/New_York", "reason": "r"},
        {"start": "2027-01-04T08:00", "end": "2027-01-04T10:30", "tz": "Mars/Olympus", "reason": "r"},
        {"start": "2027-01-04T10:30", "end": "2027-01-04T08:00", "tz": "UTC", "reason": "r"},
        {"start": "2027-02-30T08:00", "end": "2027-03-01T08:00", "tz": "UTC", "reason": "r"},
        {"start": "2027-01-04T08:00", "end": "2027-01-04T10:30", "tz": "UTC", "reason": " "},
        7]})
    assert any("[0]: start must be local time" in e for e in errs)
    assert any("[1]: start must be local time" in e for e in errs)  # offsets are refused; tz gives the zone
    assert any("[2]: tz must be an IANA time zone" in e for e in errs)
    assert any("[3]: end 2027-01-04T08:00 must be after start" in e for e in errs)
    assert any("[4]: start '2027-02-30T08:00' is not a valid date" in e for e in errs)
    assert any("[5]: reason must be a non-empty string" in e for e in errs)
    assert any("[6]: must be an object" in e for e in errs)


def test_past_window_is_a_warning_and_current_window_is_not():
    past = dict(FUTURE, start="2026-12-21T08:00", end="2026-12-21T10:30")
    current = dict(FUTURE, start="2026-12-22T09:00", end="2026-12-22T11:00")  # contains NOW (10:00 ET)
    errs, warns = v({"blackout_windows": [past, current, FUTURE]})
    assert errs == []
    assert len(warns) == 1 and "[0]: window ended" in warns[0]


def test_margin_validation_and_default():
    assert margin_minutes({}) == DEFAULT_MARGIN_MINUTES == 30
    assert margin_minutes({"blackout_margin_minutes": 0}) == 0
    assert margin_minutes({"blackout_margin_minutes": -1}) == 30
    for bad in (-1, 1.5, True, "30"):
        errs, _ = v({"blackout_margin_minutes": bad, "blackout_windows": [FUTURE]})
        assert any("blackout_margin_minutes must be a non-negative integer" in e for e in errs), bad
    _, warns = v({"blackout_margin_minutes": 10})
    assert any("no blackout_windows" in w for w in warns)


def test_parse_local_handles_dst():
    # 2027-03-14 is the US spring-forward date: 08:00 is EDT (UTC-4); 2027-01-04 is EST (UTC-5).
    assert parse_local("2027-03-14T08:00", "America/New_York").utcoffset().total_seconds() == -4 * 3600
    assert parse_local("2027-01-04T08:00", "America/New_York").utcoffset().total_seconds() == -5 * 3600
    assert parse_local("2027-01-04T08:00:30", "UTC") is not None
    assert parse_local("bad", "UTC") is None


def test_overlap_warnings_owned_paths_and_runtime_targets():
    m = {
        "protected_resources": [
            {"type": "workspace_path", "name_pattern": "config/prod/*", "reason": "prod config"},
            {"type": "uc_object", "name_pattern": "hls_fde.demo.*", "reason": "demo data"},
            {"type": "app", "name_pattern": "demo-app", "reason": "live demo"}],
        "runtime_targets": {"t1": {"type": "table", "name": "HLS_FDE.demo.claims"},
                            "a1": {"type": "app", "name": "demo-app"},
                            "a2": {"type": "app", "name": "other-app"}},
        "waves": [{"wave_id": "1", "sessions": [{"session_id": "01", "owned_paths": ["config/prod/app.yml", "src/"]}]},
                  {"wave_id": "0", "archived": True,
                   "sessions": [{"session_id": "00", "owned_paths": ["config/prod/x.yml"]}]}],
    }
    errs, warns = v(m)
    assert errs == []
    assert any("session 01: owned path 'config/prod/app.yml'" in w for w in warns)
    assert not any("session 00" in w for w in warns)  # archived waves are skipped
    assert any("runtime_targets.t1" in w and "uc_object" in w for w in warns)
    assert any("runtime_targets.a1" in w for w in warns)
    assert not any("runtime_targets.a2" in w for w in warns)


# --- Phase 4: authorizations rendering and approval conflicts ------------------

from authorizations import (  # noqa: E402
    NONE_TEXT,
    filter_monitor_grants,
    protected_approval_errors,
    render_authorizations,
)
from protection import PROTECTED_HEADING, render_protected, target_hits  # noqa: E402

PROT = [{"type": "uc_object", "name_pattern": "hls_fde.demo_*.*", "reason": "customer demo"},
        {"type": "app", "name_pattern": "demo-app", "reason": "live demo"},
        {"type": "workspace_path", "name_pattern": "config/prod/*", "reason": "prod config"}]
TARGETS = {"live": {"type": "app", "name": "demo-app"}, "dev": {"type": "app", "name": "dev-app"},
           "claims": {"type": "table", "name": "HLS_FDE.demo_1.claims"},
           "etl": {"type": "job", "name": "etl", "id": "123"}}


def test_target_hits_by_target_kind():
    m = {"protected_resources": PROT, "runtime_targets": TARGETS}
    assert [e["type"] for e in target_hits(m, "runtime_target:live")] == ["app"]
    assert target_hits(m, "runtime_target:dev") == []
    assert [e["type"] for e in target_hits(m, "runtime_target:claims")] == ["uc_object"]
    assert target_hits(m, "runtime_target:missing") == []
    assert target_hits(m, "bundle:build_root") == []
    assert [e["type"] for e in target_hits(m, "hls_fde.demo_2.t")] == ["uc_object"]
    assert [e["type"] for e in target_hits(m, "config/prod/app.yml")] == ["workspace_path"]
    assert target_hits(m, "src/app.py") == []
    m_job = {"protected_resources": [{"type": "job", "name_pattern": "123", "reason": "r"}], "runtime_targets": TARGETS}
    assert target_hits(m_job, "runtime_target:etl")  # job ids match too
    assert target_hits({"runtime_targets": TARGETS}, "runtime_target:live") == []


def test_render_protected_text():
    assert render_protected({}) == ""
    assert render_protected({"protected_resources": [{"type": "bogus", "name_pattern": "x", "reason": "r"}]}) == ""
    text = render_protected({"protected_resources": PROT})
    assert text.startswith(PROTECTED_HEADING)
    assert "(1) uc_object `hls_fde.demo_*.*` (customer demo)" in text
    assert "(3) workspace_path `config/prod/*` (prod config)" in text
    assert "blocked_on request" in text and "to owner" in text


def test_render_authorizations_appends_protected_block_last():
    edit = {"session_id": "01", "mode": "edit"}
    assert render_authorizations({}, edit) == NONE_TEXT  # unchanged without protection
    m = {"protected_resources": PROT, "runtime_targets": TARGETS}
    out = render_authorizations(m, edit)
    assert out.startswith(NONE_TEXT) and out.endswith(render_protected(m))
    conv = {"session_id": "02", "mode": "converge", "runtime_targets": ["dev"]}
    out = render_authorizations(m, conv)
    assert "`bundle.deploy`" in out and out.index("is not approved.") < out.index(PROTECTED_HEADING)
    assert "\n" not in out  # for_each input values stay one line


def test_protected_approval_errors_tiers_1_and_2():
    m = {"protected_resources": PROT, "runtime_targets": TARGETS,
         "defaults": {"authorizations": [{"action": "sql.ddl", "target": "hls_fde.demo_1.claims"}]},
         "waves": [{"wave_id": "1", "sessions": [
                       {"session_id": "01", "mode": "converge", "runtime_targets": ["live"]},
                       {"session_id": "02", "mode": "edit",
                        "authorizations": [{"action": "workspace.write", "target": "config/prod/x.yml"},
                                           {"action": "workspace.write", "target": "src/x.py"}]}]},
                   {"wave_id": "0", "archived": True, "sessions": [
                       {"session_id": "00", "mode": "converge", "runtime_targets": ["live"]}]}]}
    errs = protected_approval_errors(m)
    # implied deploy is on bundle:build_root (not protected); the app itself is a runtime target with no run action,
    # so session 01's implied approvals do not hit. Defaults hit for both runnable sessions; 02's own entry hits once.
    assert any("session 01" in e and "sql.ddl" in e and "from authorizations" in e for e in errs)
    assert any("session 02" in e and "config/prod/x.yml" in e for e in errs)
    assert not any("src/x.py" in e for e in errs)
    assert not any("session 00" in e for e in errs)  # archived waves skipped
    assert len(errs) == len(set(errs))
    assert protected_approval_errors({"waves": m["waves"]}) == []


def test_implied_run_of_protected_job_is_an_error():
    m = {"protected_resources": [{"type": "job", "name_pattern": "etl", "reason": "nightly prod"}],
         "runtime_targets": TARGETS,
         "waves": [{"wave_id": "1", "sessions": [{"session_id": "01", "mode": "converge", "runtime_targets": ["etl"]}]}]}
    errs = protected_approval_errors(m)
    assert len(errs) == 1 and "jobs.run_now" in errs[0] and "implied by its mode" in errs[0]
    errs, _ = validate_manifest(m)
    assert any("names protected job 'etl'" in e for e in errs)


def test_monitor_grant_on_protected_target_is_dropped():
    m = {"protected_resources": PROT, "runtime_targets": TARGETS,
         "authorization_policy": {"monitor_may_authorize": [{"action": "workspace.write", "scope": "owned_paths"}]},
         "waves": [{"wave_id": "1", "sessions": [{"session_id": "01", "mode": "edit",
                                                  "owned_paths": ["config/*", "src/*"]}]}]}
    grants = [{"session": "01", "action": "workspace.write", "target": "config/prod/a.yml", "evidence": "run 1: refused"},
              {"session": "01", "action": "workspace.write", "target": "src/a.py", "evidence": "run 1: refused"}]
    kept, dropped = filter_monitor_grants(m, grants)
    assert [g["target"] for g in kept["01"]] == ["src/a.py"]
    assert len(dropped) == 1 and "target is protected" in dropped[0][1]


# --- Phase 5: gate hits and ledger ---------------------------------------------

import json  # noqa: E402

import build_ledger as bl  # noqa: E402
from protection import protected_entries, protected_hit_problem, protected_hits  # noqa: E402


def test_protected_hits_reads_all_change_fields():
    entries = protected_entries({"protected_resources": PROT})
    st = {"status": "pass",
          "files_changed": ["src/a.py", "config/prod/app.yml"],
          "assets_changed": ["HLS_FDE.Demo_1.Claims", {"name": "hls_fde.other.t"}, 7, None],
          "attempts": [{"n": 1, "files_changed": ["config/prod/app.yml", "config/prod/b.yml"]}, "junk"]}
    hits = protected_hits(st, entries)
    assert [(h["field"], h["name"], h["type"]) for h in hits] == [
        ("files_changed", "config/prod/app.yml", "workspace_path"),
        ("assets_changed", "HLS_FDE.Demo_1.Claims", "uc_object"),  # case-insensitive
        ("attempts[0].files_changed", "config/prod/b.yml", "workspace_path"),  # app.yml reported once
    ]
    assert hits[1]["reason"] == "customer demo"


def test_protected_hits_empty_cases():
    entries = protected_entries({"protected_resources": PROT})
    assert protected_hits(None, entries) == []
    assert protected_hits({"files_changed": ["config/prod/a"]}, []) == []
    assert protected_hits({"files_changed": "config/prod/a", "attempts": {}}, entries) == []
    assert protected_hits({"status": "blocked", "files_changed": ["src/a.py"],
                           "requests": [{"to": "owner", "path": "config/prod/a.yml"}]}, entries) == []


def test_protected_hit_problem_line():
    h = {"field": "assets_changed", "name": "hls_fde.demo_1.t", "type": "uc_object",
         "name_pattern": "hls_fde.demo_*.*", "reason": "customer demo"}
    msg = protected_hit_problem("03", h)
    assert msg.startswith("session 03: protected uc_object 'hls_fde.demo_*.*' changed")
    assert "assets_changed: hls_fde.demo_1.t" in msg and "customer demo" in msg


def test_ledger_copies_protected_hits_only_when_present(tmp_path):
    man = {"status_dir": ".s", "waves": [{"wave_id": "1", "sessions": [{"session_id": "01"}]},
                                          {"wave_id": "2", "sessions": [{"session_id": "02"}]}]}
    hit = {"session": "01", "field": "files_changed", "name": "config/prod/a.yml", "type": "workspace_path",
           "name_pattern": "config/prod/*", "reason": "prod config", "extra": "dropped"}
    d = tmp_path / "100"
    d.mkdir()
    (d / "wave_1_gate_result.json").write_text(json.dumps(
        {"wave": "1", "status": "fail", "sessions": {"01": {}}, "problems": ["p"],
         "protected_resources": {"entries": 1, "hits": [hit]}}))
    (d / "wave_2_gate_result.json").write_text(json.dumps(
        {"wave": "2", "status": "pass", "sessions": {"02": {}}, "protected_resources": {"entries": 1, "hits": []}}))
    led = bl.compute_ledger(man, bl.read_status_root(str(tmp_path), man), {}, now=0)
    w1, w2 = led["waves"]
    assert w1["protected_hits"] == [{k: v for k, v in hit.items() if k != "extra"}]
    assert "protected_hits" not in w2


def test_validate_manifest_includes_protection_errors():
    errs, _ = validate_manifest({"protected_resources": [{"type": "table", "name_pattern": "a", "reason": "r"}]})
    assert any("protected_resources[0]: type must be one of" in e for e in errs)
