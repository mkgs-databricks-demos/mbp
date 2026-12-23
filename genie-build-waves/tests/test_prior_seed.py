"""Prior status seed for skip-passed fresh runs (backlog item 21)."""

import json
import os

import pytest

import build_ledger
import session_status as ss

BLOCKED = {"session_id": "01", "run_id": "100", "status": "blocked", "files_changed": ["src/a.py"],
           "progress": {"done": ["published skill v3"], "next": "run eval", "attempt": None},
           "blocking": "owner approval missing"}


def decide(**kw):
    args = dict(source_run_id="100", run_id="200", continuation="0", source_status=BLOCKED)
    args.update(kw)
    return ss.prior_seed_decision(**args)


@pytest.mark.parametrize("status", list(ss.PRIOR_SEED_STATUSES))
def test_every_non_pass_status_is_seeded(status):
    d = decide(source_status={**BLOCKED, "status": status})
    assert d["seed"] is True and status in d["reason"]


def test_seed_statuses_are_the_four_non_pass_statuses():
    assert set(ss.PRIOR_SEED_STATUSES) == {"blocked", "fail", "error", "in_progress"}


@pytest.mark.parametrize("kwargs, reason", [
    (dict(source_run_id=""), "not set"),
    (dict(source_run_id="200"), "is this run"),
    (dict(continuation="1"), "continuation"),
    (dict(current_exists=True), "already has a status file"),
    (dict(seed_exists=True), "already has a prior status seed"),
    (dict(source_status=None, source_problem="missing"), "missing"),
    (dict(source_status=[1]), "unreadable"),
    (dict(source_status={**BLOCKED, "status": "pass"}), "not one of"),
    (dict(source_status={**BLOCKED, "status": "done"}), "not one of"),
])
def test_no_seed(kwargs, reason):
    d = decide(**kwargs)
    assert d["seed"] is False and reason in d["reason"]


def test_empty_continuation_means_first_run():
    assert decide(continuation="")["seed"] is True


def test_seed_path_is_next_to_the_status_file_but_not_named_like_it(tmp_path):
    p = ss.prior_seed_path(str(tmp_path), 200, "01")
    assert p == os.path.join(str(tmp_path), "200", "01.prior.json")
    assert os.path.basename(p) != "01.json"


def test_prior_seed_keeps_the_earlier_run_id_and_adds_prior_from():
    out = ss.prior_seed(BLOCKED, "100", "200", "2026-12-23T00:00:00+00:00")
    assert out["run_id"] == "100"  # never passes for this run's status file
    assert out["progress"] == BLOCKED["progress"]
    assert out["prior_from"] == {"run_id": "100", "status": "blocked", "original_run_id": "100",
                                 "for_run_id": "200", "copied_at": "2026-12-23T00:00:00+00:00"}
    assert "prior_from" not in BLOCKED  # source not mutated


def test_chained_seed_keeps_the_original_run():
    first = {**BLOCKED, "prior_from": {"run_id": "50", "original_run_id": "10"}}
    assert ss.prior_seed(first, "100", "200", "t")["prior_from"]["original_run_id"] == "10"
    second = {**BLOCKED, "prior_from": {"run_id": "50"}}
    assert ss.prior_seed(second, "100", "200", "t")["prior_from"]["original_run_id"] == "50"


def _write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f)


def test_ledger_and_prior_run_files_ignore_the_seed(tmp_path):
    root = str(tmp_path)
    manifest = {"waves": [{"wave_id": "1", "sessions": [{"session_id": "01"}]}]}
    # Run 200 holds only a seed (the session has not written its status yet).
    _write(ss.prior_seed_path(root, "200", "01"),
           ss.prior_seed({**BLOCKED, "files_changed": ["src/seed_only.py"]}, "100", "200", "t"))
    ledger = build_ledger.read_status_root(root, manifest)
    assert not (ledger.get("200") or {}).get("sessions")
    assert not (ledger.get("200") or {}).get("problems")
    # Another run's view of earlier files never includes the seed's files.
    assert "src/seed_only.py" not in ss.prior_run_files(root, "300", "01")
    # The real earlier status file still counts (inherited files after a fresh run).
    _write(os.path.join(root, "100", "01.json"), BLOCKED)
    assert "src/a.py" in ss.prior_run_files(root, "300", "01")
