"""Genie sub-agent routers (build-2 B32, L200-M; decisions D11-D16).

Public API:

* ``subagents_mode(cfg, capabilities=None) -> dict`` - effective ``subagents_mode``:
  ``config.resolve_modes`` (``regulated_domain: true`` forces ``off``; ``apply`` stands only
  on an ``enabled`` probe), then ``apply`` drops to ``suggest`` with a warning and an owner
  request while no attach path is verified (``ATTACH_PATH_VERIFIED``, B17 C21).
* ``plan_routers(cfg, agents, ...) -> list[RouterPlan]`` - one domain router per domain whose
  ``geniespace.plan_agents`` result has more than one agent; none when the mode is ``off``.
* ``plan_cross_domain_router(cfg, ...) -> RouterPlan | None`` - project-level router over
  ``cross_domain_agents`` (D16), with the nesting / count / repeat / dashboard checks.
* ``check_router(name, subagents, chains=..., dashboard_agents=...) -> list[str]`` - the
  platform limits: at most ``MAX_SUBAGENTS_PER_PARENT`` subagents per parent, at most
  ``MAX_NESTING_LEVELS`` levels including the parent, no agent twice in a chain, no agent
  created from an AI/BI dashboard.
* ``resolve_cross_domain(cfg, target, summary_json, overrides=None) -> dict`` - D16 id
  resolution from each domain bundle's ``databricks bundle summary -t <target> -o json``;
  a missing domain is skipped with a warning and an owner request, never a failure.
* ``write_cross_domain_ids(resolution, agents_bundle_dir) -> Path`` - the gitignored
  ``.rendered/cross_domain_agents.<target>.json``.
* ``router_resource_entry(plan)`` / ``check_subagent_grants(...)`` - the ``genie_spaces``
  entry of a router and the CAN VIEW rule for its subagents (wave-7 grants).
* ``write_router_files(plans, agents_dir)`` / ``render_subagents_preview(...)`` /
  ``write_subagents_preview(...)`` - ``agents/<domain>_router_agent.geniespace.json`` and
  ``docs/previews/subagents.md`` (summary, guidance, manual attach checklist, owner request).
* ``sensitive_hits(text, values)`` / ``assert_no_sensitive(text, values)`` - the guard that
  keeps PII and identifier values out of routing guidance.

Routers only route (D13): data joins come from metric view relationships inside one agent,
never from a router. Subdomain agents keep their ``related_agents`` pointers (D12).
Sub-agents cannot be attached through the API, ``serialized_space`` or a bundle yet (B17
C21), so routers are deployed as ordinary agents and the subagents are attached by hand.
A router needs at least one data source at create time (B17 C19): it carries one anchor
metric view. Pure Python; no workspace calls.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from genie_ontology_modeled_knowledge_sdk.config import SdkConfig, resolve_modes
from genie_ontology_modeled_knowledge_sdk.geniespace import (
    ROUTER_AGENT_SUFFIX,
    SPACE_FILE_SUFFIX,
    AgentPlan,
    MvRef,
    build_router_space,
    router_agent_name,
    space_to_json,
    validate_space,
)

__all__ = [
    "MAX_SUBAGENTS_PER_PARENT",
    "MAX_NESTING_LEVELS",
    "ATTACH_PATH_VERIFIED",
    "PREVIEW_FILE",
    "CROSS_DOMAIN_ROUTER_KEY",
    "VIEW_LEVELS",
    "SensitiveDataError",
    "SubagentGuidance",
    "RouterPlan",
    "AgentRef",
    "subagents_mode",
    "plan_routers",
    "plan_cross_domain_router",
    "cross_domain_refs",
    "check_router",
    "resolve_cross_domain",
    "write_cross_domain_ids",
    "router_resource_entry",
    "check_subagent_grants",
    "write_router_files",
    "render_subagents_preview",
    "write_subagents_preview",
    "sensitive_hits",
    "assert_no_sensitive",
]

# Platform limits of Genie sub-agents (Genie docs "Subagents", preview; recorded in L200-M).
# Not the data-source limit: that is geniespace.MAX_DATA_SOURCES.
MAX_SUBAGENTS_PER_PARENT = 50
MAX_NESTING_LEVELS = 5  # including the parent
# No verified API / serialized_space / bundle path attaches subagents (B17 C21): apply -> suggest.
ATTACH_PATH_VERIFIED = False
PREVIEW_FILE = "docs/previews/subagents.md"
CROSS_DOMAIN_ROUTER_KEY = "cross_domain_router_agent"
# Genie Agent permission levels that include viewing (a subagent needs CAN VIEW at least).
VIEW_LEVELS = ("CAN_VIEW", "CAN_RUN", "CAN_EDIT", "CAN_MANAGE")
_PRINCIPAL_KEYS = ("user_name", "group_name", "service_principal_name")
_TARGET_RE = re.compile(r"^[A-Za-z0-9_-]+$")
_VAR_RE = re.compile(r"^\$\{var\.([A-Za-z0-9_]+)\}$")

# Values that must never reach guidance text: e-mail, SSN, phone, card / account-like digit runs.
_PII_PATTERNS = (
    re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    re.compile(r"\b\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b"),
    re.compile(r"\b\d{9,}\b"),
)


class SensitiveDataError(ValueError):
    """Guidance text holds a PII pattern or a listed sensitive value."""


def sensitive_hits(text: str, sensitive_values: Iterable[str] = ()) -> list[str]:
    """Kinds of sensitive content in ``text`` (empty = clean). Never echoes the value itself."""
    hits = [f"pattern {i}" for i, p in enumerate(_PII_PATTERNS) if p.search(text)]
    low = text.lower()
    if any(v and str(v).lower() in low for v in sensitive_values):
        hits.append("listed sensitive value")
    return hits


def assert_no_sensitive(text: str, sensitive_values: Iterable[str] = ()) -> None:
    """Raise ``SensitiveDataError`` when ``text`` holds PII or a listed sensitive value."""
    hits = sensitive_hits(text, sensitive_values)
    if hits:
        raise SensitiveDataError("routing guidance holds sensitive data (" + ", ".join(hits) + ")")


# --------------------------------------------------------------------------- mode


def subagents_mode(cfg: SdkConfig | dict[str, Any], capabilities: Any = None) -> dict[str, Any]:
    """``{mode, requested, source, warnings, requests}`` for ``subagents_mode`` (B32)."""
    resolved = resolve_modes(cfg, capabilities)
    f = resolved["features"]["subagents_mode"]
    warnings = [w for w in resolved["warnings"] if w.startswith("subagents_mode")]
    requests = [r for r in resolved["requests"] if r.get("feature") == "subagents_mode"]
    mode = f["mode"]
    if mode == "apply" and not ATTACH_PATH_VERIFIED:
        mode = "suggest"
        why = (
            "subagents_mode: apply requested but no API, serialized_space field or bundle path attaches "
            "subagents yet (B17 C21); using suggest"
        )
        warnings.append(why)
        requests.append(
            {
                "to": "owner",
                "feature": "subagents_mode",
                "change": f"attach the router subagents by hand from {PREVIEW_FILE} until an attach path is verified",
                "why": why,
                "priority": "normal",
            }
        )
    return {
        "mode": mode,
        "requested": f["requested"],
        "source": f["source"],
        "warnings": warnings,
        "requests": requests,
    }


# --------------------------------------------------------------------------- plans


@dataclass
class SubagentGuidance:
    """What the router tells the model about one subagent."""

    agent: str
    domain: str
    subdomain: str | None = None
    description: str = ""
    ask_about: list[str] = field(default_factory=list)
    dont_ask_about: list[str] = field(default_factory=list)
    prefer_for: list[str] = field(default_factory=list)

    def text(self) -> str:
        """One routing-instruction line."""
        parts = [f"{self.agent}:"]
        if self.description:
            parts.append(self.description.rstrip(".") + ".")
        if self.ask_about:
            parts.append("Ask it about " + ", ".join(self.ask_about) + ".")
        if self.dont_ask_about:
            parts.append("Don't ask it about " + ", ".join(self.dont_ask_about) + ".")
        if self.prefer_for:
            parts.append("Prefer it for " + ", ".join(self.prefer_for) + ".")
        return " ".join(parts)


@dataclass
class RouterPlan:
    """One router (parent) agent and its subagents."""

    name: str
    scope: str  # "domain" | "cross_domain"
    domain: str
    subagents: list[SubagentGuidance]
    anchor: MvRef | None = None
    description: str = ""
    mode: str = "suggest"
    levels: int = 2
    cross_domain_refs: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    requests: list[dict[str, Any]] = field(default_factory=list)

    @property
    def subagent_names(self) -> list[str]:
        return [s.agent for s in self.subagents]

    @property
    def file_name(self) -> str:
        return f"{self.name}{SPACE_FILE_SUFFIX}"

    def instructions(self) -> list[str]:
        """Routing instructions: the role, the no-join rule, one line per subagent."""
        scope = "the " + self.domain + " domain" if self.scope == "domain" else "these domains"
        lines = [
            f"You route questions about {scope} to the subagents below. Do not answer from your own "
            "data source; it is routing context only.",
            "A question that spans subagents gets one answer per subagent, combined in text. Never claim a "
            "data join across subagents: joins come from metric view relationships inside one subagent.",
        ]
        return lines + [s.text() for s in self.subagents]

    def space(self) -> dict[str, Any]:
        """Serialized space of the router (``geniespace.build_router_space``)."""
        if self.anchor is None:
            raise ValueError(
                f"{self.name}: a router needs one anchor metric view (the platform refuses an agent "
                "with no data sources, B17 C19)"
            )
        return build_router_space(
            self.name, anchor=self.anchor, routing_instructions=self.instructions(), description=self.description
        )


def _label(agent: AgentPlan) -> str:
    return (agent.subdomain or agent.domain).replace("_", " ")


def _clean(items: Iterable[str], sensitive_values: Sequence[str], warnings: list[str], where: str) -> list[str]:
    out: list[str] = []
    for item in items:
        text = str(item).strip()
        if not text or text in out:
            continue
        if sensitive_hits(text, sensitive_values):
            warnings.append(f"{where}: dropped one guidance item (sensitive data guard)")
            continue
        out.append(text)
    return out


def _guidance(
    agents: Sequence[AgentPlan],
    *,
    descriptions: Mapping[str, str],
    mv_details: Mapping[str, Mapping[str, Any]],
    page_terms: Mapping[str, Sequence[str]],
    relationships: Iterable[tuple[str, str]],
    sensitive_values: Sequence[str],
    warnings: list[str],
) -> list[SubagentGuidance]:
    owner_of = {mv.name: a.name for a in agents for mv in a.metric_views}
    out: list[SubagentGuidance] = []
    for a in agents:
        terms: list[str] = [_label(a)]
        for mv in a.metric_views:
            terms.append(mv.name)
            detail = mv_details.get(mv.name) or {}
            terms += [str(x) for x in detail.get("measures") or []]
            terms += [str(x) for x in detail.get("synonyms") or []]
        terms += [str(x) for x in page_terms.get(a.subdomain or a.domain) or page_terms.get(a.name) or []]
        desc = descriptions.get(a.name) or descriptions.get(a.subdomain or "") or ""
        desc_items = _clean([desc], sensitive_values, warnings, a.name)
        out.append(
            SubagentGuidance(
                agent=a.name,
                domain=a.domain,
                subdomain=a.subdomain,
                description=desc_items[0] if desc_items else "",
                ask_about=_clean(terms, sensitive_values, warnings, a.name),
                dont_ask_about=sorted({_label(b) for b in agents if b is not a and _label(b) != _label(a)}),
            )
        )
    # Overlap rule: a term several subagents claim goes to the one listed first that holds it in
    # a metric view name, else the first one (stable, documented in the preview).
    counts = Counter(t.lower() for g in out for t in set(g.ask_about))
    by_name = {g.agent: g for g in out}
    for term in sorted(t for t, n in counts.items() if n > 1):
        holders = [g for g in out if term in (t.lower() for t in g.ask_about)]
        mv_holders = [g for g in holders if any(term in mv.name.lower() for mv in _plan(agents, g.agent).metric_views)]
        (mv_holders or holders)[0].prefer_for.append(f"questions about {term}")
    for left, right in relationships:
        lo, ro = owner_of.get(left), owner_of.get(right)
        if lo and lo == ro:
            by_name[lo].prefer_for.append(f"questions that join {left} with {right}")
        elif lo and ro:
            warnings.append(
                f"relationship {left} -> {right} spans {lo} and {ro}: no subagent can join them; "
                "the router answers each side separately (D13)"
            )
    return out


def _plan(agents: Sequence[AgentPlan], name: str) -> AgentPlan:
    return next(a for a in agents if a.name == name)


def check_router(
    name: str,
    subagents: Sequence[str],
    *,
    chains: Mapping[str, Sequence[str]] | None = None,
    dashboard_agents: Iterable[str] = (),
) -> list[str]:
    """Problems with one router (empty = fine).

    ``chains`` maps a subagent to the agents below it on its deepest path (a domain router
    lists its subdomain agent), so the router has ``2 + len(chain)`` levels.
    """
    chains = chains or {}
    errors: list[str] = []
    if len(subagents) > MAX_SUBAGENTS_PER_PARENT:
        errors.append(f"{name}: {len(subagents)} subagents; a parent holds at most {MAX_SUBAGENTS_PER_PARENT}")
    for dup in sorted(k for k, n in Counter(subagents).items() if n > 1):
        errors.append(f"{name}: subagent {dup} listed twice")
    dash = set(dashboard_agents)
    for sub in subagents:
        if sub in dash:
            errors.append(f"{name}: {sub} was created from an AI/BI dashboard and cannot be a subagent")
        chain = [name, sub, *chains.get(sub, ())]
        if len(chain) > MAX_NESTING_LEVELS:
            errors.append(f"{name}: {' -> '.join(chain)} has {len(chain)} levels; at most {MAX_NESTING_LEVELS}")
        repeated = sorted(k for k, n in Counter(chain).items() if n > 1)
        if repeated:
            errors.append(f"{name}: agent {', '.join(repeated)} repeats in the chain {' -> '.join(chain)}")
    return errors


def plan_routers(
    cfg: SdkConfig | dict[str, Any],
    agents: Sequence[AgentPlan],
    *,
    capabilities: Any = None,
    descriptions: Mapping[str, str] | None = None,
    mv_details: Mapping[str, Mapping[str, Any]] | None = None,
    page_terms: Mapping[str, Sequence[str]] | None = None,
    relationships: Iterable[tuple[str, str]] = (),
    sensitive_values: Sequence[str] = (),
    dashboard_agents: Iterable[str] = (),
) -> list[RouterPlan]:
    """One domain router per domain with more than one agent (``[]`` when the mode is ``off``).

    Guidance per subagent comes from its subdomain, metric view names, measures and
    synonyms (``mv_details[mv] = {"measures": [...], "synonyms": [...]}``), Pages terms
    (``page_terms[subdomain]``) and ``descriptions[agent or subdomain]``; "don't ask it
    about" lines name the siblings; overlaps get one preferred subagent. Raises
    ``ValueError`` when a router breaks a platform limit (``check_router``).
    """
    info = subagents_mode(cfg, capabilities)
    if info["mode"] == "off":
        return []
    raw = cfg.to_dict() if isinstance(cfg, SdkConfig) else dict(cfg)
    descriptions = descriptions or {}
    rels = list(relationships)
    by_domain: dict[str, list[AgentPlan]] = {}
    for a in agents:
        by_domain.setdefault(a.domain, []).append(a)
    plans: list[RouterPlan] = []
    for domain in sorted(by_domain):
        group = sorted(by_domain[domain], key=lambda a: a.name)
        if len(group) < 2:
            continue
        name = router_agent_name(domain)
        errors = check_router(name, [a.name for a in group], dashboard_agents=dashboard_agents)
        if errors:
            raise ValueError("; ".join(errors))
        warnings = list(info["warnings"])
        guidance = _guidance(
            group,
            descriptions=descriptions,
            mv_details=mv_details or {},
            page_terms=page_terms or {},
            relationships=rels,
            sensitive_values=sensitive_values,
            warnings=warnings,
        )
        desc = _clean(
            [descriptions.get(domain) or str(raw.get("domain_context") or "")], sensitive_values, warnings, name
        )
        plans.append(
            RouterPlan(
                name=name,
                scope="domain",
                domain=domain,
                subagents=guidance,
                anchor=group[0].metric_views[0] if group[0].metric_views else None,
                description=desc[0] if desc else "",
                mode=info["mode"],
                levels=2,
                warnings=warnings,
                requests=list(info["requests"]) + [_attach_request(name)],
            )
        )
    return plans


def _attach_request(name: str) -> dict[str, Any]:
    return {
        "to": "owner",
        "feature": "subagents_mode",
        "change": f"attach the subagents of {name} in the Genie UI following {PREVIEW_FILE}",
        "why": "sub-agents cannot be attached through the API or a bundle yet (B17 C21)",
        "priority": "normal",
    }


# --------------------------------------------------------------------------- cross-domain (D16)


@dataclass(frozen=True)
class AgentRef:
    """A logical reference to an agent in another domain's agents bundle."""

    domain: str
    agents_bundle: str
    agent_key: str

    @property
    def key(self) -> str:
        return f"{self.domain}.{self.agent_key}"


