"""Run toolkit tools against an authorised scope and normalize their findings.

Flow for each target in scope, for each selected tool:
  1. authorization.check(auth, host)   -- blocks anything out of scope
  2. build the command from the tool's ``run`` template (no shell)
  3. execute with a bounded timeout, capturing stdout/stderr
  4. save the raw output (and any outfile) under data/vapt/logs/<job>/
  5. hand the output to the tool's parser -> normalized Findings

Advisory tools are never executed here; they are surfaced separately so the
report can list them with manual guidance.

Safety:
  * commands are built as argument lists and run WITHOUT a shell
  * only tools whose mode is runnable (passive/active/network) and that are
    installed are executed
  * every target is re-checked against the authorization immediately before run
  * per-tool timeout and a global wall-clock budget bound the work
"""
from __future__ import annotations

import shlex
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from . import authorization as authz
from . import parsers, registry

TOOL_TIMEOUT = 420          # seconds per tool invocation
GLOBAL_BUDGET = 3600        # seconds for the whole toolscan
DEFAULT_WORDLIST_CANDIDATES = (
    "/usr/share/seclists/Discovery/Web-Content/common.txt",
    "/usr/share/wordlists/dirb/common.txt",
    "/usr/share/wordlists/dirbuster/directory-list-2.3-small.txt",
)


def _wordlist() -> str:
    for w in DEFAULT_WORDLIST_CANDIDATES:
        if Path(w).exists():
            return w
    return DEFAULT_WORDLIST_CANDIDATES[0]


def _logdir(job_id: str) -> Path:
    import config_store
    d = config_store.DATA_DIR / "vapt" / "logs" / job_id
    d.mkdir(parents=True, exist_ok=True)
    return d


def _fill(template: str, target: dict, outfile: Path) -> list[str]:
    repl = {
        "{url}": target.get("url") or target.get("raw") or ("http://" + target["host"]),
        "{host}": target["host"],
        "{target}": target.get("raw") or target["host"],
        "{outfile}": str(outfile),
        "{wordlist}": _wordlist(),
    }
    cmd = template
    for k, v in repl.items():
        cmd = cmd.replace(k, v)
    return shlex.split(cmd)


def _exec(cmd, log):
    log(f"$ {' '.join(cmd)}")
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=TOOL_TIMEOUT, check=False)
        return (proc.stdout or "") + "\n" + (proc.stderr or ""), None
    except subprocess.TimeoutExpired:
        return "", f"timed out after {TOOL_TIMEOUT}s"
    except FileNotFoundError:
        return "", "binary not found"
    except Exception as exc:  # noqa: BLE001
        return "", str(exc)


def selected_tools(keys=None, categories=None):
    """Runnable + installed tools matching the selection (keys or categories)."""
    out = []
    for t in registry.all_tools():
        if t["mode"] not in registry.RUNNABLE_MODES or not t["run"]:
            continue
        if keys and t["key"] not in keys:
            continue
        if categories and t["category"] not in categories:
            continue
        out.append(t)
    return out


def run_toolscan(job, auth, selection, log=None, is_installed=None):
    """Execute the selected tools across the authorised scope.

    job         dict with at least {"id": ...}
    auth        a validated authorization (authorization.build)
    selection   {"keys": [...]} or {"categories": [...]} (empty => all runnable)
    Returns {"findings": [...], "ran": [...], "skipped": [...], "advisory": [...], "errors": [...]}.
    """
    log = log or (lambda m: None)
    installed = registry.availability() if is_installed is None else is_installed
    tools = selected_tools(selection.get("keys"), selection.get("categories"))
    logdir = _logdir(job["id"])
    findings, ran, skipped, errors = [], [], [], []
    started = time.monotonic()

    # tools selected but not installed -> noted, scan skipped (requirement #3)
    wanted_keys = set(selection.get("keys") or [t["key"] for t in tools])
    for t in registry.all_tools():
        if t["key"] in wanted_keys and t["mode"] in registry.RUNNABLE_MODES and not installed.get(t["key"]):
            skipped.append({"key": t["key"], "name": t["name"], "reason": "not installed", "install": t["install"]})

    for target in auth["scope"]:
        for t in tools:
            if not installed.get(t["key"]):
                continue
            if time.monotonic() - started > GLOBAL_BUDGET:
                errors.append("Global time budget reached; remaining tools skipped.")
                log(errors[-1])
                break
            try:
                authz.check(auth, target["host"])       # hard gate, per target
            except authz.AuthorizationError as e:
                skipped.append({"key": t["key"], "name": t["name"], "reason": str(e)})
                continue
            outfile = logdir / f"{t['key']}_{target['host']}.out"
            cmd = _fill(t["run"], target, outfile)
            log(f"[{t['category']}] {t['name']} -> {target['host']}")
            raw, err = _exec(cmd, log)
            (logdir / f"{t['key']}_{target['host']}.log").write_text(raw or (err or ""), encoding="utf-8")
            out_text = ""
            try:
                if outfile.exists():
                    out_text = outfile.read_text(encoding="utf-8", errors="replace")
                else:
                    # some tools (sqlmap) write a directory; read a little of it
                    d = outfile
                    if d.is_dir():
                        out_text = ""
            except OSError:
                out_text = ""
            if err:
                errors.append(f"{t['name']} @ {target['host']}: {err}")
                log(errors[-1])
            fnds = parsers.parse(t, raw, out_text, target)
            for f in fnds:
                findings.append(f)
            ran.append({"key": t["key"], "name": t["name"], "category": t["category"],
                        "target": target["host"], "findings": len(fnds),
                        "error": err, "when": datetime.now(timezone.utc).isoformat(timespec="seconds")})

    advisory = [{"key": t["key"], "name": t["name"], "category": t["category"],
                 "installed": installed.get(t["key"], False), "note": t["note"], "install": t["install"]}
                for t in registry.all_tools() if t["mode"] == "advisory"]

    return {"findings": findings, "ran": ran, "skipped": skipped,
            "advisory": advisory, "errors": errors, "logdir": str(logdir)}
