import json
import os

from automation_quota import quota_cause, quota_error_message

QUOTA = "RESOURCE_EXHAUSTED: You have reached the maximum number of Genie automations (200)."


class FakeResourceExhausted(Exception):
    pass


def _timeout_from(cause):
    try:
        try:
            raise cause
        except Exception as e:
            raise TimeoutError("Timed out after 0:05:00") from e
    except TimeoutError as t:
        return t


def test_quota_found_through_sdk_timeout_chain():
    assert quota_cause(_timeout_from(FakeResourceExhausted(QUOTA))) == QUOTA
    assert quota_cause(FakeResourceExhausted(QUOTA)) == QUOTA
    other = "Genie automation limit reached for this workspace"
    assert quota_cause(_timeout_from(FakeResourceExhausted(other))) == other


def test_other_errors_are_not_quota():
    assert quota_cause(_timeout_from(FakeResourceExhausted("RPC token bucket limit has been exceeded"))) is None
    assert quota_cause(ValueError("bad request")) is None
    assert quota_cause(ValueError("automation not found")) is None


def test_message_names_role_and_fix():
    m = quota_error_message("runner", QUOTA)
    assert m.startswith("AUTOMATION_QUOTA: cannot create the runner automation")
    assert "(200)" in m and "re-run setup" in m


def test_setup_creates_with_short_retry_client_and_fails_fast():
    nb = os.path.join(os.path.dirname(__file__), "..", "src", "notebooks", "setup_build_waves_job.ipynb")
    cells = json.load(open(nb))["cells"]
    src = next("".join(c["source"]) for c in cells
               if c.get("metadata", {}).get("application/vnd.databricks.v1+cell", {}).get("title") == "Create or update automations")
    assert "_w_create.api_client.do(\"POST\", \"/api/2.0/alerts-internal/scheduled-insights\"" in src
    assert "quota_error_message(" in src
