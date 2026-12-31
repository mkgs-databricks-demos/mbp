"""Skip-passed fresh-run mode (backlog item 7 / P1, failing-iterations plan phase 6, D5)."""

import json
import os
import shutil
import subprocess
import time

import pytest

import session_status as ss

PASS = {"session_id": "01", "run_id": "100", "status": "pass", "files_changed": ["src/a.py"],
        "attempts": [{"files_changed": ["./src/b.py"]}]}
FACTS_OK = {"head": "abc123", "not_committed": [], "plan_changed": False}


def test_status_files_union_top_level_and_attempts():
    assert ss.status_files(PASS) == ["src/a.py", "src/b.py"]
    assert ss.status_files({}) == []


@pytest.mark.parametrize("kwargs, reason", [
    (dict(source_run_id=""), "not set"),
    (dict(source_run_id="200"), "is this run"),
    (dict(continuation="1"), "continuation"),
    (dict(current_exists=True), "already has a status file"),
    (dict(source_status=None, source_problem="missing"), "status file missing"),
    (dict(source_status={**PASS, "status": "fail"}), "not pass"),
    (dict(source_status={**PASS, "status": "blocked"}), "not pass"),
    (dict(facts=None), "Git folder unreadable"),
    (dict(facts={**FACTS_OK, "not_committed": ["src/a.py"]}), "not committed"),
    (dict(facts={**FACTS_OK, "plan_changed": True}), "plan file changed"),
])
def test_reuse_decision_refuses(kwargs, reason):
    args = dict(source_run_id="100", run_id="200", continuation="0", source_status=PASS,
                source_problem=None, current_exists=False, facts=FACTS_OK)
    args.update(kwargs)
    d = ss.reuse_decision(**args)
    assert d["reuse"] is False and reason in d["reason"]


def test_reuse_decision_reuses_a_committed_pass():
    d = ss.reuse_decision("100", "200", "0", PASS, facts=FACTS_OK)
    assert d == {"reuse": True, "reason": "run 100 passed and its work is on abc123"}
    d = ss.reuse_decision("100", "200", "", PASS, facts={**FACTS_OK, "plan_changed": None})
    assert d["reuse"] is True and "plan change not checked" in d["reason"]


def test_reused_status_has_reused_from():
    out = ss.reused_status(PASS, "100", "200", "abc123", "2026-12-22T00:00:00+00:00")
    assert out["run_id"] == "200" and out["status"] == "pass" and out["files_changed"] == PASS["files_changed"]
    assert out["reused_from"] == {"run_id": "100", "original_run_id": "100", "head": "abc123",
                                  "copied_at": "2026-12-22T00:00:00+00:00"}
    assert "reused_from" not in PASS  # the source is not changed
    again = ss.reused_status(out, "200", "300", "def456", "t")
    assert again["reused_from"]["run_id"] == "200" and again["reused_from"]["original_run_id"] == "100"
    # a reused status still passes the iteration
    assert ss.iteration_verdict(out)["fail"] is False


def test_reuse_git_facts_with_fake_git():
    calls = []

    def git(*args):
        calls.append(args)
        if args[0] == "rev-parse":
            return 0, "abc\n"
        if args[0] == "cat-file":
            return (1, "") if args[2] == "HEAD:./new.py" else (0, "")
        if args[0] == "status":
            return (0, " M dirty.py\n") if args[3] == "dirty.py" else (0, "")
        if args[0] == "log":
            return 0, "1000\n"
        raise AssertionError(args)

    f = ss.reuse_git_facts(git, ["ok.py", "new.py", "dirty.py"], plan_path="docs/plans/01.md", since_epoch=999.5)
    assert f == {"head": "abc", "not_committed": ["new.py", "dirty.py"], "plan_changed": True}
    assert ss.reuse_git_facts(git, [], plan_path="p", since_epoch=1000)["plan_changed"] is False
    assert ss.reuse_git_facts(git, [], plan_path="p")["plan_changed"] is None
    assert ss.reuse_git_facts(lambda *a: (128, ""), ["x"]) is None


@pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
def test_reuse_git_facts_on_a_real_repo(tmp_path):
    """Commit on head vs not, on a real repository (build_root below the repo root)."""
    repo = tmp_path / "repo"
    root = repo / "proj"
    (root / "src").mkdir(parents=True)
    (root / "docs" / "plans").mkdir(parents=True)
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@x", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@x"}

    def run(*a):
        subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, env=env)

    def git(*a):
        r = subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True, env=env)
        return r.returncode, r.stdout

    run("init", "-q")
    (root / "src" / "a.py").write_text("a\n")
    (root / "docs" / "plans" / "01.md").write_text("plan\n")
    run("add", "-A")
    run("commit", "-q", "-m", "wave(1): 01")
    committed_at = int(time.time())

    f = ss.reuse_git_facts(git, ["src/a.py"], plan_path="docs/plans/01.md", since_epoch=committed_at + 5)
    assert f["not_committed"] == [] and f["plan_changed"] is False and len(f["head"]) == 40
    assert ss.reuse_decision("100", "200", "0", PASS, facts=f)["reuse"] is True

    (root / "src" / "b.py").write_text("untracked\n")      # never committed
    (root / "src" / "a.py").write_text("a changed\n")     # uncommitted change
    f = ss.reuse_git_facts(git, ["src/a.py", "src/b.py"])
    assert f["not_committed"] == ["src/a.py", "src/b.py"]
    assert ss.reuse_decision("100", "200", "0", PASS, facts=f)["reuse"] is False

    # the plan file committed after the earlier status file: not reused
    f = ss.reuse_git_facts(git, [], plan_path="docs/plans/01.md", since_epoch=committed_at - 3600)
    assert f["plan_changed"] is True


def test_iteration_session_reused_child_has_no_warning():
    child = {"tasks": [
        {"task_key": "reuse_check", "run_id": 1, "attempt_number": 0, "state": {"result_state": "SUCCESS"}},
        {"task_key": "reused", "run_id": 2, "attempt_number": 0, "state": {"result_state": "SUCCESS"}},
        {"task_key": "session", "run_id": 3, "attempt_number": 0, "state": {"result_state": "EXCLUDED"}},
        {"task_key": "status_check", "run_id": 4, "attempt_number": 0, "state": {"result_state": "SUCCESS"}},
    ]}
    outputs = {4: {"notebook_output": {"result": json.dumps({"session_id": "01", "action": "check_only"})}}}
    info, warnings = ss.iteration_session({"run_job_output": {"run_id": 9}, "metadata": {"run_id": 8}},
                                          lambda rid: child, lambda rid: outputs[rid])
    assert warnings == [] and info["reused"] is True and info["child_run_id"] == 9
    assert info["conversation_id"] is None and info["session_run_id"] is None


def test_iteration_session_without_reuse_still_warns():
    child = {"tasks": [{"task_key": "status_check", "run_id": 4, "attempt_number": 0}]}
    info, warnings = ss.iteration_session({"run_job_output": {"run_id": 9}}, lambda rid: child,
                                          lambda rid: {"notebook_output": {"result": "{}"}})
    assert "reused" not in info and warnings == ["session job run 9 has no session task run"]


def test_reuse_notebook_uses_the_shared_helpers():
    """The notebook never raises and sets the `reused` task value the If/else reads."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "src", "notebooks", "session_reuse_check.ipynb")) as f:
        src = "".join("".join(c["source"]) for c in json.load(f)["cells"])
    for name in ("reuse_decision", "reuse_git_facts", "reused_status", "status_files", "read_status_file"):
        assert name in src
    assert 'taskValues.set(key="reused"' in src and "except Exception as e:" in src
    assert "skip_passed_from_run" in src
