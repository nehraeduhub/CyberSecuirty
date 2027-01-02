"""Authorization gate for the VAPT toolkit.

No active, network or advisory tool runs unless a valid authorization is present
for the scope. This is the single checkpoint every tool run passes through, so
the rule ("no authorised scope => no active scan") lives in exactly one place.

An authorization carries:
  * scope        - the exact targets (hosts / URLs) the operator may test
  * assessor     - who is running it
  * client       - whose systems these are
  * reference    - the signed engagement / written-authorization reference
  * confirmed    - the operator ticked "I have written authorization"
  * created      - timestamp

``check(...)`` raises ``AuthorizationError`` with a readable message when
anything is missing, or when a requested target is outside the agreed scope.
"""
from __future__ import annotations

import ipaddress
import re
from datetime import datetime, timezone
from urllib.parse import urlparse


class AuthorizationError(ValueError):
    """Raised when a tool run is not covered by a valid authorization."""


_HOST_RX = re.compile(r"^[A-Za-z0-9_.-]+$")


def normalize_target(raw: str) -> dict:
    """A scope entry -> {raw, host, url}. Accepts a bare host, ip or a URL."""
    raw = (raw or "").strip()
    if not raw:
        raise AuthorizationError("Empty target in scope.")
    url = raw if "://" in raw else "http://" + raw
    host = urlparse(url).hostname or ""
    if not host or not _HOST_RX.match(host):
        raise AuthorizationError(f"Target does not look like a host or URL: {raw!r}")
    return {"raw": raw, "host": host.lower(), "url": (raw if "://" in raw else "")}


def parse_scope(targets) -> list[dict]:
    if isinstance(targets, str):
        parts = re.split(r"[\s,;\n]+", targets)
    else:
        parts = list(targets or [])
    scope, seen = [], set()
    for p in parts:
        p = (p or "").strip()
        if not p:
            continue
        t = normalize_target(p)
        if t["host"] not in seen:
            seen.add(t["host"])
            scope.append(t)
    if not scope:
        raise AuthorizationError("No targets in scope. Add at least one host or URL you are authorised to test.")
    return scope


def build(body: dict) -> dict:
    """Validate the authorization from the request body, or raise."""
    if body.get("authorised") is not True and str(body.get("authorised")).lower() not in ("1", "true", "yes"):
        raise AuthorizationError("Confirm you hold written authorization for this scope before any scan.")
    assessor = str(body.get("assessor") or "").strip()
    client = str(body.get("client") or "").strip()
    reference = str(body.get("ref") or body.get("reference") or "").strip()
    if not assessor:
        raise AuthorizationError("Assessor name is required for the authorization record.")
    if not client:
        raise AuthorizationError("Client / system owner is required for the authorization record.")
    if not reference:
        raise AuthorizationError("A written-authorization reference (engagement id / approval) is required.")
    scope = parse_scope(body.get("scope") or body.get("targets") or body.get("target"))
    return {
        "scope": scope, "assessor": assessor[:120], "client": client[:120],
        "reference": reference[:120], "confirmed": True,
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "hosts": [t["host"] for t in scope],
    }


def in_scope(auth: dict, host: str) -> bool:
    host = (host or "").lower()
    return host in set(auth.get("hosts") or [])


def check(auth: dict, host: str) -> None:
    """Final gate before a tool runs against ``host``."""
    if not auth or not auth.get("confirmed"):
        raise AuthorizationError("No confirmed authorization — active scanning is blocked.")
    if not in_scope(auth, host):
        raise AuthorizationError(f"Target {host!r} is outside the authorised scope; scan blocked.")


def is_private(host: str) -> bool:
    """True if the host is an RFC1918 / loopback IP (internal target)."""
    try:
        return ipaddress.ip_address(host).is_private or ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def audit_record(auth: dict) -> dict:
    """What goes into the audit log — no secrets, just the scope and who."""
    return {"assessor": auth.get("assessor"), "client": auth.get("client"),
            "reference": auth.get("reference"), "hosts": auth.get("hosts"),
            "confirmed": auth.get("confirmed"), "created": auth.get("created")}
