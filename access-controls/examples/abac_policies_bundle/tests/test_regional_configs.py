"""Static checks on the regional pipeline configs, resources, jobs and SQL. No Spark needed."""

import re

import pytest
import yaml

from conftest import BUNDLE, REGIONAL, RESOURCES, SQL, load_config, sql_statements

RUNNER_PARAMS = re.search(r"PARAMS = \[(.*?)\]", (BUNDLE / "src" / "run_sql.py").read_text(), re.S).group(1)
RUNNER_PARAMS = set(re.findall(r'"(\w+)"', RUNNER_PARAMS))
GOVERNED = yaml.safe_load((BUNDLE / "governed_tags.yml").read_text())
TAG_VALUES = {k: set(v) for group in GOVERNED.values() for k, v in group.items()}
ROW_FILTER_REGIMES = {"reg_tx_genomic", "reg_itar", "reg_tx_sb1188", "reg_dora", "reg_gdpr", "reg_hipaa", "reg_doj"}


@pytest.mark.parametrize("folder", sorted(REGIONAL))
def test_config_resolves(folder):
    raw, cfg = load_config(folder)
    assert "${" not in raw, f"unreplaced variable in {folder} config"
    for key in ("config_version", "source_system", "auto_loader", "bronze"):
        assert key in cfg
    al = cfg["auto_loader"]
    assert al["format"] == "json" and al["inferColumnTypes"] is False
    assert al["cleanSource"] == "DELETE" and "cleanSourceRetentionPeriod" in al


@pytest.mark.parametrize("folder", sorted(REGIONAL))
def test_bronze_follows_house_pattern(folder):
    _, cfg = load_config(folder)
    for src in cfg["bronze"]:
        assert {"name", "table", "comment", "landing_path", "envelope", "archive"} <= set(src)
        assert src["landing_path"].startswith("/Volumes/")
        assert src["archive"] != src["table"], "archive must be a separate, never-cleaned table"
        assert src["envelope"], "typed routing keys are required"


@pytest.mark.parametrize("folder", ["emea_transfer_gate", "me_residency"])
def test_pseudonymised_product_never_keeps_raw_identifiers(folder):
    _, cfg = load_config(folder)
    p = cfg["products"]["pseudonymised"]
    assert p["hash_columns"], "at least one identifier must be hashed"
    assert not set(p["hash_columns"]) & set(p["drop_columns"]), "a column cannot be both hashed and dropped"
    agg = cfg["products"]["aggregates"]
    assert agg["min_group_size"] >= 10, "small-group suppression must be at least 10"


def test_emea_drops_special_category_columns():
    _, cfg = load_config("emea_transfer_gate")
    special = {"diagnosis"}
    assert special <= set(cfg["products"]["pseudonymised"]["drop_columns"])
    for quasi in ("birth_date", "postcode", "claim_date"):
        assert quasi in cfg["products"]["pseudonymised"]["drop_columns"], f"{quasi} must be generalised, not kept"


def test_me_guard_and_products():
    _, cfg = load_config("me_residency")
    g = cfg["residency_guard"]
    assert g["country"] == "SA" and g["allowed_domains"] == ["banking"]
    assert ".me_quarantine." in g["quarantine"]
    assert "merchant_name" in cfg["products"]["pseudonymised"]["drop_columns"]


def test_usfed_vendor_product_and_doj_tables():
    _, cfg = load_config("usfed_doj_gate")
    vp = cfg["vendor_product"]
    assert vp["exclude_part2"] is True and vp["age_cap"] == 90
    assert ".usfed_vendor." in vp["table"]
    for key in ("thresholds", "countries_of_concern", "vendor_registry", "inventory", "vendor_status"):
        assert ".usfed_gov." in cfg["doj"][key], f"{key} must live in the ungated usfed_gov schema"


@pytest.mark.parametrize("folder", sorted(REGIONAL))
def test_pipeline_resource_points_at_existing_config(folder):
    res = yaml.safe_load((RESOURCES / f"{folder}.pipeline.yml").read_text())
    p = res["resources"]["pipelines"][folder]
    assert p["serverless"] is True and p["root_path"] == "../src/pipelines"
    cfg_path = p["configuration"]["config_path"].replace("${workspace.file_path}/", "")
    assert (BUNDLE / cfg_path).is_file(), cfg_path
    include = p["libraries"][0]["glob"]["include"].replace("../", "").rstrip("*").rstrip("/")
    assert list((BUNDLE / include).glob("*.py")), f"no transformations under {include}"
    _, keys = REGIONAL[folder]
    assert set(keys) <= set(p["configuration"]), "every substituted key must be passed in configuration"


