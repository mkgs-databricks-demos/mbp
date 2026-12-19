"""Tests for genie_ontology_modeled_knowledge_sdk.config (input contract)."""

from __future__ import annotations

import json

import jsonschema
import pytest
import yaml
from conftest import TPCH_TABLES, FakeWorkspaceClient

from genie_ontology_modeled_knowledge_sdk import __version__
from genie_ontology_modeled_knowledge_sdk.config import (
    DEFAULT_MAX_METRIC_VIEWS_PER_AGENT,
    SdkConfig,
    check_access,
    config_from_dict,
    expand_tables,
    load_config,
    load_schema,
    validate_config,
)

# --- schema and validate_config -------------------------------------------------


def test_version():
    assert __version__ == "0.2.1"


def test_schema_is_draft_2020_12_and_accepts_tpch_config(tpch_config):
    schema = load_schema()
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.Draft202012Validator(schema).validate(tpch_config)  # raises if invalid
    assert validate_config(tpch_config) == []


def test_schema_rejects_config_with_no_source_inputs(tpch_config):
    del tpch_config["source_tables"]
    validator = jsonschema.Draft202012Validator(load_schema())
    assert not validator.is_valid(tpch_config)
    errors = validate_config(tpch_config)
    assert len(errors) == 1
    assert "at least one of source_catalogs, source_schemas, source_tables" in errors[0]


def test_empty_source_lists_count_as_missing(tpch_config):
    tpch_config.update(source_tables=[], source_schemas=[], source_catalogs=[])
    errors = validate_config(tpch_config)
    assert any("at least one of source_catalogs" in e for e in errors)


@pytest.mark.parametrize("key", ["source_catalogs", "source_schemas", "source_tables"])
def test_any_single_source_input_is_enough(key):
    value = {
        "source_catalogs": ["samples"],
        "source_schemas": ["samples.tpch"],
        "source_tables": ["samples.tpch.orders"],
    }[key]
    d = {"target_catalog": "main", "target_schema": "s", "domain_name": "d", "domain_context": "ctx", key: value}
    assert validate_config(d) == []


@pytest.mark.parametrize("key", ["target_catalog", "target_schema", "domain_name", "domain_context"])
def test_required_fields(tpch_config, key):
    del tpch_config[key]
    errors = validate_config(tpch_config)
    assert errors and any(key in e for e in errors)


@pytest.mark.parametrize("name", ["TpchSupply", "tpch-supply", "1tpch", "tpch supply"])
def test_domain_name_must_be_snake_case(tpch_config, name):
    tpch_config["domain_name"] = name
    errors = validate_config(tpch_config)
    assert any(e.startswith("domain_name:") for e in errors)


def test_two_part_table_name_is_an_error(tpch_config):
    tpch_config["source_tables"] = ["samples.tpch.orders", "tpch.lineitem"]
    errors = validate_config(tpch_config)
    assert errors == ["source_tables[1]: 'tpch.lineitem' must be a 3-part name catalog.schema.table"]


def test_table_name_with_empty_part_is_an_error(tpch_config):
    tpch_config["source_tables"] = ["samples..orders"]
    assert validate_config(tpch_config) == [
        "source_tables[0]: 'samples..orders' must be a 3-part name catalog.schema.table"
    ]


def test_schema_names_must_be_two_part(tpch_config):
    tpch_config["source_schemas"] = ["tpch"]
    assert validate_config(tpch_config) == ["source_schemas[0]: 'tpch' must be a 2-part name catalog.schema"]


def test_unknown_keys_and_bad_types_are_rejected(tpch_config):
    tpch_config["surprise"] = True
    tpch_config["max_metric_views_per_agent"] = 0
    tpch_config["supplemental_volume_dirs"] = ["/tmp/context"]
    errors = validate_config(tpch_config)
    assert any("surprise" in e for e in errors)
    assert any(e.startswith("max_metric_views_per_agent:") for e in errors)
    assert any(e.startswith("supplemental_volume_dirs.0:") for e in errors)


def test_non_dict_config():
    assert validate_config(["not", "a", "dict"]) == ["config: must be a JSON object"]


