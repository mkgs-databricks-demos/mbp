"""Static checks for the Genie Agent bundle template (templates/ontology-genie-agents, DAB 2).

The live check (`bundle validate --strict --target dev` on a freshly scaffolded bundle) is
run by the build gate with the CLI; these tests cover what can be checked without a
workspace. ``test_fresh_scaffold_bundle_validates_with_cli`` runs the live check too when
``GOS_BUNDLE_VALIDATE=1`` and the ``databricks`` CLI is on ``PATH`` (it needs workspace auth);
``GOS_AGENTS_DEV_OVERRIDES`` may point at a real dev ``variable-overrides.json`` to use instead
of the fixture below (its values are never printed).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from genie_ontology_modeled_knowledge_sdk import dashboard, geniespace, relationships, scaffold
from genie_ontology_modeled_knowledge_sdk import setup_project as sp

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "templates" / "ontology-genie-agents"
TPCH_BUNDLE = ROOT / "examples" / "tpch" / "ontology-genie-agents"
DASH_FIXTURES = Path(__file__).parent / "fixtures" / "dashboard"
DASHBOARD_VARIABLES = ("dashboard_data_access", "dashboard_run_as", "dashboard_permissions")
EMBED_REF = "${var.dashboard_data_access.embed_credentials}"
RESOURCES = BUNDLE / "resources"
AGENTS = BUNDLE / "agents"
RENDERED_DIR = ".rendered"
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
# Template reference samples that scaffold never copies and no resource entry points at.
PLACEHOLDER_NAMES = {p.name for p in scaffold.PLACEHOLDER_FILES if p.parts[0] == "ontology-genie-agents"}

# Dev overrides fixture: the keys an owner writes in .databricks/bundle/dev/variable-overrides.json.
DEV_OVERRIDES = {"warehouse_id": "0123456789abcdef", "catalog": "dev_catalog", "schema": "dev_user_ontology_fixture"}
SCAFFOLD_CONFIG = {
    "domain_name": "fixture_domain",
    "domain_context": "Fixture domain used to check that a freshly scaffolded agents bundle validates.",
    "source_tables": ["samples.tpch.orders"],
    "target_catalog": "main",
    "target_schema": "ontology_fixture",
}


def _load(path: Path) -> dict:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict), f"{path} is not a YAML mapping"
    return doc


def _bundle() -> dict:
    return _load(BUNDLE / "databricks.yml")


def _resource_files() -> list[Path]:
    return sorted(RESOURCES.glob("*.yml"))


def _genie_spaces() -> dict[str, tuple[Path, dict]]:
    spaces: dict[str, tuple[Path, dict]] = {}
    for path in _resource_files():
        for key, spec in ((_load(path).get("resources") or {}).get("genie_spaces") or {}).items():
            assert key not in spaces, f"duplicate genie_spaces key {key}"
            spaces[key] = (path, spec)
    return spaces


def _source_for(yml: Path, file_path: str) -> Path:
    """Pre-render source of a file_path (file_path is relative to the YAML file)."""
    resolved = (yml.parent / file_path).resolve()
    rel = resolved.relative_to(BUNDLE.resolve())
    if rel.parts and rel.parts[0] == RENDERED_DIR:
        return AGENTS / Path(*rel.parts[1:])
    return resolved


def test_yaml_parses():
    _bundle()
    files = _resource_files()
    assert files, "no resources/*.yml"
    for path in files:
        _load(path)


def test_engine_direct_and_includes_resources():
    bundle = _bundle()
    assert bundle["bundle"]["engine"] == "direct"
    assert "resources/*.yml" in bundle.get("include", [])


def test_targets_dev_and_prd():
    targets = _bundle()["targets"]
    assert set(targets) == {"dev", "prd"}
    assert targets["dev"]["mode"] == "development"
    assert targets["dev"].get("default") is True
    assert targets["prd"]["mode"] == "production"
    assert targets["dev"]["variables"]["genie_parent_path"] == "${workspace.root_path}/genie"


def test_variables():
    variables = _bundle()["variables"]
    for name in ("warehouse_id", "catalog", "schema", "agent_permissions", "genie_parent_path"):
        assert name in variables, name
        assert variables[name].get("description"), f"{name} has no description"
    assert "consumer_group" not in variables and "curator_group" not in variables
    for required in ("warehouse_id", "catalog", "schema"):
        assert "default" not in variables[required], f"{required} must not have a default"
    # Owner decision 2026-11-26: CAN_RUN for `account users` by default; dev adds no one beyond the developer.
    perms = variables["agent_permissions"]
    assert perms["type"] == "complex"
    assert perms["default"] == [{"level": "CAN_RUN", "group_name": "account users"}]
    assert _bundle()["targets"]["dev"]["variables"]["agent_permissions"] == []
    assert "agent_permissions" not in (_bundle()["targets"]["prd"].get("variables") or {})


def test_no_hosts_or_user_names():
    texts = [(BUNDLE / "databricks.yml").read_text(encoding="utf-8")] + [
        p.read_text(encoding="utf-8") for p in _resource_files()
    ]
    for text in texts:
        assert "host:" not in text
        assert "user_name" not in text
        assert "service_principal_name" not in text
        assert not EMAIL.search(text), "e-mail address in bundle YAML"

    def walk(node):
        if isinstance(node, dict):
            assert "host" not in node
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(_bundle())


def test_template_has_no_agent_entries():
    """B34: the template starts with an empty genie_spaces map; agent curation writes the entries."""
    for path in _resource_files():
        resources = _load(path).get("resources") or {}
        if "genie_spaces" in resources:
            assert resources["genie_spaces"] == {}, f"{path.name}: template must not define agents"
    assert _genie_spaces() == {}
    assert "genie_spaces: {}" in (RESOURCES / "genie_agents.yml").read_text(encoding="utf-8")


def test_genie_spaces_resource_shape():
    spaces = _genie_spaces()
    allowed = {"title", "description", "warehouse_id", "file_path", "serialized_space", "parent_path", "permissions"}
    for key, (_, spec) in spaces.items():
        assert set(spec) <= allowed, f"{key}: unknown keys {set(spec) - allowed}"
        assert spec["warehouse_id"] == "${var.warehouse_id}"
        assert spec["parent_path"] == "${var.genie_parent_path}"
        assert spec.get("title")
        assert spec.get("file_path"), f"{key}: file_path missing"
        assert spec["permissions"] == "${var.agent_permissions}"


def test_file_path_sources_exist():
    for key, (yml, spec) in _genie_spaces().items():
        src = _source_for(yml, spec["file_path"])
        assert src.is_file(), f"{key}: source {src} for file_path {spec['file_path']} does not exist"
        assert src.name.endswith(geniespace.SPACE_FILE_SUFFIX)


def test_one_resource_per_agent_file():
    """Every non-placeholder agent file has exactly one resource entry, and vice versa."""
    sources = sorted(_source_for(yml, spec["file_path"]).name for yml, spec in _genie_spaces().values())
    files = sorted(p.name for p in AGENTS.glob(f"*{geniespace.SPACE_FILE_SUFFIX}") if p.name not in PLACEHOLDER_NAMES)
    assert sources == files
    assert not set(sources) & PLACEHOLDER_NAMES, "no resource may point at the template placeholder"


@pytest.fixture()
def fresh_bundle(tmp_path: Path) -> Path:
    """A freshly scaffolded agents bundle with the dev overrides fixture written, before any curation."""
    target = tmp_path / "fresh"
    scaffold.scaffold_project(SCAFFOLD_CONFIG, target, ROOT, project_name="fresh")
    bundle = target / "ontology-genie-agents"
    overrides = bundle / ".databricks" / "bundle" / "dev" / "variable-overrides.json"
    overrides.parent.mkdir(parents=True)
    real = os.environ.get("GOS_AGENTS_DEV_OVERRIDES")
    if real:
        shutil.copyfile(real, overrides)
    else:
        overrides.write_text(json.dumps(DEV_OVERRIDES), encoding="utf-8")
    return bundle


def test_fresh_scaffold_bundle_is_valid_before_curation(fresh_bundle: Path):
    """B34: no placeholder agent, no genie_spaces entry, and every required variable is resolved for dev."""
    assert not list((fresh_bundle / "agents").glob(f"*{geniespace.SPACE_FILE_SUFFIX}"))
    assert (fresh_bundle / "agents" / ".gitkeep").is_file()
    for path in sorted((fresh_bundle / "resources").glob("*.yml")):
        spaces = ((_load(path).get("resources") or {}).get("genie_spaces")) or {}
        assert spaces == {}, f"{path.name}: fresh scaffold defines agents {sorted(spaces)}"
    bundle = _load(fresh_bundle / "databricks.yml")
    assert bundle["bundle"]["name"] == "fresh-ontology-genie-agents"
    overrides = json.loads(
        (fresh_bundle / ".databricks" / "bundle" / "dev" / "variable-overrides.json").read_text(encoding="utf-8")
    )
    dev_vars = bundle["targets"]["dev"].get("variables") or {}
    unresolved = [
        name
        for name, spec in bundle["variables"].items()
        if "default" not in spec and name not in dev_vars and name not in overrides
    ]
    assert unresolved == [], f"dev variables without a value: {unresolved}"
    assert set(overrides) <= set(bundle["variables"]), "overrides set an undeclared variable"


@pytest.mark.skipif(
    os.environ.get("GOS_BUNDLE_VALIDATE") != "1" or shutil.which("databricks") is None,
    reason="live CLI check: set GOS_BUNDLE_VALIDATE=1 with an authenticated databricks CLI on PATH",
)
def test_fresh_scaffold_bundle_validates_with_cli(fresh_bundle: Path):
    """B34 live check: `bundle validate --strict -t dev` passes on a fresh scaffold (fresh_scaffold_validates)."""
    proc = subprocess.run(
        ["databricks", "bundle", "validate", "--strict", "-t", "dev"],
        cwd=fresh_bundle,
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr[-2000:] or proc.stdout[-2000:]


@pytest.mark.parametrize("path", sorted(AGENTS.glob(f"*{geniespace.SPACE_FILE_SUFFIX}")), ids=lambda p: p.name)
def test_agent_file_tokenized_valid_and_renders(path: Path):
    text = path.read_text(encoding="utf-8")
    doc = json.loads(text)
    assert geniespace.validate_space(doc) == []
    assert "${var." not in text, "bundle variables are not interpolated in file_path JSON; use SDK tokens"
    for table in doc["data_sources"]["tables"]:
        assert table["identifier"].startswith(geniespace.TOKEN_IDENTIFIER_PREFIX + ".")
    rendered = json.loads(geniespace.render_space_text(text, {"catalog": "cat", "schema": "sch", "warehouse_id": "w"}))
    assert geniespace.validate_space(rendered) == []
    assert all(t["identifier"].startswith("cat.sch.") for t in rendered["data_sources"]["tables"])


def test_gitignore():
    lines = {line.strip() for line in (BUNDLE / ".gitignore").read_text(encoding="utf-8").splitlines()}
    assert ".databricks/" in lines
    assert ".rendered/" in lines


def test_readme_records_interpolation_result():
    readme = (BUNDLE / "README.md").read_text(encoding="utf-8")
    assert "Interpolation experiment" in readme
    assert "not interpolated" in readme
    assert re.search(r"CLI v\d+\.\d+\.\d+", readme)
    assert "geniespace render agents .rendered" in readme
    assert "variable-overrides.json" in readme


def test_readme_renders_from_resolved_target():
    readme = (BUNDLE / "README.md").read_text(encoding="utf-8")
    assert "--params" in readme and "resolved_target.json" in readme and "--check" in readme
    assert "agent_permissions" in readme  # documents the per-target override


# --------------------------------------------------------------------------- companion dashboard (B21)


def _dashboards(bundle_dir: Path) -> dict[str, tuple[Path, dict]]:
    out: dict[str, tuple[Path, dict]] = {}
    for path in sorted((bundle_dir / "resources").glob("*.yml")):
        for key, spec in ((_load(path).get("resources") or {}).get("dashboards") or {}).items():
            assert key not in out, f"duplicate dashboards key {key}"
            out[key] = (path, spec)
    return out


def _embed_credentials(bundle_dir: Path, spec: dict, overrides: dict) -> bool:
    """Static resolution of a dashboards entry's embed_credentials for the dev target."""
    assert spec["embed_credentials"] == EMBED_REF
    doc = _load(bundle_dir / "databricks.yml")
    dev_vars = doc["targets"]["dev"].get("variables") or {}
    value = overrides.get("dashboard_data_access", dev_vars.get("dashboard_data_access"))
    if value is None:
        value = doc["variables"]["dashboard_data_access"]["default"]
    assert sp.check_dashboard_data_access(value) == []
    return value["embed_credentials"]


