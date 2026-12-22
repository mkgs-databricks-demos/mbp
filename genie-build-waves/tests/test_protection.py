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


def test_validate_manifest_includes_protection_errors():
    errs, _ = validate_manifest({"protected_resources": [{"type": "table", "name_pattern": "a", "reason": "r"}]})
    assert any("protected_resources[0]: type must be one of" in e for e in errs)
