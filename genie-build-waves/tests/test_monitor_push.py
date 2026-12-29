"""C1 push hooks (L200-01 3.2)."""

import pytest

from monitor_push import monitor_level, push_parameters, push_tick


def job(level):
    return {"settings": {"parameters": [{"name": "build_run_id", "default": ""}, {"name": "level", "default": level}]}}


def test_skips_without_job_or_level():
    assert push_tick(lambda j: job("3"), None, "", build_run_id=1, reason="wave_end")["status"] == "skipped"
    calls = []
    r = push_tick(lambda j: job("0"), lambda j, **k: calls.append(k), "9", build_run_id=1, reason="wave_end")
    assert r["status"] == "skipped" and "level 0" in r["why"] and calls == []


def test_pushes_parameters():
    calls = []

    def run_now(jid, **kw):
        calls.append((jid, kw))
        return {"run_id": 55}

    r = push_tick(lambda j: job("4"), run_now, 9, build_run_id=123, reason="wave_end", wave="2")
    assert r == {"status": "pushed", "monitor_job_id": "9", "run_id": 55, "reason": "wave_end", "wave": "2", "level": 4}
    assert calls == [("9", {"job_parameters": {"build_run_id": "123", "reason": "wave_end", "wave": "2"}})]


def test_never_raises():
    def boom(*a, **k):
        raise RuntimeError("PERMISSION_DENIED")

    r = push_tick(boom, None, "9", build_run_id=1, reason="verdict")
    assert r["status"] == "error" and "PERMISSION_DENIED" in r["error"]
    assert push_tick(lambda j: job("2"), None, "9", build_run_id=1, reason="nope")["status"] == "error"


def test_helpers():
    assert monitor_level(job("x")) == 0 and monitor_level({}) == 0 and monitor_level(job("5")) == 5
    with pytest.raises(ValueError):
        push_parameters(1, "later")
    assert push_parameters(None, "run_start") == {"build_run_id": "", "reason": "run_start", "wave": ""}