def test_max_metric_views_above_limit_warns_but_is_not_an_error(tpch_config):
    import warnings

    from genie_ontology_modeled_knowledge_sdk import geniespace
    from genie_ontology_modeled_knowledge_sdk.config import AGENT_DATA_SOURCE_LIMIT, config_warnings

    # One source of the limit (D14): config follows geniespace; B17 C18 verdict is 50.
    assert AGENT_DATA_SOURCE_LIMIT == geniespace.MAX_DATA_SOURCES == 50
    tpch_config["max_metric_views_per_agent"] = 51
    with pytest.warns(UserWarning, match="above 50"):
        assert validate_config(tpch_config) == []
    assert len(config_warnings(tpch_config)) == 1
    tpch_config["max_metric_views_per_agent"] = 50
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert validate_config(tpch_config) == []
    assert config_warnings(tpch_config) == [] and config_warnings([]) == []
    del tpch_config["max_metric_views_per_agent"]
    assert config_warnings(tpch_config) == []


# --- SdkConfig, config_from_dict, load_config ---------------------------------------


def test_config_from_dict_applies_defaults(tpch_config):
    del tpch_config["max_metric_views_per_agent"]
    cfg = config_from_dict(tpch_config)
    assert isinstance(cfg, SdkConfig)
    assert cfg.max_metric_views_per_agent == DEFAULT_MAX_METRIC_VIEWS_PER_AGENT == 50
    assert cfg.source_catalogs == [] and cfg.warehouse_id is None
    assert cfg.source_tables == [f"samples.tpch.{t}" for t in TPCH_TABLES]


def test_config_from_dict_raises_with_all_problems():
    with pytest.raises(ValueError) as exc:
        config_from_dict({"domain_name": "Bad-Name"})
    msg = str(exc.value)
    assert "target_catalog" in msg and "domain_name" in msg and "source_catalogs" in msg


def test_to_dict_round_trip(tpch_config):
    cfg = config_from_dict(tpch_config)
    d = cfg.to_dict()
    assert "warehouse_id" not in d and "source_catalogs" not in d  # None / empty omitted
    assert validate_config(d) == []
    assert config_from_dict(d) == cfg


def test_load_config_json_and_yaml(tmp_path, tpch_config):
    jpath = tmp_path / "sdk_config.json"
    jpath.write_text(json.dumps(tpch_config))
    ypath = tmp_path / "sdk_config.yml"
    ypath.write_text(yaml.safe_dump(tpch_config))
    assert load_config(jpath) == load_config(str(ypath)) == config_from_dict(tpch_config)


def test_load_config_invalid_file_raises(tmp_path):
    p = tmp_path / "sdk_config.json"
    p.write_text(json.dumps({"target_catalog": "main"}))
    with pytest.raises(ValueError):
        load_config(p)


# --- expand_tables -------------------------------------------------------------


def test_expand_tables_from_tables_is_sorted_unique(tpch_config, fake_ws):
    tpch_config["source_schemas"] = ["samples.tpch"]  # overlaps every source_tables entry
    tables = expand_tables(tpch_config, fake_ws)
    assert tables == sorted(f"samples.tpch.{t}" for t in TPCH_TABLES)


def test_expand_tables_from_schemas_and_catalogs(fake_ws):
    base = {"target_catalog": "main", "target_schema": "s", "domain_name": "d", "domain_context": "c"}
    from_schema = expand_tables({**base, "source_schemas": ["samples.tpch"]}, fake_ws)
    assert from_schema == sorted(f"samples.tpch.{t}" for t in TPCH_TABLES)

    from_catalog = expand_tables(
        {**base, "source_catalogs": ["samples"], "source_tables": ["samples.tpch.orders"]}, fake_ws
    )
    assert "samples.nyctaxi.trips" in from_catalog
    assert not any(".information_schema." in t for t in from_catalog)
    assert len(from_catalog) == len(TPCH_TABLES) + 1
    assert from_catalog == sorted(set(from_catalog))


# --- check_access ---------------------------------------------------------------


