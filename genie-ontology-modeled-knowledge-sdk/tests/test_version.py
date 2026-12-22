"""Version consistency (plan build-1/23, task 1).

``pyproject.toml`` is the only source. ``__version__``, the metric-views
template's ``sdk_version`` default and (in test_wheel.py) the built wheel's
METADATA must all agree with it.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from genie_ontology_modeled_knowledge_sdk import __version__

ROOT = Path(__file__).resolve().parents[1]


def pyproject_version() -> str:
    m = re.search(r'(?m)^version\s*=\s*"([^"]+)"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert m, "pyproject.toml has no [project] version"
    return m.group(1)


def test_pyproject_version_is_0_2_3():
    # Build-2 release (plan build-2/80, B1, B14); 0.2.1 = P2-5 dashboard patch; 0.2.2 = P2-5 chain-token patch;
    # 0.2.3 = P2-5 benchmark run-mode pinning (observation 19).
    # 0.2.4 = P2-5 run kit fixes from the bakehouse3 child (observations 15-16, 28-33, 35-36).
    # 0.2.5 = nested-join table map for UC page links (observation 27).
    assert pyproject_version() == "0.2.5"


def test_dunder_version_matches_pyproject():
    assert __version__ == pyproject_version()


def test_template_sdk_version_matches():
    bundle = yaml.safe_load((ROOT / "templates" / "ontology-metric-views" / "databricks.yml").read_text())
    assert str(bundle["variables"]["sdk_version"]["default"]) == pyproject_version()


def test_changelog_has_current_version():
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert pyproject_version() in text and "0.0.1" in text


def test_changelog_lists_build_2_requests():
    # The 0.2.0 entry groups the build-2 requests by feature and credits PR #19 (B30).
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    entry = text.split("## 0.2.0", 1)[1].split("\n## ", 1)[0]
    for request in ("B1", "B14", "B16", "B30", "B32"):
        assert request in entry
    assert "PR #19" in entry
