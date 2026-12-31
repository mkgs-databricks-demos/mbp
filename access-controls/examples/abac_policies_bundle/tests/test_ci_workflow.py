"""Checks on the access-controls CI workflow (staged copy, or the repo-root copy once moved)."""

import re

import pytest
import yaml

from conftest import BUNDLE

REPO = BUNDLE.parents[2]
ROOT_COPY = REPO / ".github" / "workflows" / "access-controls-ci.yml"
STAGED_COPY = BUNDLE.parents[1] / "ci" / "github" / "workflows" / "access-controls-ci.yml"
WORKFLOW = ROOT_COPY if ROOT_COPY.is_file() else STAGED_COPY
PIN = re.compile(r"^\s*-?\s*uses:\s*([\w./-]+)@([0-9a-f]{40})\s+#\s*v\d+(\.\d+)*\s*$")


@pytest.fixture(scope="module")
def wf():
    if not WORKFLOW.is_file():
        pytest.skip("workflow not found")
    return yaml.safe_load(WORKFLOW.read_text())


def test_every_action_is_pinned_to_a_release_sha():
    uses = [line for line in WORKFLOW.read_text().splitlines() if re.match(r"^\s*-?\s*uses:", line)]
    assert uses
    for line in uses:
        if "uses: ./" in line:
            continue
        m = PIN.match(line)
        assert m, f"not pinned to a 40-hex SHA with a tag comment: {line.strip()}"
        assert m.group(2) != "0" * 40


def test_runs_on_pull_requests_for_access_controls(wf):
    on = wf.get("on", wf.get(True))  # PyYAML reads the bare key `on` as True
    paths = on["pull_request"]["paths"]
    assert "access-controls/**" in paths
    assert ".github/workflows/access-controls-ci.yml" in paths


def test_least_privilege_and_working_directory(wf):
    assert wf["permissions"] == {"contents": "read"}
    assert wf["defaults"]["run"]["working-directory"] == "access-controls/examples/abac_policies_bundle"
    assert (REPO / wf["defaults"]["run"]["working-directory"] / "pyproject.toml").is_file()


def test_test_job_requires_spark_and_runs_pytest(wf):
    job = wf["jobs"]["test"]
    assert job["env"]["REQUIRE_SPARK"] == "1"
    runs = " ".join(s.get("run", "") for s in job["steps"])
    assert "python -m pytest" in runs and "pyspark==" in runs and "JAVA_HOME_17_X64" in runs


def test_bundle_validate_is_gated_on_oidc_variables(wf):
    job = wf["jobs"]["bundle-validate"]
    assert "vars.DATABRICKS_HOST" in job["if"] and "vars.ACCESS_CONTROLS_CATALOG" in job["if"]
    assert job["permissions"]["id-token"] == "write"
