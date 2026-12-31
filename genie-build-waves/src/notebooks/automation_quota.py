"""Fail fast when the workspace has no room for another Genie automation.

A create past the limit returns 429 `ResourceExhausted` ("maximum number of Genie automations (200)")
with a Retry-After, so the SDK retries it until its `retry_timeout_seconds` (300 s by default) and
raises a bare `TimeoutError` from it. Setup creates automations with a short-retry client and turns
that chain into one clear `AUTOMATION_QUOTA` error (found in the P6 scratch e2e, 2026-12-22).
"""

CREATE_RETRY_TIMEOUT_SECONDS = 30
# The exact platform wording is not pinned: match an error that names automations and a limit.
LIMIT_WORDS = ("maximum", "limit", "quota", "exhausted")


def _chain(exc):
    seen = set()
    while exc is not None and id(exc) not in seen:
        seen.add(id(exc))
        yield exc
        exc = exc.__cause__ or exc.__context__


def quota_cause(exc):
    """The quota error message in `exc` or its cause chain, else None."""
    for e in _chain(exc):
        text = str(e)
        low = f"{type(e).__name__} {text}".lower()
        if "automation" in low and any(w in low for w in LIMIT_WORDS):
            return text
    return None


def quota_error_message(role, detail):
    return (
        f"AUTOMATION_QUOTA: cannot create the {role} automation: {detail.strip()[:300]}. "
        "The workspace (or user) is at its Genie automation limit. Delete automations you no longer need "
        "(for example those of destroyed scratch instances: their names are in the old setup runs' "
        "configuration_ids; automations created by setup are not shown in the user's list), then re-run setup."
    )