@pytest.mark.parametrize("bundle_dir", [BUNDLE, TPCH_BUNDLE], ids=["template", "tpch"])
def test_dashboard_variables(bundle_dir: Path):
    """D5: viewer data access by default in every target, no grants beyond deployer + admins, no publish var."""
    doc = _load(bundle_dir / "databricks.yml")
    variables = doc["variables"]
    for name in DASHBOARD_VARIABLES:
        assert variables[name].get("description"), f"{name} has no description"
    assert variables["dashboard_data_access"]["type"] == "complex"
    assert variables["dashboard_data_access"]["default"] == sp.dashboard_data_access("viewer")
    assert variables["dashboard_data_access"]["default"] == {"mode": "viewer", "embed_credentials": False}
    assert variables["dashboard_run_as"]["default"] == ""
    assert variables["dashboard_permissions"]["type"] == "complex"
    assert variables["dashboard_permissions"]["default"] == []
    for target in doc["targets"].values():
        assert not set(DASHBOARD_VARIABLES) & set(target.get("variables") or {}), "only overrides change these"
    assert not any("publish" in name for name in variables), "no dashboard_publish variable (D5, 2026-12-15)"
    texts = [(bundle_dir / "databricks.yml").read_text(encoding="utf-8")]
    texts += [p.read_text(encoding="utf-8") for p in (bundle_dir / "resources").glob("*.yml")]
    assert not any("dashboard_publish" in t for t in texts)
    if list((bundle_dir / "dashboards").glob("*.lvdash.json")):
        assert "**/*.lvdash.json" in doc["sync"]["exclude"]
    else:  # strict validate fails on an exclude pattern that matches nothing
        assert "sync" not in doc
        resource_doc = _load(bundle_dir / "resources" / "dashboards.yml")
        assert "sync" not in resource_doc
        assert f'"{dashboard.SYNC_EXCLUDE}"' in (bundle_dir / "resources" / "dashboards.yml").read_text()