def test_check_access_ok(tpch_config, fake_ws):
    tpch_config["supplemental_volume_dirs"] = ["/Volumes/main/ontology_tpch/context"]
    tpch_config["source_catalogs"] = ["samples"]
    tpch_config["source_schemas"] = ["samples.tpch"]
    assert check_access(tpch_config, fake_ws) == []
    assert check_access(config_from_dict(tpch_config), fake_ws) == []


def test_check_access_problem_messages(tpch_config, fake_ws):
    tpch_config.update(
        source_catalogs=["nope_catalog"],
        source_schemas=["samples.nope"],
        source_tables=["samples.tpch.orders", "samples.tpch.missing"],
        target_catalog="absent_target",
        supplemental_volume_dirs=["/Volumes/main/ontology_tpch/missing_dir"],
    )
    problems = check_access(tpch_config, fake_ws)
    assert len(problems) == 5
    expected_prefixes = [
        "source catalog 'nope_catalog': not found or not accessible",
        "source schema 'samples.nope': not found or not accessible",
        "source table 'samples.tpch.missing': not found or not accessible",
        "target catalog 'absent_target': not found or not accessible",
        "supplemental volume dir '/Volumes/main/ontology_tpch/missing_dir': not found or not accessible",
    ]
    for prefix, problem in zip(expected_prefixes, problems, strict=False):
        assert problem.startswith(prefix), problem
    assert "does not exist" in problems[0]  # underlying error is kept


def test_check_access_never_raises(tpch_config):
    class Exploding:
        def __getattr__(self, name):
            raise RuntimeError("client is broken")

    problems = check_access(tpch_config, Exploding())
    assert problems and all(isinstance(p, str) for p in problems)

    # an invalid config is reported, not raised
    assert check_access({"target_catalog": "main"}, FakeWorkspaceClient())[0].startswith("config:")


def test_check_access_permission_denied_is_reported(tpch_config, fake_ws):
    def denied(name):
        raise PermissionError("User does not have USE CATALOG on catalog 'samples'")

    fake_ws.tables.get = denied
    problems = check_access(tpch_config, fake_ws)
    assert len(problems) == len(TPCH_TABLES)
    assert "USE CATALOG" in problems[0]


# --- build-2 keys and feature modes (B18, session 57) ---------------------------------

FULL_FEATURES = {
    "companion_dashboard": {"enabled": True, "relationships": True, "publish": False},
    "previews": {
        "default_mode": "suggest",
        "mv_relationships": "suggest",
        "query_time_joins": "suggest",
        "wikis": "suggest",
        "pages_publish": "suggest",
        "local_mv_mode": "suggest",
        "domain_creation": "suggest",
        "subagents_mode": "suggest",
    },
}


def _full(tpch_config):
    return {
        **tpch_config,
        "features": FULL_FEATURES,
        "regulated_domain": False,
        "bi_import_dirs": ["/Volumes/main/ontology_tpch/context/bi_import"],
        "cross_domain_agents": [
            {"domain": "bakehouse_sales", "agents_bundle": "../bakehouse/ontology-genie-agents", "agent_key": "sales"}
        ],
        "sdk_version": "0.2.0",
    }


def test_tpch_example_config_validates_unchanged():
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "examples" / "tpch" / "sdk_config.json"
    raw = json.loads(path.read_text())
    assert validate_config(raw) == []
    if "features" in raw:
        assert raw["features"].get("previews", {}).get("mv_relationships") != "apply"
    cfg = config_from_dict(raw)
    assert cfg.regulated_domain is None and cfg.sdk_version is None
    assert cfg.to_dict() == raw


def test_every_new_key_round_trips(tpch_config):
    full = _full(tpch_config)
    assert validate_config(full) == []
    cfg = config_from_dict(full)
    assert cfg.features == FULL_FEATURES and cfg.cross_domain_agents[0]["agent_key"] == "sales"
    d = cfg.to_dict()
    assert d == full and validate_config(d) == [] and config_from_dict(d) == cfg
    d["features"]["previews"]["wikis"] = "apply"  # to_dict is a deep copy
    assert cfg.features["previews"]["wikis"] == "suggest"