def cross_domain_refs(cfg: SdkConfig | dict[str, Any]) -> list[AgentRef]:
    """``cross_domain_agents`` of a config as ``AgentRef`` (logical references only)."""
    raw = cfg.to_dict() if isinstance(cfg, SdkConfig) else dict(cfg)
    out: list[AgentRef] = []
    for item in raw.get("cross_domain_agents") or []:
        if isinstance(item, dict) and item.get("domain") and item.get("agents_bundle") and item.get("agent_key"):
            out.append(AgentRef(str(item["domain"]), str(item["agents_bundle"]), str(item["agent_key"])))
    return out


def plan_cross_domain_router(
    cfg: SdkConfig | dict[str, Any],
    *,
    anchor: MvRef | None = None,
    capabilities: Any = None,
    descriptions: Mapping[str, str] | None = None,
    chains: Mapping[str, Sequence[str]] | None = None,
    dashboard_agents: Iterable[str] = (),
    sensitive_values: Sequence[str] = (),
) -> RouterPlan | None:
    """The project-level router over ``cross_domain_agents`` (``None`` when off or empty).

    Subagents are named ``<domain>.<agent_key>``. A ref to a domain router
    (``*_router_agent``) counts one level below it unless ``chains`` says more. ``anchor``
    is one metric view of this project (the router needs one data source, B17 C19).
    """
    info = subagents_mode(cfg, capabilities)
    refs = cross_domain_refs(cfg)
    if info["mode"] == "off" or not refs:
        return None
    descriptions = descriptions or {}
    keys = [r.key for r in refs]
    deep = dict(chains or {})
    for r in refs:
        if r.key not in deep and r.agent_key.endswith(ROUTER_AGENT_SUFFIX):
            deep[r.key] = [f"{r.domain}.<subdomain agent>"]
    dash = {d for d in dashboard_agents} | {r.key for r in refs if r.agent_key in set(dashboard_agents)}
    errors = check_router(CROSS_DOMAIN_ROUTER_KEY, keys, chains=deep, dashboard_agents=dash)
    if errors:
        raise ValueError("; ".join(errors))
    warnings = list(info["warnings"])
    labels = {r.key: r.domain.replace("_", " ") for r in refs}
    guidance = []
    for r in refs:
        desc = _clean([descriptions.get(r.key) or descriptions.get(r.domain) or ""], sensitive_values, warnings, r.key)
        guidance.append(
            SubagentGuidance(
                agent=r.key,
                domain=r.domain,
                description=desc[0] if desc else "",
                ask_about=[labels[r.key]],
                dont_ask_about=sorted({v for k, v in labels.items() if k != r.key and v != labels[r.key]}),
            )
        )
    levels = max(2 + len(deep.get(k, ())) for k in keys)
    return RouterPlan(
        name=CROSS_DOMAIN_ROUTER_KEY,
        scope="cross_domain",
        domain="cross_domain",
        subagents=guidance,
        anchor=anchor,
        mode=info["mode"],
        levels=levels,
        cross_domain_refs=keys,
        warnings=warnings,
        requests=list(info["requests"]) + [_attach_request(CROSS_DOMAIN_ROUTER_KEY)],
    )


