"""Bundle-name tests for the example projects under examples/ (B13).

Every project bundle ``examples/<example>/<bundle>/databricks.yml`` must have a
project-specific ``bundle.name`` that starts with the example folder name. The
bundle name sets ``workspace.root_path`` and the deployment state, so two
projects with the same generic name (``ontology-metric-views``) share one state
and a deploy of one can repoint or delete the other's resources (build-1
customer path, intervention log row 14). Static checks only (no CLI).
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
PROJECT_BUNDLES = sorted(EXAMPLES.glob("*/*/databricks.yml"))
GENERIC_NAMES = {"ontology-metric-views", "ontology-genie-agents"}


def _bundle_name(path: Path) -> str:
    return str((yaml.safe_load(path.read_text()) or {}).get("bundle", {}).get("name", ""))


def _is_project_specific(example: str, name: str) -> bool:
    """True when ``name`` starts with ``<example>-`` and is not a generic template name."""
    return name.startswith(f"{example}-") and name not in GENERIC_NAMES


def test_examples_have_project_bundles() -> None:
    # Guards against the glob silently matching nothing (the test below would pass vacuously).
    assert {p.relative_to(EXAMPLES).as_posix() for p in PROJECT_BUNDLES} >= {
        "tpch/ontology-metric-views/databricks.yml",
        "tpch/ontology-genie-agents/databricks.yml",
    }


@pytest.mark.parametrize("path", PROJECT_BUNDLES, ids=lambda p: p.relative_to(EXAMPLES).parent.as_posix())
def test_example_bundle_name_is_project_specific(path: Path) -> None:
    example = path.relative_to(EXAMPLES).parts[0]
    name = _bundle_name(path)
    assert _is_project_specific(example, name), (
        f"{path.relative_to(EXAMPLES)}: bundle.name {name!r} must start with {example + '-'!r} "
        "(see docs/runbooks/b13_tpch_bundle_rename.md)"
    )


def test_tpch_bundle_names() -> None:
    assert _bundle_name(EXAMPLES / "tpch" / "ontology-metric-views" / "databricks.yml") == "tpch-ontology-metric-views"
    assert _bundle_name(EXAMPLES / "tpch" / "ontology-genie-agents" / "databricks.yml") == "tpch-ontology-genie-agents"


@pytest.mark.parametrize(
    "name",
    [
        "ontology-metric-views",
        "ontology-genie-agents",
        "",
        "tpchontology-metric-views",
        "bakehouse-ontology-metric-views",
    ],
)
def test_check_rejects_generic_or_foreign_names(name: str) -> None:
    # The pre-B13 TPC-H names (and names of another project) must fail the check.
    assert not _is_project_specific("tpch", name)