@pytest.mark.parametrize(
    "patch,where",
    [
        ({"features": {"previews": {"wikis": "on"}}}, "features.previews.wikis"),
        ({"features": {"previews": {"local_mv_mode": "apply"}}}, "features.previews.local_mv_mode"),
        ({"features": {"previews": {"default_mode": "apply_extend"}}}, "features.previews.default_mode"),
        ({"features": {"surprise": {}}}, "features"),
        ({"features": {"companion_dashboard": {"enabled": "yes"}}}, "features.companion_dashboard.enabled"),
        ({"regulated_domain": "true"}, "regulated_domain"),
        ({"sdk_version": "latest"}, "sdk_version"),
        ({"cross_domain_agents": [{"domain": "x", "agents_bundle": "b"}]}, "cross_domain_agents.0"),
        ({"cross_domain_agents": [{"domain": "x", "agents_bundle": "b", "agent_key": "k", "id": "1"}]}, "cross"),
        ({"bi_import_dirs": [""]}, "bi_import_dirs.0"),
    ],
)
def test_new_keys_reject_bad_values(tpch_config, patch, where):
    errors = validate_config({**tpch_config, **patch})
    assert any(e.startswith(where) for e in errors), errors


@pytest.mark.parametrize("where", ["top", "previews"])
def test_old_local_metric_views_key_is_rejected_naming_local_mv_mode(tpch_config, where):
    if where == "top":
        tpch_config["local_metric_views"] = "suggest"
    else:
        tpch_config["features"] = {"previews": {"local_metric_views": "suggest"}}
    errors = validate_config(tpch_config)
    assert any("local_metric_views" in e and "local_mv_mode" in e for e in errors), errors


def test_no_features_resolves_every_preview_to_suggest_without_warnings(tpch_config):
    import warnings

    from genie_ontology_modeled_knowledge_sdk.config import PREVIEW_FEATURES, config_warnings, resolve_modes

    # max_metric_views_per_agent above the agent limit has its own warning (raised to 50 by B32)
    tpch_config.pop("max_metric_views_per_agent", None)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert validate_config(tpch_config) == []
    assert config_warnings(tpch_config) == []
    resolved = resolve_modes(tpch_config)
    for name in PREVIEW_FEATURES:
        assert resolved["features"][name]["mode"] == "suggest", name
        assert resolved["features"][name]["source"] == "default"
    assert resolved["features"]["local_mv_mode"]["mode"] == "suggest"
    assert resolved["companion_dashboard"] == {"enabled": True, "relationships": True, "publish": False}
    assert resolved["warnings"] == [] and resolved["requests"] == []
    # an empty previews block behaves the same (never off by default, D4)
    assert resolve_modes({**tpch_config, "features": {"previews": {}}})["features"]["wikis"]["mode"] == "suggest"


@pytest.mark.parametrize(
    "previews,capabilities,feature,mode,source,warned",
    [
        ({}, None, "wikis", "suggest", "default", False),  # default
        ({"default_mode": "off"}, None, "wikis", "off", "default", False),  # explicit default
        ({"default_mode": "off", "wikis": "suggest"}, None, "wikis", "suggest", "override", False),  # override wins
        ({"wikis": "apply"}, {"wikis": "enabled"}, "wikis", "apply", "override", False),  # apply + probe ok
        ({"wikis": "apply"}, {"wikis": "disabled"}, "wikis", "suggest", "override", True),  # failed apply
        ({"wikis": "apply"}, {"wikis": {"status": "unknown"}}, "wikis", "suggest", "override", True),  # unknown
        ({"wikis": "apply"}, None, "wikis", "suggest", "override", True),  # not probed
        ({"default_mode": "apply"}, {"mv_relationships": "enabled"}, "mv_relationships", "apply", "default", False),
    ],
)
def test_mode_resolution_table(tpch_config, previews, capabilities, feature, mode, source, warned):
    from genie_ontology_modeled_knowledge_sdk.config import resolve_modes

    resolved = resolve_modes({**tpch_config, "features": {"previews": previews}}, capabilities)
    f = resolved["features"][feature]
    assert (f["mode"], f["source"]) == (mode, source)
    assert bool(f["warning"]) is warned
    requests = [r for r in resolved["requests"] if r["feature"] == feature]
    assert len(requests) == (1 if warned else 0)
    if warned:
        assert requests[0]["to"] == "owner" and requests[0]["priority"] == "normal"
        assert f["requested"] == "apply"


