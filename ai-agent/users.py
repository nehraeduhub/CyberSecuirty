"""Portal user accounts, roles and privileges.

Accounts live in data/users/users.json (passwords as salted PBKDF2 hashes, never in clear).
The first account is the existing single login from config.json (username / password_hash), moved here
automatically and made admin. Only an admin can create users, change roles or privileges, edit branding,
change settings and see the documents uploaded to the Case Builder.
"""
import json
import re
import threading
import time
from pathlib import Path

import config_store

# privilege -> what it allows (shown on the Users page)
PRIVILEGES = {
    "view": "See dashboards, alerts, cases, reports and the library",
    "analyse": "Upload and analyse logs, run hunts, build and edit cases, ask the AI",
    "library": "Add and remove documents in the Knowledge Library (policies, CERT-In advisories, reports)",
    "monitor": "Add, edit and remove machines in Systems Monitor, run network scans",
    "remote": "Open RDP / SSH to monitored machines",
    "vapt": "Run vulnerability assessments and penetration tests of targets you are authorised to test, audit device configurations",
    "download": "Download files (reports, exports) - only when downloads are allowed in Settings",
    "evidence": "Open the original documents uploaded to the Case Builder",
    "admin": "Users and privileges, branding, settings, knowledge packs - full control",
}
ROLES = {
    "admin": list(PRIVILEGES),
    "analyst": ["view", "analyse", "library", "monitor", "remote", "vapt"],
    "viewer": ["view"],
}
ROLE_LABEL = {"admin": "Administrator", "analyst": "SOC analyst", "viewer": "Viewer (read-only)"}
ADMIN_ONLY = {"admin", "evidence"}           # never granted outside the admin role
NAME_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._@-]{1,47}$")
MIN_PASSWORD = 10

_lock = threading.RLock()


def path():
    return config_store.DATA_DIR / "users" / "users.json"


def _load():
    p = path()
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in (data.get("users") or {}).items() if isinstance(v, dict)}


def _save(users):
    p = path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps({"users": users}, indent=2), encoding="utf-8")
    try:
        tmp.chmod(0o600)
    except OSError:
        pass
    tmp.replace(p)


def enabled():
    """Multi-user mode: at least one account exists."""
    with _lock:
        return bool(_load())


def migrate(cfg):
    """Move the single config.json login into the user store as the first admin (once)."""
    with _lock:
        users = _load()
        if users or not cfg.get("password_hash") or not cfg.get("username"):
            return False
        users[cfg["username"]] = {"name": cfg["username"], "role": "admin", "extra": [], "password_hash": cfg["password_hash"],
                                  "disabled": False, "created": config_store.now_iso(), "epoch": ""}
        _save(users)
        return True


def get(name):
    with _lock:
        u = _load().get(str(name or ""))
        return dict(u, username=name) if u else None


def privileges(user):
    """Set of privileges for a user record (or the special 'local' / 'token-user' owner accounts)."""
    if user in ("local", "token-user"):
        return set(PRIVILEGES)
    if isinstance(user, str) and user and not enabled():
        return set(PRIVILEGES)      # single-login mode (no user accounts yet): the one signed-in owner is the admin
    u = user if isinstance(user, dict) else get(user)
    if not u or u.get("disabled"):
        return set()
    p = set(ROLES.get(u.get("role"), ["view"]))
    if u.get("role") != "admin":
        p |= {x for x in u.get("extra") or [] if x in PRIVILEGES and x not in ADMIN_ONLY}
        p -= set(u.get("removed") or [])
    p.add("view") if p else None
    return p


def public(name, u):
    return {"username": name, "name": u.get("name") or name, "role": u.get("role"), "role_label": ROLE_LABEL.get(u.get("role"), ""),
            "extra": u.get("extra") or [], "removed": u.get("removed") or [], "disabled": bool(u.get("disabled")),
            "created": u.get("created"), "last_login": u.get("last_login"), "privileges": sorted(privileges(dict(u)))}


def list_users():
    with _lock:
        return [public(n, u) for n, u in sorted(_load().items())]


def _clean_privs(lst):
    return sorted({x for x in (lst or []) if x in PRIVILEGES and x not in ADMIN_ONLY})


def _admins(users):
    return [n for n, u in users.items() if u.get("role") == "admin" and not u.get("disabled")]


