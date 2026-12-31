"""GitHub workflow action pinning (plan build-2/47, B12).

Every ``uses:`` in ``ci/github/workflows/*.yml`` that is not a local path (``./...``)
must reference a 40-hex commit SHA that is not all zeros, with the release tag in a
trailing ``# <tag>`` comment. Tags and branches (``@v4``, ``@main``) can move; the
all-zero placeholder fails every run once the workflow is live. The rule is
documented in ``ci/README.md``.

The workflows are staged in ``ci/github/workflows/`` until the owner moves them to
``<repo root>/.github/workflows/`` (ci/README.md); the test checks whichever location
holds them, and skips only in a copy of the SDK folder that has neither (for example
the CI ``wheel`` job's ``/tmp`` copy after the move).
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
STAGED_DIR = ROOT / "ci" / "github" / "workflows"
REPO_WORKFLOWS_DIR = ROOT.parent / ".github" / "workflows"
SDK_WORKFLOWS = ("genie-ontology-modeled-knowledge-sdk-ci.yml", "publish-genie-ontology-skills.yml")


def _workflow_files() -> list[Path]:
    staged = sorted([*STAGED_DIR.glob("*.yml"), *STAGED_DIR.glob("*.yaml")])
    if staged:
        return staged
    return [REPO_WORKFLOWS_DIR / name for name in SDK_WORKFLOWS if (REPO_WORKFLOWS_DIR / name).is_file()]


WORKFLOW_FILES = _workflow_files()

SHA_RE = re.compile(r"[0-9a-f]{40}")
ZERO_SHA = "0" * 40
DOCKER_DIGEST_RE = re.compile(r"@sha256:[0-9a-f]{64}$")
# A block-style `uses:` line, optionally a list item, with an optional trailing comment.
USES_LINE_RE = re.compile(r"^\s*(?:-\s+)?uses:\s*(?P<ref>[^\s#]+)\s*(?:#\s*(?P<comment>\S.*))?$")

# Inputs of databricks/unity-gateway/actions/publish-skills, read from its action.yml
# at the pinned release commit (v0.2.3).
PUBLISH_SKILLS_ACTION = "databricks/unity-gateway/actions/publish-skills"
PUBLISH_SKILLS_INPUTS = {
    "mapping-file",
    "skills-directory",
    "target-schema",
    "source-directory",
    "dry-run",
    "prune-files",
    "workers",
}

# The publish step as build 1 left it (review M1): must fail the check.
PLACEHOLDER_WORKFLOW = """
name: placeholder
on: push
jobs:
  publish:
    runs-on: ubuntu-latest
    steps:
      - uses: databricks/unity-gateway/actions/publish-skills@0000000000000000000000000000000000000000
        with:
          mapping: skills.yaml
"""


def iter_uses(node: Any) -> Iterator[str]:
    """Yield every ``uses`` value in a parsed workflow (steps and reusable-workflow jobs)."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "uses" and isinstance(value, str):
                yield value
            else:
                yield from iter_uses(value)
    elif isinstance(node, list):
        for item in node:
            yield from iter_uses(item)


def uses_problem(ref: str) -> str | None:
    """Return why ``ref`` is not pinned, or None when it is pinned (or a local path)."""
    if ref.startswith("./"):
        return None
    if ref.startswith("docker://"):
        return None if DOCKER_DIGEST_RE.search(ref) else f"{ref}: docker image is not pinned to a sha256 digest"
    action, sep, version = ref.rpartition("@")
    if not sep or not action:
        return f"{ref}: no @<commit SHA>"
    if not SHA_RE.fullmatch(version):
        return f"{ref}: ref {version!r} is not a 40-hex commit SHA"
    if version == ZERO_SHA:
        return f"{ref}: all-zero placeholder SHA"
    return None


def workflow_problems(text: str) -> list[str]:
    """All pinning problems in one workflow file's text."""
    problems = [p for ref in iter_uses(yaml.safe_load(text)) if (p := uses_problem(ref))]
    for lineno, line in enumerate(text.splitlines(), 1):
        m = USES_LINE_RE.match(line)
        if m and not m.group("ref").startswith("./") and not m.group("comment"):
            problems.append(f"line {lineno}: {m.group('ref')}: no '# <release tag>' comment")
    return problems


def test_workflow_files_found():
    if not WORKFLOW_FILES and not REPO_WORKFLOWS_DIR.is_dir():
        pytest.skip("SDK folder copy without ci/github/workflows/ or <repo root>/.github/workflows/")
    assert set(SDK_WORKFLOWS) <= {p.name for p in WORKFLOW_FILES}


@pytest.mark.parametrize("path", WORKFLOW_FILES, ids=lambda p: p.name)
def test_every_uses_is_pinned(path: Path):
    text = path.read_text(encoding="utf-8")
    refs = list(iter_uses(yaml.safe_load(text)))
    assert refs, f"{path.name} has no uses: lines; the check would be vacuous"
    # Every uses: is block style, so the comment check sees all of them.
    assert len(refs) == sum(1 for line in text.splitlines() if USES_LINE_RE.match(line))
    assert workflow_problems(text) == []


def test_placeholder_fixture_fails():
    problems = workflow_problems(PLACEHOLDER_WORKFLOW)
    assert any("all-zero placeholder SHA" in p for p in problems), problems
    assert any("no '# <release tag>' comment" in p for p in problems), problems


@pytest.mark.parametrize(
    "ref",
    [
        "actions/checkout@v4",
        "databricks/setup-cli@main",
        "actions/checkout",
        "actions/checkout@11d5960",
        "actions/checkout@11D5960A326750D5838078E36CF38B85AF677262",
        "docker://alpine:3.20",
        f"actions/checkout@{ZERO_SHA}",
    ],
)
def test_unpinned_refs_fail(ref: str):
    assert uses_problem(ref) is not None


@pytest.mark.parametrize(
    "ref",
    [
        "actions/checkout@11d5960a326750d5838078e36cf38b85af677262",
        "databricks/unity-gateway/actions/publish-skills@c2f900b18728f999cc5401917d00ca069c89a3a9",
        "./.github/actions/local",
        "docker://alpine@sha256:" + "a" * 64,
    ],
)
def test_pinned_and_local_refs_pass(ref: str):
    assert uses_problem(ref) is None


def test_missing_tag_comment_fails():
    text = "jobs:\n  a:\n    steps:\n      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262\n"
    assert workflow_problems(text) == [
        "line 4: actions/checkout@11d5960a326750d5838078e36cf38b85af677262: no '# <release tag>' comment"
    ]


def test_publish_skills_inputs_match_action():
    paths = [p for p in WORKFLOW_FILES if p.name == "publish-genie-ontology-skills.yml"]
    if not paths:
        pytest.skip("publish workflow not in this checkout (see test_workflow_files_found)")
    doc = yaml.safe_load(paths[0].read_text(encoding="utf-8"))
    prefix = PUBLISH_SKILLS_ACTION + "@"
    steps = [s for s in doc["jobs"]["publish"]["steps"] if str(s.get("uses", "")).startswith(prefix)]
    assert len(steps) == 1
    inputs = set(steps[0].get("with", {}))
    assert inputs <= PUBLISH_SKILLS_INPUTS, inputs - PUBLISH_SKILLS_INPUTS
    assert "mapping-file" in inputs
