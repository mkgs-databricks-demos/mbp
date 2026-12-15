"""Render the B17 spike Genie agent files into .rendered/ (gitignored).

Usage (from this folder, SDK source on the path):

    PYTHONPATH=../../src python render_agents.py --catalog <catalog> --schema <sdk_schema>

Writes four serialized spaces built with ``geniespace.build_space``:

* ``scratch_b17_child``: one scratch metric view (``scratch_b17_orders``).
* ``scratch_b17_parent``: one placeholder data source (``scratch_b17_lineitem``), because
  the Genie API rejects an agent with no data sources (check C19); the sub-agent is
  attached in the UI in part B.
* ``scratch_b17_limit_50`` / ``scratch_b17_limit_51``: 50 and 51 trivial scratch metric
  views, for the per-agent data-source limit check (only the 50 file is deployed).

Resolved catalog and schema names exist only in the rendered copies, never in Git.
``geniespace.validate_space`` is reported as a local check only (its limit is the
SDK's ``MAX_DATA_SOURCES``, not the platform's).
"""

from __future__ import annotations

import argparse
from pathlib import Path

from genie_ontology_modeled_knowledge_sdk import geniespace as gs

HERE = Path(__file__).resolve().parent
OUT = HERE / ".rendered"


def _plan(name: str, views: list[str], catalog: str, schema: str) -> gs.AgentPlan:
    refs = [gs.MvRef(name=v, fq_name=f"{catalog}.{schema}.{v}", domain="b17_spike") for v in views]
    return gs.AgentPlan(name=name, domain="b17_spike", subdomain=None, metric_views=refs)


def build_all(catalog: str, schema: str) -> dict[str, dict]:
    limit = [f"scratch_b17_limit_{i:02d}" for i in range(1, 52)]
    specs = {
        "scratch_b17_child": ["scratch_b17_orders"],
        "scratch_b17_parent": ["scratch_b17_lineitem"],
        "scratch_b17_limit_50": limit[:50],
        "scratch_b17_limit_51": limit,
    }
    questions = {
        "scratch_b17_child": ["How many orders were placed in each order year?"],
        "scratch_b17_parent": ["How many orders were placed in each order year?"],
        "scratch_b17_limit_50": ["How many nations are there?"],
        "scratch_b17_limit_51": ["How many nations are there?"],
    }
    return {
        name: gs.build_space(_plan(name, views, catalog, schema), sample_questions=questions[name])
        for name, views in specs.items()
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    args = p.parse_args()
    OUT.mkdir(exist_ok=True)
    for name, doc in build_all(args.catalog, args.schema).items():
        (OUT / f"{name}.geniespace.json").write_text(gs.space_to_json(doc))
        problems = gs.validate_space(doc)
        print(f"{name}: {len(doc['data_sources']['tables'])} sources, validate_space: {problems or 'ok'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
