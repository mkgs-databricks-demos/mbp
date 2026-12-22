"""The setup summary reports values by global name; a later cell must not rebind them.

Phase 7 found `monitor_grants: null` in the setup summary: the task-graph cell reused the name for
the monitor's authorization-grants file. Only the cell that produces a summary value may assign it.
"""

import ast
import json
import os

NB = os.path.join(os.path.dirname(__file__), "..", "src", "notebooks", "setup_build_waves_job.ipynb")

# summary name -> title of the only cell allowed to assign it
OWNERS = {"monitor_grants": "Grant monitor read access"}


def _cells():
    with open(NB) as f:
        nb = json.load(f)
    for c in nb["cells"]:
        if c["cell_type"] != "code":
            continue
        src = "".join(c["source"])
        if src.lstrip().startswith("%"):
            continue
        title = c.get("metadata", {}).get("application/vnd.databricks.v1+cell", {}).get("title", "")
        yield title, ast.parse(src)


def _assigned_names(tree):
    for node in ast.walk(tree):
        targets = []
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, (ast.AugAssign, ast.AnnAssign)):
            targets = [node.target]
        for t in targets:
            for n in ast.walk(t):
                if isinstance(n, ast.Name):
                    yield n.id


def test_summary_names_assigned_only_by_their_cell():
    seen = {name: [] for name in OWNERS}
    for title, tree in _cells():
        for name in set(_assigned_names(tree)) & set(OWNERS):
            seen[name].append(title)
    for name, owner in OWNERS.items():
        assert seen[name] == [owner], f"{name} assigned in {seen[name]}; only {owner!r} may assign it"


def test_summary_reports_monitor_grants():
    titles = {title: tree for title, tree in _cells()}
    summary = ast.unparse(titles["Summary"])
    assert '"monitor_grants": monitor_grants' in summary or "'monitor_grants': monitor_grants" in summary
