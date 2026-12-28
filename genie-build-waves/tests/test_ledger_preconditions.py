"""Build ledger shows a wave stopped by a failed precondition (item 11 / W2, L5P T1)."""

import json
import os

from build_ledger import compute_ledger, ledger_verdict_line, read_status_root

M = {"status_dir": ".build-status", "waves": [{"wave_id": "1", "sessions": [{"session_id": "01"}]}]}


def _write(path, data, mtime=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f)
    if mtime:
        os.utime(path, (mtime, mtime))


FAILED = {"passed": False, "failed": ["ready"], "checked_at": "2026-12-28T22:42:40Z", "results": [
    {"name": "ready", "result": "fail", "hint": "create l5p/flags/ready.flag", "detail": "not found"}]}


def test_failed_precondition_is_reported(tmp_path):
    root = tmp_path / ".build-status"
    _write(str(root / "100" / "wave_1_sync.json"), {"ok": True})
    _write(str(root / "100" / "wave_1_preconditions.json"), FAILED)
    led = compute_ledger(M, read_status_root(str(root), M))
    w = led["waves"][0]
    assert w["status"] == "precondition_failed" and "create l5p/flags/ready.flag" in w["problems"][0]
    line = ledger_verdict_line(led)
    assert "1: precondition_failed" in line and "never run" not in line


def test_later_gate_result_wins(tmp_path):
    root = tmp_path / ".build-status"
    _write(str(root / "100" / "wave_1_preconditions.json"), FAILED)
    _write(str(root / "100" / "wave_1_gate_result.json"),
           {"status": "pass", "checked_at": "2026-12-28T22:55:00Z", "sessions": {"01": {"outcome": "complete"}}})
    led = compute_ledger(M, read_status_root(str(root), M))
    assert led["waves"][0]["status"] == "pass"


def test_preconditions_only_run_is_a_member(tmp_path):
    root = tmp_path / ".build-status"
    _write(str(root / "200" / "wave_1_preconditions.json"), FAILED)  # workspace mode: no sync file
    led = compute_ledger(M, read_status_root(str(root), M))
    assert led["waves"][0]["status"] == "precondition_failed" and led["waves"][0]["run_id"] == "200"
