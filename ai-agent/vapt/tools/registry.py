"""Declarative tool registry for the VAPT toolkit.

Loads ``tools.yaml`` (a restricted YAML subset, parsed with the standard library
only — the portal ships no PyYAML) and answers:

  * which tools the portal knows how to drive,
  * which of them are installed on this machine (``install_tools.sh --check``),
  * their category, intrusiveness (passive / active / network / advisory),
    run template and parser.

Nothing here runs a tool. Detection (``available``) only looks for the binary
on PATH; it never executes a scan. Running is done by ``runner.py`` and only
under the authorization gate.
"""
from __future__ import annotations

import shutil
from pathlib import Path

CATALOG = Path(__file__).with_name("tools.yaml")

# Intrusiveness classes. "advisory" tools are listed for the operator but the
# portal never executes them — they are run by hand in a live engagement.
MODES = ("passive", "active", "network", "advisory")
# What the portal will actually execute (this build: VA / web + network infra).
RUNNABLE_MODES = ("passive", "active", "network")

REQUIRED = ("key", "name", "category", "mode")

_CACHE: list[dict] | None = None


# --------------------------------------------------------------------------- #
# Minimal YAML reader — supports exactly the shape of tools.yaml:
#   - a top-level list of mappings ("- key: value" then "  key: value")
#   - scalar string values (optionally quoted)
#   - inline lists:  [a, b, c]
#   - "# ..." comments and blank lines
# Anything fancier is intentionally unsupported, so the format stays readable
# and the parser stays tiny and safe.
# --------------------------------------------------------------------------- #
def _scalar(v: str):
    v = v.strip()
    if len(v) >= 2 and v[0] in "\"'" and v[-1] == v[0]:
        return v[1:-1]
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        if not inner:
            return []
        return [_scalar(x) for x in inner.split(",")]
    return v


def parse_yaml(text: str) -> list[dict]:
    items: list[dict] = []
    cur: dict | None = None
    for raw in text.splitlines():
        line = raw.split(" #", 1)[0].rstrip() if " #" in raw else raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        stripped = line.lstrip()
        if stripped.startswith("- "):
            cur = {}
            items.append(cur)
            stripped = stripped[2:]
        if cur is None:
            continue
        if ":" not in stripped:
            continue
        key, _, val = stripped.partition(":")
        cur[key.strip()] = _scalar(val)
    return items


def _validate(items: list[dict]) -> list[dict]:
    seen = set()
    out = []
    for it in items:
        if not all(it.get(k) for k in REQUIRED):
            continue
        if it["mode"] not in MODES:
            raise ValueError(f"tool {it['key']}: bad mode {it['mode']!r}")
        if it["key"] in seen:
            raise ValueError(f"duplicate tool key {it['key']!r}")
        seen.add(it["key"])
        it.setdefault("binaries", [it["key"]])
        if isinstance(it["binaries"], str):
            it["binaries"] = [it["binaries"]]
        it.setdefault("target", "url")
        for opt in ("check", "run", "parser", "owasp", "cis", "install", "note"):
            it.setdefault(opt, "")
        out.append(it)
    return out


def load(force: bool = False) -> list[dict]:
    global _CACHE
    if _CACHE is None or force:
        _CACHE = _validate(parse_yaml(CATALOG.read_text(encoding="utf-8")))
    return _CACHE


# --------------------------------------------------------------------------- #
# Queries
# --------------------------------------------------------------------------- #
def all_tools() -> list[dict]:
    return load()


def by_key(key: str) -> dict | None:
    return next((t for t in load() if t["key"] == key), None)


def by_category() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for t in load():
        out.setdefault(t["category"], []).append(t)
    return out


def installed_path(tool: dict) -> str | None:
    """First binary of this tool found on PATH, else None. Never executes it."""
    for b in tool["binaries"]:
        p = shutil.which(b)
        if p:
            return p
    return None


def availability() -> dict[str, bool]:
    """{key: installed?} for every known tool — the startup/readiness check."""
    return {t["key"]: installed_path(t) is not None for t in load()}


def readiness() -> list[dict]:
    """Catalog for the UI: one row per tool with installed flag, never a secret."""
    rows = []
    for t in load():
        rows.append({
            "key": t["key"], "name": t["name"], "category": t["category"],
            "mode": t["mode"], "target": t["target"], "installed": installed_path(t) is not None,
            "runnable": t["mode"] in RUNNABLE_MODES and bool(t["run"]),
            "owasp": t["owasp"], "cis": t["cis"], "install": t["install"], "note": t["note"],
        })
    return rows


def missing(active_only: bool = False) -> list[str]:
    """Keys of tools that are not installed. With active_only, only runnable ones."""
    out = []
    for t in load():
        if active_only and (t["mode"] not in RUNNABLE_MODES or not t["run"]):
            continue
        if installed_path(t) is None:
            out.append(t["key"])
    return out
