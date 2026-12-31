"""Tests for skill_publish.py (setup's UC skill publish: skip unchanged, detect committed finalize)."""

import json
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

from skill_publish import FINALIZE_WAITS, finalize_needed, finalized_since, to_epoch

# Real values read on 2026-12-23 (runner skill on hls_fde_dev.scratch_gbw_mon_e2e)
FINALIZED = "2026-12-23T07:20:16.293926388Z"   # get_skill().as_dict()["finalize_time"]
FILE_CHANGED = "Wed, 23 Dec 2026 07:06:20 GMT"  # files.get_metadata().last_modified
T_FINALIZED = datetime(2026, 12, 23, 7, 20, 16, tzinfo=timezone.utc).timestamp() + 0.293926388
T_FILE = datetime(2026, 12, 23, 7, 6, 20, tzinfo=timezone.utc).timestamp()


@pytest.mark.parametrize("value, expected", [
    (FINALIZED, T_FINALIZED),
    (FILE_CHANGED, T_FILE),
    ("2026-12-23T07:20:16Z", T_FINALIZED - 0.293926388),
    ("2026-12-23T08:20:16+01:00", T_FINALIZED - 0.293926388),
    ("2026-12-23T07:20:16.5+00:00", T_FINALIZED - 0.293926388 + 0.5),
    (SimpleNamespace(seconds=1798010506, nanos=500_000_000), 1798010506.5),
    (datetime(2026, 12, 23, 7, 6, 20), T_FILE),
    (1798010506, 1798010506.0),
])
def test_to_epoch_formats(value, expected):
    assert to_epoch(value) == pytest.approx(expected, abs=1e-6)


@pytest.mark.parametrize("value", [None, "", "not a time", "2026-13-45T99:00:00Z"])
def test_to_epoch_unreadable_is_none(value):
    assert to_epoch(value) is None


def test_unchanged_files_finalized_after_last_change_skip_finalize():
    assert finalize_needed(0, FINALIZED, [FILE_CHANGED]) is False


def test_any_upload_needs_finalize():
    assert finalize_needed(1, FINALIZED, [FILE_CHANGED]) is True


def test_file_changed_after_last_finalize_needs_finalize():
    # a run uploaded and then failed to finalize: the file is newer than finalize_time
    assert finalize_needed(0, "2026-12-23T07:00:00Z", [FILE_CHANGED]) is True


def test_newest_of_several_files_counts():
    assert finalize_needed(0, FINALIZED, [FILE_CHANGED, "Wed, 23 Dec 2026 07:30:00 GMT"]) is True


@pytest.mark.parametrize("fin, files", [
    (None, [FILE_CHANGED]),            # never finalized
    ("", [FILE_CHANGED]),
    (FINALIZED, []),                    # no file times known
    (FINALIZED, [None]),                # a file's metadata missing
    (FINALIZED, [FILE_CHANGED, "?"]),   # unreadable time
])
def test_unknown_times_need_finalize(fin, files):
    assert finalize_needed(0, fin, files) is True


def test_same_second_within_skew_counts_as_finalized():
    assert finalize_needed(0, "2026-12-23T07:06:19Z", [FILE_CHANGED]) is False


def test_finalized_since_detects_committed_failed_call():
    started = T_FINALIZED - 3  # the failed call started 3 s before finalize_time moved
    assert finalized_since(FINALIZED, started) is True


def test_finalized_since_older_finalize_is_not_this_call():
    assert finalized_since(FINALIZED, T_FINALIZED + 60) is False


@pytest.mark.parametrize("fin, started", [(None, T_FINALIZED), (FINALIZED, None), ("junk", T_FINALIZED)])
def test_finalized_since_unknown_is_false(fin, started):
    assert finalized_since(fin, started) is False


def test_retry_budget_about_two_minutes():
    assert len(FINALIZE_WAITS) == 5 and 60 <= sum(FINALIZE_WAITS) <= 180


def test_setup_publish_cell_uses_helpers():
    nb = Path(__file__).resolve().parents[1] / "src" / "notebooks" / "setup_build_waves_job.ipynb"
    cells = ["".join(c["source"]) for c in json.loads(nb.read_text())["cells"]]
    publish = [c for c in cells if "finalize_skill" in c]
    assert len(publish) == 1
    src = publish[0]
    assert "from skill_publish import" in src
    assert "finalize_needed(" in src and "finalized_since(" in src
    assert "if remote_text == text" in src  # unchanged files are not re-uploaded