def test_dashboard_variables_match_between_template_and_tpch():
    template, tpch = _load(BUNDLE / "databricks.yml"), _load(TPCH_BUNDLE / "databricks.yml")
    for name in DASHBOARD_VARIABLES:
        assert template["variables"][name] == tpch["variables"][name], name
    assert tpch["sync"] == {"exclude": ["**/*.lvdash.json"]}


def test_template_has_no_dashboard_entries():
    """B34: the template starts with an empty dashboards map; dashboard curation writes the entry."""
    assert _dashboards(BUNDLE) == {}
    assert "dashboards: {}" in (RESOURCES / "dashboards.yml").read_text(encoding="utf-8")


def test_tpch_dashboard_entry_is_the_sdk_resource_shape():
    entries = _dashboards(TPCH_BUNDLE)
    assert sorted(entries) == ["tpch_supply_chain"]
    yml, spec = entries["tpch_supply_chain"]
    assert {"tpch_supply_chain": spec} == dashboard.bundle_resource("tpch_supply_chain", "TPC-H Supply Chain")
    assert not {"published", "publish", "run_as"} & set(spec)
    resolved = (yml.parent / spec["file_path"]).resolve().relative_to(TPCH_BUNDLE.resolve())
    assert resolved.parts[0] == RENDERED_DIR
    assert (TPCH_BUNDLE / "dashboards" / Path(*resolved.parts[1:])).is_file(), "tokenized source missing"
    assert _embed_credentials(TPCH_BUNDLE, spec, {}) is False