def test_regulated_domain_resolution(tpch_config):
    from genie_ontology_modeled_knowledge_sdk.config import config_warnings, resolve_modes

    regulated = {**tpch_config, "regulated_domain": True}
    r = resolve_modes(regulated)["features"]
    assert (r["local_mv_mode"]["mode"], r["local_mv_mode"]["source"]) == ("off", "regulated_domain")
    assert r["subagents_mode"]["mode"] == "off"
    explicit = {**regulated, "features": {"previews": {"local_mv_mode": "apply_extend", "subagents_mode": "apply"}}}
    r = resolve_modes(explicit, {"subagents_mode": "enabled"})["features"]
    assert (r["local_mv_mode"]["mode"], r["local_mv_mode"]["source"]) == ("apply_extend", "override")
    assert (r["subagents_mode"]["mode"], r["subagents_mode"]["source"]) == ("off", "regulated_domain")
    assert any("forced to off" in w for w in config_warnings(explicit))
    # not regulated: local_mv_mode defaults to suggest and is never probe-gated
    r = resolve_modes({**tpch_config, "features": {"previews": {"local_mv_mode": "apply_extend"}}})["features"]
    assert r["local_mv_mode"]["mode"] == "apply_extend" and r["local_mv_mode"]["warning"] == ""


def test_pages_status_is_an_alias_of_pages_publish(tpch_config):
    from genie_ontology_modeled_knowledge_sdk.config import config_warnings, resolve_modes

    published = {**tpch_config, "pages_status": "PUBLISHED"}
    assert validate_config(published) == []
    f = resolve_modes(published, {"pages_publish": "enabled"})["features"]["pages_publish"]
    assert (f["mode"], f["source"]) == ("apply", "pages_status")
    f = resolve_modes({**tpch_config, "pages_status": "DRAFT"})["features"]["pages_publish"]
    assert (f["mode"], f["source"]) == ("suggest", "pages_status")
    both = {**published, "features": {"previews": {"pages_publish": "suggest"}}}
    assert resolve_modes(both)["features"]["pages_publish"]["mode"] == "suggest"  # pages_publish wins
    assert any("pages_publish 'suggest' wins" in w for w in config_warnings(both))
    assert config_from_dict(published).pages_status == "PUBLISHED"


def test_config_with_feature_overrides(tpch_config):
    from genie_ontology_modeled_knowledge_sdk.config import config_with_feature_overrides

    # default widgets: nothing changes
    assert config_with_feature_overrides(tpch_config) == tpch_config
    assert config_with_feature_overrides(tpch_config, overrides={"wikis": "", "local_mv_mode": ""}) == tpch_config
    out = config_with_feature_overrides(
        tpch_config,
        enable_previews="apply",
        overrides={"wikis": "off", "local_mv_mode": "apply_extend"},
        regulated_domain="true",
    )
    assert out["features"]["previews"] == {"default_mode": "apply", "wikis": "off", "local_mv_mode": "apply_extend"}
    assert out["regulated_domain"] is True and "features" not in tpch_config
    assert validate_config(out) == []
    assert config_with_feature_overrides(tpch_config, regulated_domain=False)["regulated_domain"] is False
    for bad in ({"enable_previews": "on"}, {"overrides": {"nope": "off"}}, {"overrides": {"wikis": "apply_extend"}}):
        with pytest.raises(ValueError):
            config_with_feature_overrides(tpch_config, **bad)
    with pytest.raises(ValueError):
        config_with_feature_overrides(tpch_config, regulated_domain="maybe")


def test_config_with_sdk_version(tpch_config):
    from genie_ontology_modeled_knowledge_sdk.config import config_with_sdk_version

    out = config_with_sdk_version(tpch_config, "0.2.0")
    assert out["sdk_version"] == "0.2.0" and "sdk_version" not in tpch_config
    assert validate_config(out) == []
    assert config_with_sdk_version(tpch_config)["sdk_version"] == __version__
    assert "sdk_version" not in config_with_sdk_version(tpch_config, "0+unknown")
