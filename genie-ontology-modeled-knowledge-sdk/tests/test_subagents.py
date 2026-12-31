"""Mocked tests for Genie sub-agent routers (build-2 B32, L200-M, D11-D16). No workspace calls."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import yaml

from genie_ontology_modeled_knowledge_sdk import geniespace as gs
from genie_ontology_modeled_knowledge_sdk import subagents as sa
from genie_ontology_modeled_knowledge_sdk.geniespace import MvRef

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "tpch_supply_chain"
SUBS = ["sales", "supply", "finance"]


def _cfg(**extra):
    d = {"project_name": "tpch", "domain_name": DOMAIN, "domain_context": "TPC-H supply chain"}
    d.update(extra)
    return d


def _mvs(n: int, subs=SUBS) -> list[MvRef]:
    return [
        MvRef(name=f"mv_{subs[i % len(subs)]}_{i:03d}", domain=DOMAIN, subdomain=subs[i % len(subs)]) for i in range(n)
    ]


# ----------------------------------------------------------------------------- router plans


@pytest.mark.parametrize("n, routers", [(49, 0), (50, 0), (51, 1), (120, 1)])
def test_router_plans_for_49_50_51_120_metric_views(n, routers):
    agents = gs.plan_agents(_mvs(n))
    plans = sa.plan_routers(_cfg(), agents)
    assert len(plans) == routers
    assert (len(agents) > 1) == bool(routers)
    for plan in plans:
        assert plan.name == f"{DOMAIN}_router_agent" and plan.scope == "domain" and plan.mode == "suggest"
        assert plan.subagent_names == sorted(a.name for a in agents)
        assert len(plan.subagents) <= sa.MAX_SUBAGENTS_PER_PARENT and plan.levels <= sa.MAX_NESTING_LEVELS
        doc = plan.space()
        assert gs.validate_space(doc) == []
        assert len(doc["data_sources"].get("metric_views", []) + doc["data_sources"].get("tables", [])) == 1
        # subagents keep their related_agents pointers (D12)
        assert all(a.related_agents for a in agents)
        for g in plan.subagents:
            assert g.ask_about and g.dont_ask_about
            assert g.subdomain not in {s.replace("_", " ") for s in g.dont_ask_about}


def test_120_mvs_guidance_names_siblings_and_routes_only():
    agents = gs.plan_agents(_mvs(120))
    (plan,) = sa.plan_routers(_cfg(), agents)
    assert len(agents) == 3
    sales = next(g for g in plan.subagents if g.subdomain == "sales")
    assert sales.dont_ask_about == ["finance", "supply"]
    text = " ".join(plan.instructions())
    assert "Never claim a data join across subagents" in text  # D13: routers only route
    assert all(g.agent in text for g in plan.subagents)


def test_overlap_gets_one_preferred_subagent_and_relationships_stay_inside_one_agent():
    agents = gs.plan_agents(_mvs(60, ["sales", "supply"]))
    sales_mv = next(a for a in agents if a.subdomain == "sales").metric_views
    supply_mv = next(a for a in agents if a.subdomain == "supply").metric_views
    details = {sales_mv[0].name: {"measures": ["revenue"]}, supply_mv[0].name: {"measures": ["revenue", "cost"]}}
    (plan,) = sa.plan_routers(
        _cfg(),
        agents,
        mv_details=details,
        page_terms={"supply": ["lead time"]},
        relationships=[(sales_mv[0].name, sales_mv[1].name), (sales_mv[0].name, supply_mv[0].name)],
    )
    preferred = [g.agent for g in plan.subagents if "questions about revenue" in g.prefer_for]
    assert len(preferred) == 1
    supply = next(g for g in plan.subagents if g.subdomain == "supply")
    assert "lead time" in supply.ask_about
    sales = next(g for g in plan.subagents if g.subdomain == "sales")
    assert any(p.startswith("questions that join") for p in sales.prefer_for)
    assert any("no subagent can join" in w for w in plan.warnings)


def test_regulated_domain_forces_off():
    agents = gs.plan_agents(_mvs(120))
    cfg = _cfg(regulated_domain=True, features={"previews": {"subagents_mode": "apply"}})
    info = sa.subagents_mode(cfg, {"subagents_mode": "enabled"})
    assert info["mode"] == "off" and info["source"] == "regulated_domain"
    assert sa.plan_routers(cfg, agents) == []
    assert sa.plan_cross_domain_router(_cfg(regulated_domain=True, cross_domain_agents=[_ref("finance")])) is None
    assert sa.write_subagents_preview([], info, ROOT / "never") is None


def test_off_mode_plans_nothing():
    cfg = _cfg(features={"previews": {"subagents_mode": "off"}})
    assert sa.plan_routers(cfg, gs.plan_agents(_mvs(120))) == []


@pytest.mark.parametrize("probe", [None, {"subagents_mode": "disabled"}, {"subagents_mode": "enabled"}])
def test_apply_falls_back_to_suggest_with_owner_request(probe):
    cfg = _cfg(features={"previews": {"subagents_mode": "apply"}})
    info = sa.subagents_mode(cfg, probe)
    assert info["mode"] == "suggest" and info["requested"] == "apply"
    assert info["warnings"] and all(r["to"] == "owner" and r["priority"] == "normal" for r in info["requests"])
    (plan,) = sa.plan_routers(cfg, gs.plan_agents(_mvs(120)), capabilities=probe)
    assert plan.mode == "suggest" and plan.warnings


def test_sensitive_data_guard_keeps_identifiers_out_of_guidance():
    member = "MBR-0042-ALPHA"
    assert sa.sensitive_hits("ask about jane.doe@example.com")
    assert sa.sensitive_hits("ssn 123-45-6789")
    assert sa.sensitive_hits(f"member {member.lower()}", [member])
    assert sa.sensitive_hits("revenue by region") == []
    with pytest.raises(sa.SensitiveDataError):
        sa.assert_no_sensitive(f"see {member}", [member])
    agents = gs.plan_agents(_mvs(120))
    sales = next(a for a in agents if a.subdomain == "sales")
    (plan,) = sa.plan_routers(
        _cfg(),
        agents,
        descriptions={sales.name: f"Orders for member {member}"},
        page_terms={"sales": ["jane.doe@example.com", "gross margin"]},
        sensitive_values=[member],
    )
    text = "\n".join(plan.instructions()) + json.dumps(plan.space())
    assert member not in text and "jane.doe" not in text and "gross margin" in text
    assert any("sensitive data guard" in w for w in plan.warnings)
    assert all(member not in w for w in plan.warnings)


# ----------------------------------------------------------------------------- limits


def test_check_router_limits():
    assert sa.check_router("p", [f"a{i}" for i in range(sa.MAX_SUBAGENTS_PER_PARENT)]) == []
    assert any("at most 50" in e for e in sa.check_router("p", [f"a{i}" for i in range(51)]))
    # 5 levels including the parent pass, 6 fail
    assert sa.check_router("p", ["a"], chains={"a": ["b", "c", "d"]}) == []
    assert any("6 levels" in e for e in sa.check_router("p", ["a"], chains={"a": ["b", "c", "d", "e"]}))
    assert any("repeats" in e for e in sa.check_router("p", ["a"], chains={"a": ["b", "p"]}))
    assert any("listed twice" in e for e in sa.check_router("p", ["a", "a"]))
    assert any("AI/BI dashboard" in e for e in sa.check_router("p", ["a", "b"], dashboard_agents=["b"]))


def test_dashboard_created_agent_is_refused():
    agents = gs.plan_agents(_mvs(120))
    with pytest.raises(ValueError, match="AI/BI dashboard"):
        sa.plan_routers(_cfg(), agents, dashboard_agents=[agents[0].name])


# ----------------------------------------------------------------------------- cross-domain (D16)


def _ref(domain: str, key: str | None = None) -> dict:
    return {
        "domain": domain,
        "agents_bundle": f"../{domain}/ontology-genie-agents",
        "agent_key": key or f"{domain}_agent",
    }


def _summary(key: str, space_id: str) -> dict:
    return {"workspace": {}, "resources": {"genie_spaces": {key: {"id": space_id}}}}


def test_cross_domain_router_plan_and_levels():
    cfg = _cfg(cross_domain_agents=[_ref("finance"), _ref("claims", "claims_router_agent")])
    anchor = MvRef(name="mv_sales_000", domain=DOMAIN)
    plan = sa.plan_cross_domain_router(cfg, anchor=anchor)
    assert plan is not None and plan.name == sa.CROSS_DOMAIN_ROUTER_KEY and plan.scope == "cross_domain"
    assert plan.subagent_names == ["finance.finance_agent", "claims.claims_router_agent"]
    assert plan.levels == 3  # router -> claims router -> claims subdomain agent
    assert gs.validate_space(plan.space()) == []
    with pytest.raises(ValueError, match="anchor"):
        sa.plan_cross_domain_router(cfg).space()
    deep = {"claims.claims_router_agent": ["a", "b", "c", "d"]}
    with pytest.raises(ValueError, match="levels"):
        sa.plan_cross_domain_router(cfg, chains=deep)
    with pytest.raises(ValueError, match="listed twice"):
        sa.plan_cross_domain_router(_cfg(cross_domain_agents=[_ref("finance"), _ref("finance")]))
    assert sa.plan_cross_domain_router(_cfg()) is None


def test_d16_resolution_skips_missing_domain_with_warning(tmp_path):
    cfg = _cfg(cross_domain_agents=[_ref("finance"), _ref("claims"), _ref("pharmacy")])
    summaries = {
        "../finance/ontology-genie-agents": _summary("finance_agent", "01f0finance"),
        "../claims/ontology-genie-agents": json.dumps(_summary("other_agent", "01f0other")),
    }
    res = sa.resolve_cross_domain(cfg, "prd", summaries, overrides={"pharmacy": {"pharmacy_agent": "01f0override"}})
    assert res["ids"] == {"finance.finance_agent": "01f0finance", "pharmacy.pharmacy_agent": "01f0override"}
    assert res["skipped"] == ["claims.claims_agent"]
    assert len(res["warnings"]) == 1 and "claims.claims_agent" in res["warnings"][0]
    assert res["requests"][0]["to"] == "owner" and res["requests"][0]["priority"] == "normal"
    path = sa.write_cross_domain_ids(res, tmp_path / "ontology-genie-agents")
    assert path == tmp_path / "ontology-genie-agents" / ".rendered" / "cross_domain_agents.prd.json"
    assert json.loads(path.read_text())["skipped"] == ["claims.claims_agent"]
    flat = sa.resolve_cross_domain(cfg, "dev", {}, overrides={"claims.claims_agent": "01f0flat"})
    assert flat["ids"] == {"claims.claims_agent": "01f0flat"} and len(flat["skipped"]) == 2
    with pytest.raises(ValueError, match="target"):
        sa.resolve_cross_domain(cfg, "../prd", {})


# ----------------------------------------------------------------------------- grants, files, preview


def test_router_entry_and_can_view_grants_on_every_subagent():
    agents = gs.plan_agents(_mvs(120))
    (plan,) = sa.plan_routers(_cfg(), agents)
    spaces = dict(sa.router_resource_entry(plan))
    entry = spaces[plan.name]
    assert entry["permissions"] == "${var.agent_permissions}"
    assert entry["file_path"] == f"../.rendered/{plan.name}.geniespace.json"
    for a in agents:
        spaces[a.name] = {**entry, "title": a.name, "file_path": f"../.rendered/{a.name}.geniespace.json"}
    assert sa.check_subagent_grants(spaces, plan.name, plan.subagent_names) == []
    variables = {"agent_permissions": [{"level": "CAN_RUN", "group_name": "account users"}]}
    assert sa.check_subagent_grants(spaces, plan.name, plan.subagent_names, variables) == []
    spaces[agents[0].name] = {**spaces[agents[0].name], "permissions": [{"level": "CAN_RUN", "group_name": "x"}]}
    errors = sa.check_subagent_grants(spaces, plan.name, plan.subagent_names, variables)
    assert len(errors) == 1 and "lacks CAN_VIEW" in errors[0]
    assert sa.check_subagent_grants(spaces, plan.name, ["missing_agent"])


def test_template_documents_router_entry_and_grants():
    text = (ROOT / "templates" / "ontology-genie-agents" / "resources" / "genie_agents.yml").read_text(encoding="utf-8")
    assert yaml.safe_load(text)["resources"]["genie_spaces"] == {}
    assert "<domain>_router_agent:" in text and "CAN VIEW" in text
    assert "permissions: ${var.agent_permissions}" in text


def test_router_files_and_preview(tmp_path):
    agents = gs.plan_agents(_mvs(120))
    plans = sa.plan_routers(_cfg(), agents)
    written = sa.write_router_files(plans, tmp_path / "agents")
    assert [Path(p).name for p in written] == [f"{DOMAIN}_router_agent.geniespace.json"]
    assert gs.validate_space(json.loads(Path(written[0]).read_text())) == []
    info = sa.subagents_mode(_cfg())
    res = sa.resolve_cross_domain(_cfg(cross_domain_agents=[_ref("claims")]), "dev", {})
    path = sa.write_subagents_preview(plans, info, tmp_path, cross_domain=res)
    assert path == str(tmp_path / sa.PREVIEW_FILE)
    md = Path(path).read_text()
    for needle in ("Manual attach checklist", "CAN EDIT", "CAN VIEW", "Owner request", "C22", "claims.claims_agent"):
        assert needle in md, needle
    assert all(g.agent in md for p in plans for g in p.subagents)
    assert sa.render_subagents_preview([], info).count("No router") == 1


# ----------------------------------------------------------------------------- one literal for the limit


def test_one_numeric_literal_for_agent_data_source_limit():
    src = ROOT / "src" / "genie_ontology_modeled_knowledge_sdk"
    pattern = re.compile(r"^\s*(MAX_DATA_SOURCES|AGENT_DATA_SOURCE_LIMIT)\s*=\s*\d+", re.M)
    hits = [(p.name, m.group(1)) for p in sorted(src.glob("*.py")) for m in pattern.finditer(p.read_text())]
    assert hits == [("geniespace.py", "MAX_DATA_SOURCES")]
    from genie_ontology_modeled_knowledge_sdk.config import AGENT_DATA_SOURCE_LIMIT

    assert AGENT_DATA_SOURCE_LIMIT is gs.MAX_DATA_SOURCES