def test_bundle_resource_rejects_bad_domain():
    with pytest.raises(ValueError):
        dashboard.bundle_resource("bad domain")
    entry = dashboard.bundle_resource("shop")["shop"]
    assert entry["display_name"] == "Shop"
    assert entry["file_path"] == "../.rendered/shop.lvdash.json"


def _curate_dashboard(bundle_dir: Path) -> dict:
    """What dashboard curation + render do: tokenized file, resource entry, rendered copy."""
    rels = relationships.load(DASH_FIXTURES / "relationships" / "shop.yml")
    result = dashboard.build(DASH_FIXTURES / "metric_views", rels)
    src = dashboard.write(result.dashboard, bundle_dir / "dashboards" / "shop.lvdash.json")
    params = dashboard.render_params(DEV_OVERRIDES)
    dashboard.write(dashboard.render(result.dashboard, params), bundle_dir / RENDERED_DIR / src.name)
    spec = dashboard.bundle_resource("shop")
    (bundle_dir / "resources" / "dashboards.yml").write_text(
        yaml.safe_dump(
            {"resources": {"dashboards": spec}, "sync": {"exclude": [dashboard.SYNC_EXCLUDE]}},
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    return spec["shop"]


@pytest.mark.parametrize("mode", [None, "owner"], ids=["default", "owner_override"])
def test_curated_dashboard_embed_credentials(fresh_bundle: Path, mode):
    """Default viewer renders embed_credentials false; a dashboard_data_access owner override renders true."""
    root_config_before = (fresh_bundle / "databricks.yml").read_bytes()
    spec = _curate_dashboard(fresh_bundle)
    assert (fresh_bundle / "databricks.yml").read_bytes() == root_config_before
    overrides = {} if mode is None else {"dashboard_data_access": sp.dashboard_data_access(mode)}
    assert _embed_credentials(fresh_bundle, spec, overrides) is (mode == "owner")
    rendered = json.loads((fresh_bundle / RENDERED_DIR / "shop.lvdash.json").read_text(encoding="utf-8"))
    assert "${" not in json.dumps(rendered["datasets"])
    assert "sync" not in _load(fresh_bundle / "databricks.yml")
    sync = _load(fresh_bundle / "resources" / "dashboards.yml")["sync"]
    assert dashboard.SYNC_EXCLUDE == "../**/*.lvdash.json"
    assert sync == {"exclude": [dashboard.SYNC_EXCLUDE]}
    # Independently check the declaring-folder offset and that the pattern covers the source.
    import posixpath

    root_pattern = posixpath.normpath("resources/" + sync["exclude"][0])
    assert root_pattern == "**/*.lvdash.json"
    assert (fresh_bundle / "dashboards" / "shop.lvdash.json") in fresh_bundle.glob(root_pattern)


@pytest.mark.skipif(
    os.environ.get("GOS_BUNDLE_VALIDATE") != "1" or shutil.which("databricks") is None,
    reason="live CLI check: set GOS_BUNDLE_VALIDATE=1 with an authenticated databricks CLI on PATH",
)
@pytest.mark.parametrize("mode", [None, "owner"], ids=["default", "owner_override"])
def test_curated_dashboard_validates_with_cli(fresh_bundle: Path, mode):
    """B21 live check: `bundle validate --strict -t dev` with and without a dashboard_data_access owner override."""
    _curate_dashboard(fresh_bundle)
    overrides_file = fresh_bundle / ".databricks" / "bundle" / "dev" / "variable-overrides.json"
    values = json.loads(overrides_file.read_text(encoding="utf-8"))
    if mode:
        values["dashboard_data_access"] = sp.dashboard_data_access(mode)
        overrides_file.write_text(json.dumps(values), encoding="utf-8")
    proc = subprocess.run(
        ["databricks", "bundle", "validate", "--strict", "-t", "dev", "-o", "json"],
        cwd=fresh_bundle,
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr[-2000:]
    merged = json.loads(proc.stdout)
    resource = merged["resources"]["dashboards"]["shop"]
    assert resource["embed_credentials"] is (mode == "owner")
    assert "**/*.lvdash.json" in merged["sync"]["exclude"]
    assert "resources/**/*.lvdash.json" not in merged["sync"]["exclude"]