@pytest.mark.parametrize("folder", sorted(REGIONAL))
def test_job_tasks_reference_real_files(folder):
    job = yaml.safe_load((RESOURCES / f"{folder}.job.yml").read_text())["resources"]["jobs"][folder]
    keys = [t["task_key"] for t in job["tasks"]]
    assert len(keys) == len(set(keys))
    for i, t in enumerate(job["tasks"]):
        if i:
            assert t["depends_on"] == [{"task_key": keys[i - 1]}], "tasks run in sequence"
        nb = t.get("notebook_task")
        if nb and "sql_file" in nb.get("base_parameters", {}):
            assert (BUNDLE / "src" / nb["base_parameters"]["sql_file"]).is_file()
        if "pipeline_task" in t:
            assert folder in t["pipeline_task"]["pipeline_id"]


REGIONAL_SQL = sorted(p for p in SQL.glob("*.sql") if 12 <= int(p.name[:2]) <= 20)
POLICY_SQL = sorted(p for p in SQL.glob("*.sql") if 1 <= int(p.name[:2]) <= 20)


@pytest.mark.parametrize("path", REGIONAL_SQL, ids=lambda p: p.name)
def test_sql_uses_only_runner_parameters(path):
    used = set(re.findall(r"\$\{(\w+)\}", path.read_text()))
    assert used <= RUNNER_PARAMS, f"unknown parameters {used - RUNNER_PARAMS}"


@pytest.mark.parametrize("path", REGIONAL_SQL, ids=lambda p: p.name)
def test_tag_values_are_governed(path):
    for key, value in re.findall(r"'(\w+)'\s*=\s*'([\w$\{\}]+)'", path.read_text()):
        if key in TAG_VALUES and not value.startswith("${"):
            assert value in TAG_VALUES[key], f"{key}={value} is not an allowed governed tag value"


@pytest.mark.parametrize("path", POLICY_SQL, ids=lambda p: p.name)
def test_row_filter_policies_exclude_every_other_regime(path):
    for stmt in sql_statements(path):
        if "ROW FILTER" not in stmt or "POLICY" not in stmt:
            continue
        when = stmt.split("WHEN", 1)[1]
        regimes = set(re.findall(r"has_tag(?:_value)?\('(reg_\w+)'", when))
        if regimes:  # reg_* policies take part in the partition matrix
            positive = {r for r in regimes if f"NOT has_tag('{r}')" not in when}
            assert regimes | {r for r in ROW_FILTER_REGIMES} == regimes, (
                f"{path.name}: WHEN must mention every row-filter regime; missing {ROW_FILTER_REGIMES - regimes}"
            )
            assert len(positive) >= 1


@pytest.mark.parametrize("path", REGIONAL_SQL, ids=lambda p: p.name)
def test_policies_exempt_only_governance_and_pipeline(path):
    for stmt in sql_statements(path):
        if "CREATE OR REPLACE POLICY" in stmt:
            assert "TO `account users`" in stmt
            exempt = set(re.findall(r"`(\$\{\w+\})`", stmt.split("EXCEPT", 1)[1].split("FOR TABLES")[0]))
            assert exempt == {"${governance_group}", "${pipeline_principal}"}


def test_partition_matrix_gets_reg_doj():
    text = (SQL / "18_usfed_setup.sql").read_text()
    assert "array('reg_doj')" in text and "doj_vendor_gate_rows" in text
    assert "reg_doj" in TAG_VALUES and "vendor_product" in TAG_VALUES["reg_doj"]


def test_gdpr_gate_reads_transfer_register():
    gate = (SQL / "05_gdpr.sql").read_text()
    assert "security.gdpr_transfer_register" in gate and "approved_by <> r.requested_by" in gate
    assert "security.gdpr_transfer_register" in (SQL / "00_foundation.sql").read_text()


def test_checks_fail_the_task():
    for name in ("14_emea_checks.sql", "17_me_checks.sql", "20_usfed_checks.sql"):
        assert "assert_true" in (SQL / name).read_text(), name


def test_emea_aggregates_are_outside_the_gdpr_gate():
    _, cfg = load_config("emea_transfer_gate")
    agg = cfg["products"]["aggregates"]["table"]
    assert ".emea_reporting." in agg, "aggregates must not sit in a reg_gdpr-tagged schema"
    setup = (SQL / "12_emea_setup.sql").read_text()
    assert "emea_reporting" in setup and "emea_reporting SET TAGS" not in setup
