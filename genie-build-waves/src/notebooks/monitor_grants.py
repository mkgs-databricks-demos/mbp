"""Least-privilege Unity Catalog grants that let an external monitor read the monitor skill.

Pure helpers (no SDK calls) for the setup notebook's "Grant monitor read access" cell.

UC Skills use the volume privileges (docs: AI Gateway > Govern skills). Reading one skill needs:

* USE CATALOG on the catalog and USE SCHEMA on the schema (traversal only), and
* READ VOLUME on that one skill (read its metadata and download SKILL.md).

READ VOLUME is granted on the skill, never on the schema: a schema grant would also cover
every other skill and volume in it. The runner and integrator skills are not shared: the
monitor reads the build's files and job runs, not the session prompts.

The build job grant is not here: `build_waves.job.yml` declares it (`monitor_principal` at
`monitor_job_level`), and `monitor_var_problems` checks those variables before a deploy.

The monitor also needs to read the build Git folder (manifest, plans, `.build-status/`), backlog
item 33: `git_folder_of` finds the Git folder that holds `build_root`, `repo_read_held` reads its
ACL and `repo_grant_body` / `repo_grant_command` add CAN_READ (Permissions API object type
`repos`; PATCH adds one entry and keeps the others).
"""

import json

# Privilege names as the Grants API spells them.
USE_CATALOG = "USE_CATALOG"
USE_SCHEMA = "USE_SCHEMA"
READ_VOLUME = "READ_VOLUME"
ALL_PRIVILEGES = "ALL_PRIVILEGES"

# Build job levels a monitor may get: report (level 1) or repair (levels 2-3). Never CAN_MANAGE
# or IS_OWNER: setup, deploys and permission changes stay with the instance owner.
MONITOR_JOB_LEVELS = ("CAN_VIEW", "CAN_MANAGE_RUN")


def monitor_grant_plan(catalog: str, schema: str, skill_id: str) -> list[tuple[str, str, str]]:
    """(securable_type, full_name, privilege) the monitor principal needs, outermost first."""
    schema_fqn = f"{catalog}.{schema}"
    return [
        ("catalog", catalog, USE_CATALOG),
        ("schema", schema_fqn, USE_SCHEMA),
        ("skill", f"{schema_fqn}.{skill_id}", READ_VOLUME),
    ]


def held_privileges(assignments) -> set[str]:
    """Privileges a principal holds on one securable, from a get_effective response.

    `assignments` is `privilege_assignments` as dicts or SDK objects: every entry counts,
    because effective permissions list grants held through groups and parents too.
    """
    held = set()
    for a in assignments or []:
        privs = a.get("privileges") if isinstance(a, dict) else getattr(a, "privileges", None)
        for p in privs or []:
            value = p.get("privilege") if isinstance(p, dict) else getattr(p, "privilege", p)
            value = getattr(value, "value", value)
            if value:
                held.add(str(value))
    return held


def has_privilege(held: set[str], privilege: str) -> bool:
    """ALL PRIVILEGES covers every privilege that applies to the securable."""
    return privilege in held or ALL_PRIVILEGES in held


def missing_grants(plan, held_by_securable: dict) -> list[tuple[str, str, str]]:
    """Plan entries the principal does not hold yet. `held_by_securable` maps
    (securable_type, full_name) to the held privilege set; a missing key counts as nothing held."""
    return [g for g in plan if not has_privilege(held_by_securable.get(g[:2], set()), g[2])]


def principal_problem(principal: str) -> str:
    """Why `principal` cannot be used, or "". Accepts a service principal application ID,
    a user name or a group name; rejects values that look like unresolved placeholders."""
    p = (principal or "").strip()
    if not p:
        return "monitor_principal is empty"
    if p != principal:
        return "monitor_principal has leading or trailing whitespace"
    if any(ch in p for ch in "{}<>`'\""):
        return f"monitor_principal {p!r} looks like a placeholder or contains quotes"
    return ""


def monitor_var_problems(variables: dict) -> list[str]:
    """Problems with the monitor bundle variables in a vars file (deploy_instance.py)."""
    variables = variables or {}
    problems = []
    principal = variables.get("monitor_principal") or ""
    level = variables.get("monitor_job_level", "CAN_VIEW")
    if principal and principal_problem(principal):
        problems.append(principal_problem(principal))
    if "@" in principal:
        problems.append("monitor_principal must be a service principal application ID, not a user name")
    if level not in MONITOR_JOB_LEVELS:
        problems.append(f"monitor_job_level {level!r} must be one of {', '.join(MONITOR_JOB_LEVELS)}")
    return problems


def grant_command(securable_type: str, full_name: str, privilege: str, principal: str) -> str:
    """Databricks CLI command an owner (or MANAGE holder) of the securable can run by hand."""
    body = json.dumps({"changes": [{"principal": principal, "add": [privilege]}]})
    return f"databricks grants update {securable_type} {full_name} --json '{body}'"


# --- Build Git folder read access (backlog item 33) ---

# Git folder permission levels that include reading its files.
REPO_READ_LEVELS = ("CAN_READ", "CAN_RUN", "CAN_EDIT", "CAN_MANAGE")


def workspace_api_path(path: str) -> str:
    """Workspace API path for a FUSE path: drop a leading /Workspace and any trailing slash."""
    p = (path or "").rstrip("/")
    if p == "/Workspace" or p.startswith("/Workspace/"):
        p = p[len("/Workspace"):]
    return p


def git_folder_of(path: str, get_status):
    """(path, object_id) of the Git folder that contains `path` (or is it), else None.

    `get_status(p)` returns the `workspace get-status` body as a dict, or None when `p` does not
    exist or cannot be read. A Git folder root reports `object_type: DIRECTORY` with
    `directory_info.is_git_folder: true` (checked 2026-12-22); `object_type: REPO` is accepted too.
    Its `object_id` is the id the Permissions API takes for `repos/<id>`.
    """
    p = workspace_api_path(path)
    while p and p != "/":
        st = get_status(p) or {}
        if (st.get("directory_info") or {}).get("is_git_folder") or st.get("object_type") == "REPO":
            return p, str(st.get("object_id"))
        p = p.rsplit("/", 1)[0]
    return None


def repo_read_held(acl: dict, principal: str, principal_groups=()) -> str:
    """The read-or-higher level `principal` holds on a Git folder ACL, or "".

    `acl` is the `GET /api/2.0/permissions/repos/<id>` body. Entries for the principal itself
    (service principal application id or user name) and for groups in `principal_groups` count,
    and so do inherited entries (`inherited: true`, from a parent directory).
    """
    groups = set(principal_groups or ())
    best = ""
    for entry in (acl or {}).get("access_control_list") or []:
        who = entry.get("service_principal_name") or entry.get("user_name")
        group = entry.get("group_name")
        if who != principal and not (group and group in groups):
            continue
        for perm in entry.get("all_permissions") or []:
            level = perm.get("permission_level")
            if level in REPO_READ_LEVELS and REPO_READ_LEVELS.index(level) > (
                    REPO_READ_LEVELS.index(best) if best else -1):
                best = level
    return best


def repo_grant_body(principal: str) -> dict:
    """PATCH body that adds CAN_READ for the monitor service principal (other entries stay)."""
    return {"access_control_list": [{"service_principal_name": principal, "permission_level": "CAN_READ"}]}


def repo_grant_command(repo_id: str, principal: str) -> str:
    """Databricks CLI command a Git folder manager can run by hand (`permissions update` = PATCH)."""
    return f"databricks permissions update repos {repo_id} --json '{json.dumps(repo_grant_body(principal))}'"