def save_user(body, actor, hasher):
    """Create or update a user. body: username, name, role, extra, removed, disabled, password (new users / reset)."""
    name = str(body.get("username") or "").strip()
    if not NAME_RX.match(name):
        raise ValueError("User name: 2-48 letters, digits, dot, dash, underscore or @")
    role = body.get("role") or "analyst"
    if role not in ROLES:
        raise ValueError("Unknown role")
    pw = str(body.get("password") or "")
    with _lock:
        users = _load()
        new = name not in users
        if new and len(pw) < MIN_PASSWORD:
            raise ValueError(f"Password must be at least {MIN_PASSWORD} characters")
        if pw and len(pw) < MIN_PASSWORD:
            raise ValueError(f"Password must be at least {MIN_PASSWORD} characters")
        u = users.get(name) or {"created": config_store.now_iso(), "epoch": ""}
        before = {k: u.get(k) for k in ("role", "extra", "removed", "disabled")}
        u.update(name=str(body.get("name") or name).strip()[:80], role=role, extra=_clean_privs(body.get("extra")),
                 removed=sorted({x for x in body.get("removed") or [] if x in PRIVILEGES and x != "view"}),
                 disabled=bool(body.get("disabled")))
        if pw:
            u["password_hash"] = hasher(pw[:1024])
            u["epoch"] = str(time.time())          # signs the user out everywhere
        if u.get("disabled") or u.get("role") != before.get("role"):
            u["epoch"] = str(time.time())
        users[name] = u
        if not _admins(users):
            raise ValueError("At least one active administrator must remain")
        _save(users)
    config_store.audit(actor, "users", "create" if new else "update", name, before,
                       {k: u.get(k) for k in ("role", "extra", "removed", "disabled")} | ({"password": "changed"} if pw else {}))
    return public(name, u)


def delete_user(name, actor):
    with _lock:
        users = _load()
        if name not in users:
            raise ValueError("No such user")
        u = users.pop(name)
        if not _admins(users):
            raise ValueError("At least one active administrator must remain")
        _save(users)
    config_store.audit(actor, "users", "delete", name, {"role": u.get("role")}, None)


def change_own_password(name, old, new, checker, hasher):
    with _lock:
        users = _load()
        u = users.get(name)
        if not u or not checker(str(old)[:1024], u.get("password_hash", "")):
            raise ValueError("Current password is wrong")
        if len(str(new)) < MIN_PASSWORD:
            raise ValueError(f"Password must be at least {MIN_PASSWORD} characters")
        u["password_hash"] = hasher(str(new)[:1024])
        u["epoch"] = str(time.time())
        _save(users)
    config_store.audit(name, "users", "change_own_password", name, None, None)


def touch_login(name):
    with _lock:
        users = _load()
        if name in users:
            users[name]["last_login"] = config_store.now_iso()
            _save(users)


def session_salt(name):
    """Changes when the user's password, role or status changes: old sessions stop working."""
    u = get(name)
    if not u or u.get("disabled"):
        return None
    return f"{u.get('password_hash', '')}|{u.get('epoch', '')}|{u.get('role')}"


# ---------------------------------------------------------------- route -> privilege
# (method, path prefix, privilege). First match wins; anything not listed needs "view".
RULES = [
    ("*", "/api/users", "admin"),
    ("*", "/api/admin/", "admin"),
    ("POST", "/api/branding", "admin"),
    ("POST", "/api/config", "admin"),
    ("POST", "/api/settings", "admin"),
    ("POST", "/api/trust", "admin"),
    ("POST", "/api/library/packs", "admin"),
    ("GET", "/api/builder/evidence", "evidence"),
    ("POST", "/api/library", "library"),
    ("POST", "/api/upload/library", "library"),
    ("GET", "/api/monitor/rdp", "remote"),
    ("POST", "/api/monitor/rdp", "remote"),
    ("GET", "/api/ssh", "remote"),
    ("GET", "/ssh", "remote"),
    ("POST", "/api/monitor", "monitor"),
    ("POST", "/api/vapt/delete", "admin"),
    ("POST", "/api/vapt", "vapt"),
    ("POST", "/api/account/password", "view"),
    ("POST", "/api/me", "view"),
    ("POST", "/api/logout", "view"),
    ("POST", "/api/", "analyse"),        # every other change: analyst or admin
]


def required(method, path_):
    for m, prefix, priv in RULES:
        if (m == "*" or m == method) and path_.startswith(prefix):
            return priv
    return "view"
