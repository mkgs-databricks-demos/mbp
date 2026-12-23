"""Least-privilege Unity Catalog grants that let an external monitor read the monitor skill.

Pure helpers (no SDK calls) for the setup notebook's "Grant monitor read access" cell.

UC Skills use the volume privileges (docs: AI Gateway > Govern skills). Reading one skill needs:

* USE CATALOG on the catalog and USE SCHEMA on the schema (traversal only), and
* READ VOLUME on that one skill (read its metadata and download SKILL.md).

READ VOLUME is granted on the skill, never on the schema: a schema grant would also cover
every other skill and volume in it. The runner and integrator skills are not shared: the
monitor reads the build's files and job runs, not the session prompts.

Job grants (2026-12-22): setup grants them too, with the Permissions API, instead of the job YAML
(a YAML entry with an empty `monitor_principal` made `bundle validate --strict` fail with CLI
v1.33.0). `monitor_job_plan` lists them: `monitor_job_level` on the build and setup jobs, CAN_VIEW
on the session jobs. `job_level_held` reads a job ACL and `job_grant_body` / `job_grant_command`
add one entry (PATCH keeps the others). Like the UC and Git folder grants they are additive.
`monitor_var_problems` still checks the variables before a deploy.

The monitor also needs to read the build Git folder (manifest, plans, `.build-status/`), backlog
item 33: `git_folder_of` finds the Git folder that holds `build_root`, `repo_read_held` reads its
ACL and `repo_grant_body` / `repo_grant_command` add CAN_READ (Permissions API object type
`repos`; PATCH adds one entry and keeps the others).

`monitor_principal` can be a service principal (application ID), a user (user name) or a group
(display name), owner decision 2026-12-23. `principal_kind` tells them apart; the ACL field the
Permissions API uses for each is `acl_principal_key`, and `principal_groups_query` says how setup
looks up the principal's groups (a group's own entry counts directly; nested groups are not
followed, so setup adds a direct entry, which is harmless). The Grants API takes all three as
`principal` unchanged.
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


def principal_kind(principal: str) -> str:
    """"service_principal" (application ID, a UUID), "user" (has '@') or "group" (anything else)."""
    p = (principal or "").strip()
    if "@" in p:
        return "user"
    parts = p.split("-")
    if [len(x) for x in parts] == [8, 4, 4, 4, 12] and all(c in "0123456789abcdefABCDEF" for c in "".join(parts)):
        return "service_principal"
    return "group"


def acl_principal_key(principal: str) -> str:
    """Permissions API ACL field for `principal`: service_principal_name, user_name or group_name."""
    return {"service_principal": "service_principal_name", "user": "user_name"}.get(
        principal_kind(principal), "group_name")


def principal_groups_query(principal: str):
    """("service_principals" | "users", SCIM filter) to list the principal's groups, or None for a
    group (its own ACL entry is matched directly)."""
    kind = principal_kind(principal)
    if kind == "service_principal":
        return "service_principals", f'applicationId eq "{principal}"'
    if kind == "user":
        return "users", f'userName eq "{principal}"'
    return None


def acl_entry_matches(entry: dict, principal: str, groups=()) -> bool:
    """True when a Permissions API ACL entry is the principal's own (by its ACL field) or one of
    `groups` (group display names the principal belongs to)."""
    if entry.get(acl_principal_key(principal)) == principal:
        return True
    group = entry.get("group_name")
    return bool(group and group in set(groups or ()))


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
    (service principal application id, user name or group name) and for groups in `principal_groups` count,
    and so do inherited entries (`inherited: true`, from a parent directory).
    """
    best = ""
    for entry in (acl or {}).get("access_control_list") or []:
        if not acl_entry_matches(entry, principal, principal_groups):
            continue
        for perm in entry.get("all_permissions") or []:
            level = perm.get("permission_level")
            if level in REPO_READ_LEVELS and REPO_READ_LEVELS.index(level) > (
                    REPO_READ_LEVELS.index(best) if best else -1):
                best = level
    return best


def repo_grant_body(principal: str) -> dict:
    """PATCH body that adds CAN_READ for the monitor principal (other entries stay)."""
    return {"access_control_list": [{acl_principal_key(principal): principal, "permission_level": "CAN_READ"}]}


def repo_grant_command(repo_id: str, principal: str) -> str:
    """Databricks CLI command a Git folder manager can run by hand (`permissions update` = PATCH)."""
    return f"databricks permissions update repos {repo_id} --json '{json.dumps(repo_grant_body(principal))}'"


# --- Job grants (setup, replacing the job YAML permissions blocks) ---

# Job permission levels, lowest first. A held level at or above the wanted one counts.
JOB_LEVELS = ("CAN_VIEW", "CAN_MANAGE_RUN", "CAN_MANAGE", "IS_OWNER")


def monitor_job_plan(job_ids: dict, level: str) -> list[tuple[str, str, str]]:
    """(role, job_id, level) grants for the monitor, skipping empty ids.

    `job_ids` maps role to id: `build` and `setup` get `level` (CAN_VIEW reports, CAN_MANAGE_RUN
    repairs and lets a level 4 monitor re-run setup); `session` and `session_only` get CAN_VIEW
    (conversation ids and failures are one hop below the build run).
    """
    if level not in MONITOR_JOB_LEVELS:
        raise ValueError(f"monitor_job_level {level!r} must be one of {', '.join(MONITOR_JOB_LEVELS)}")
    plan = []
    for role, wanted in (("build", level), ("setup", level), ("session", "CAN_VIEW"), ("session_only", "CAN_VIEW")):
        jid = str((job_ids or {}).get(role) or "").strip()
        if jid:
            plan.append((role, jid, wanted))
    return plan


def job_level_held(acl: dict, principal: str, principal_groups=()) -> str:
    """The highest job level `principal` holds on a job ACL (`GET /api/2.0/permissions/jobs/<id>`),
    or "". Direct entries, entries for groups in `principal_groups` and inherited ones count."""
    best = -1
    for entry in (acl or {}).get("access_control_list") or []:
        if not acl_entry_matches(entry, principal, principal_groups):
            continue
        for perm in entry.get("all_permissions") or []:
            lvl = perm.get("permission_level")
            if lvl in JOB_LEVELS:
                best = max(best, JOB_LEVELS.index(lvl))
    return JOB_LEVELS[best] if best >= 0 else ""


def job_level_covers(held: str, wanted: str) -> bool:
    return bool(held) and JOB_LEVELS.index(held) >= JOB_LEVELS.index(wanted)


def job_grant_body(principal: str, level: str) -> dict:
    """PATCH body that adds one entry for the monitor principal (other entries stay)."""
    return {"access_control_list": [{acl_principal_key(principal): principal, "permission_level": level}]}


def job_grant_command(job_id: str, principal: str, level: str) -> str:
    """Databricks CLI command a job manager can run by hand (`permissions update` = PATCH)."""
    return f"databricks permissions update jobs {job_id} --json '{json.dumps(job_grant_body(principal, level))}'"