def _summary_id(summary: Any, agent_key: str) -> str:
    if isinstance(summary, str):
        try:
            summary = json.loads(summary)
        except ValueError:
            return ""
    if not isinstance(summary, dict):
        return ""
    spaces = (summary.get("resources") or {}).get("genie_spaces") or {}
    spec = spaces.get(agent_key) if isinstance(spaces, dict) else None
    if not isinstance(spec, dict):
        return ""
    return str(spec.get("id") or spec.get("space_id") or "")


def _override(overrides: Mapping[str, Any], ref: AgentRef) -> str:
    flat = overrides.get(ref.key)
    if isinstance(flat, str) and flat:
        return flat
    nested = overrides.get(ref.domain)
    if isinstance(nested, Mapping) and isinstance(nested.get(ref.agent_key), str):
        return str(nested[ref.agent_key])
    return ""


def resolve_cross_domain(
    cfg: SdkConfig | dict[str, Any],
    target: str,
    summary_json: Mapping[str, Any],
    *,
    overrides: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Resolve cross-domain agent ids for one target (D16). Never raises on a missing domain.

    ``summary_json`` maps an ``agents_bundle`` path to that bundle's ``bundle summary -t
    <target> -o json`` output (dict or JSON text; ``None`` / absent = not deployed there).
    ``overrides`` is the ``cross_domain_agent_ids`` complex variable, keyed
    ``<domain>.<agent_key>`` or ``{domain: {agent_key: id}}``; it wins over the summary.
    Returns ``{target, ids: {ref: id}, skipped: [ref], warnings, requests}``.
    """
    if not _TARGET_RE.match(target or ""):
        raise ValueError(f"target: {target!r} is not a bundle target name")
    overrides = overrides or {}
    out: dict[str, Any] = {"target": target, "ids": {}, "skipped": [], "warnings": [], "requests": []}
    for ref in cross_domain_refs(cfg):
        space_id = _override(overrides, ref) or _summary_id(summary_json.get(ref.agents_bundle), ref.agent_key)
        if space_id:
            out["ids"][ref.key] = space_id
            continue
        warning = (
            f"cross_domain_agents: {ref.key} has no deployed agent in target {target} "
            f"({ref.agents_bundle}); skipped from the cross-domain router"
        )
        out["skipped"].append(ref.key)
        out["warnings"].append(warning)
        out["requests"].append(
            {
                "to": "owner",
                "feature": "subagents_mode",
                "change": f"deploy {ref.agents_bundle} to {target} (or set cross_domain_agent_ids for "
                f"{ref.key}), then re-run the cross-domain router plan",
                "why": warning,
                "priority": "normal",
            }
        )
    return out


def write_cross_domain_ids(resolution: Mapping[str, Any], agents_bundle_dir: str | Path) -> Path:
    """Write ``<agents bundle>/.rendered/cross_domain_agents.<target>.json`` (gitignored)."""
    target = str(resolution.get("target") or "")
    if not _TARGET_RE.match(target):
        raise ValueError(f"target: {target!r} is not a bundle target name")
    path = Path(agents_bundle_dir) / ".rendered" / f"cross_domain_agents.{target}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"target": target, "ids": dict(resolution.get("ids") or {}), "skipped": resolution.get("skipped") or []}
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


# --------------------------------------------------------------------------- bundle entries, grants


def router_resource_entry(plan: RouterPlan, title: str | None = None) -> dict[str, Any]:
    """The ``genie_spaces`` entry of a router in ``resources/genie_agents.yml``.

    Same shape as every other agent: the shared ``${var.agent_permissions}`` gives the
    parent's principals the same level (CAN VIEW or more) on every same-bundle subagent.
    """
    label = plan.domain.replace("_", " ").title()
    return {
        plan.name: {
            "title": title or (f"{label} Router" if plan.scope == "domain" else "Cross-domain Router"),
            "description": f"Routes questions to {len(plan.subagents)} subagents; attach them per {PREVIEW_FILE}.",
            "warehouse_id": "${var.warehouse_id}",
            "parent_path": "${var.genie_parent_path}",
            "file_path": f"../.rendered/{plan.file_name}",
            "permissions": "${var.agent_permissions}",
        }
    }


def _principal(entry: Mapping[str, Any]) -> tuple[str, str] | None:
    for k in _PRINCIPAL_KEYS:
        if entry.get(k):
            return k, str(entry[k])
    return None


def _permissions(spec: Mapping[str, Any], variables: Mapping[str, Any]) -> list[dict[str, Any]] | str:
    perms = spec.get("permissions")
    if isinstance(perms, str):
        m = _VAR_RE.match(perms)
        if m and m.group(1) in variables:
            value = variables[m.group(1)]
            return list(value) if isinstance(value, list) else []
        return perms
    return list(perms) if isinstance(perms, list) else []


def check_subagent_grants(
    genie_spaces: Mapping[str, Any],
    parent: str,
    subagents: Iterable[str],
    variables: Mapping[str, Any] | None = None,
) -> list[str]:
    """Problems with the CAN VIEW rule: every principal on ``parent`` holds at least CAN VIEW
    on each same-bundle subagent (empty = fine). Two entries that share one unresolved
    ``${var.*}`` reference pass: the same variable grants the same principals.
    """
    variables = variables or {}
    if parent not in genie_spaces:
        return [f"{parent}: no genie_spaces entry"]
    p_perms = _permissions(genie_spaces[parent], variables)
    errors: list[str] = []
    for sub in subagents:
        if sub not in genie_spaces:
            errors.append(f"{sub}: no genie_spaces entry in this bundle (cross-domain grants are an owner request)")
            continue
        s_perms = _permissions(genie_spaces[sub], variables)
        if isinstance(p_perms, str) or isinstance(s_perms, str):
            if p_perms != s_perms:
                errors.append(f"{sub}: permissions {s_perms!r} differ from {parent}'s {p_perms!r}")
            continue
        held = {
            pr: str(e.get("level", "")) for e in s_perms if isinstance(e, Mapping) and (pr := _principal(e)) is not None
        }
        for e in p_perms:
            pr = _principal(e) if isinstance(e, Mapping) else None
            if pr and held.get(pr) not in VIEW_LEVELS:
                errors.append(f"{sub}: {pr[0]} {pr[1]} is on {parent} but lacks CAN_VIEW on the subagent")
    return errors


# --------------------------------------------------------------------------- files


def write_router_files(plans: Sequence[RouterPlan], agents_dir: str | Path) -> list[str]:
    """Write ``<agents_dir>/<router>.geniespace.json`` for each plan; raise on an invalid space."""
    root = Path(agents_dir)
    root.mkdir(parents=True, exist_ok=True)
    written = []
    for plan in plans:
        doc = plan.space()
        problems = validate_space(doc)
        if problems:
            raise ValueError(f"{plan.name}: " + "; ".join(problems))
        path = root / plan.file_name
        path.write_text(space_to_json(doc), encoding="utf-8")
        written.append(str(path))
    return written


def render_subagents_preview(
    plans: Sequence[RouterPlan],
    mode_info: Mapping[str, Any],
    *,
    cross_domain: Mapping[str, Any] | None = None,
) -> str:
    """Markdown for ``docs/previews/subagents.md``."""
    mode = mode_info.get("mode", "suggest")
    lines = [
        "# Genie sub-agent routers",
        "",
        f"`subagents_mode`: **{mode}** (requested {mode_info.get('requested', mode)}, source "
        f"{mode_info.get('source', 'default')}). Sub-agents are a preview with no API or bundle attach "
        "path (B17 C21): routers deploy as ordinary agents and the subagents are attached by hand below. "
        "Subdomain agents keep their `related_agents` pointers (D12); routers only route (D13).",
        "",
    ]
    if not plans:
        lines += ["No router: every domain has a single agent.", ""]
    for plan in plans:
        lines += [
            f"## {plan.name}",
            "",
            f"* File: `ontology-genie-agents/agents/{plan.file_name}` (anchor data source: "
            f"`{plan.anchor.name if plan.anchor else 'none - pass one'}`, needed at create time, B17 C19)",
            f"* Levels including this router: {plan.levels} (at most {MAX_NESTING_LEVELS}); "
            f"subagents: {len(plan.subagents)} (at most {MAX_SUBAGENTS_PER_PARENT})",
            "",
            "| Subagent | Guidance to paste |",
            "|---|---|",
        ]
        lines += [f"| `{s.agent}` | {s.text().replace('|', '/')} |" for s in plan.subagents]
        lines += [""] + [f"* Warning: {w}" for w in plan.warnings]
        lines.append("")
    if cross_domain:
        lines += [f"## Cross-domain ids (target {cross_domain.get('target', '')})", ""]
        lines += [f"* `{k}` resolved" for k in sorted(cross_domain.get("ids") or {})]
        lines += [f"* `{k}` skipped: not deployed in this target" for k in cross_domain.get("skipped") or []]
        lines.append("")
    lines += [
        "## Manual attach checklist",
        "",
        "1. A workspace admin turns on the Genie sub-agents preview.",
        "2. Deploy the agents bundle (`bundle deploy -t <target>`); the routers deploy with their anchor data source.",
        "3. Permissions: the person attaching holds CAN EDIT on the router and CAN VIEW on every subagent; "
        "every principal on the router holds CAN VIEW (or more) on every subagent. Same-bundle agents share "
        "`${var.agent_permissions}`, so this holds; cross-domain subagents need the same grant in their own "
        "bundle (owner request).",
        "4. Open each router in Genie, add each subagent listed above (same workspace only) and paste its guidance.",
        "5. Ask one question per subagent in the router and check it routes as described.",
        "6. After any redeploy that changes a router file, re-check the attached subagents and repeat step 4 "
        "where they were dropped (C22).",
        "",
        "## Owner request",
        "",
    ]
    requests = [r for p in plans for r in p.requests] + list((cross_domain or {}).get("requests") or [])
    seen: list[str] = []
    for r in requests:
        if r.get("change") not in seen:
            seen.append(str(r.get("change")))
    lines += [f"* {c} (normal priority)" for c in seen] or ["* none"]
    return "\n".join(lines).rstrip() + "\n"


def write_subagents_preview(
    plans: Sequence[RouterPlan],
    mode_info: Mapping[str, Any],
    project_dir: str | Path,
    *,
    cross_domain: Mapping[str, Any] | None = None,
) -> str | None:
    """Write ``docs/previews/subagents.md`` (``None`` and no file when the mode is ``off``)."""
    if mode_info.get("mode") == "off":
        return None
    text = render_subagents_preview(plans, mode_info, cross_domain=cross_domain)
    path = Path(project_dir) / PREVIEW_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return str(path)
