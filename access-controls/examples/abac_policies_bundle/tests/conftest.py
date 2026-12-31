import os
import re
from pathlib import Path

import pytest
import yaml

BUNDLE = Path(__file__).resolve().parents[1]
SQL = BUNDLE / "src" / "sql"
PIPELINES = BUNDLE / "src" / "pipelines"
RESOURCES = BUNDLE / "resources"

REGIONAL = {
    # folder: (config file, pipeline-configuration keys substituted into the YAML)
    "emea_transfer_gate": ("emea.yml", ("emea_catalog", "security_catalog")),
    "me_residency": ("me.yml", ("me_catalog", "me_country", "security_catalog")),
    "usfed_doj_gate": ("usfed.yml", ("usfed_catalog",)),
}
SAMPLE_VALUES = {
    "emea_catalog": "demo",
    "me_catalog": "demo",
    "usfed_catalog": "demo",
    "security_catalog": "demo",
    "me_country": "SA",
}


def load_config(folder):
    name, keys = REGIONAL[folder]
    raw = (PIPELINES / folder / "config" / name).read_text()
    for k in keys:
        raw = raw.replace("${" + k + "}", SAMPLE_VALUES[k])
    return raw, yaml.safe_load(raw)


def sql_statements(path):
    """Split like src/run_sql.py does: on ';' + newline, dropping comment-only lines."""
    out = []
    for raw in re.split(r";\s*\n", Path(path).read_text()):
        body = "\n".join(line for line in raw.splitlines() if not line.strip().startswith("--")).strip()
        if body:
            out.append(body)
    return out


@pytest.fixture(scope="session")
def spark():
    try:
        from pyspark.sql import SparkSession

        session = SparkSession.builder.master("local[1]").appName("access-controls-tests").getOrCreate()
        session.range(1).collect()
        return session
    except Exception as local_exc:  # no Java, no local pyspark, or already inside a Spark Connect runtime
        try:  # an existing session, e.g. a Databricks notebook or the web terminal of a cluster
            session = SparkSession.builder.getOrCreate()
            session.range(1).collect()
            return session
        except Exception:
            pass
        try:  # fall back to Databricks Connect (serverless) when it is installed and configured
            from databricks.connect import DatabricksSession

            session = DatabricksSession.builder.serverless().getOrCreate()
            session.range(1).collect()
            return session
        except Exception as remote_exc:
            msg = f"No SparkSession available (local: {local_exc}; Databricks Connect: {remote_exc})"
            if os.environ.get("REQUIRE_SPARK") == "1":  # CI: the rule tests must run
                pytest.fail(msg)
            pytest.skip(msg)
