"""Sigma rules over the threat-hunting store, plus an ATT&CK coverage map.

Sigma (https://github.com/SigmaHQ/sigma) is the open format for detection rules. Rules are YAML files in
config/sigma/ (copy rules from the SigmaHQ repository, or write / paste them in the Threat Hunting tab).
Each rule is compiled to a parameterised SQL condition over the hunt store's normalised fields:

  * field mapping: Image -> process, CommandLine -> command, TargetUserName -> user, EventID -> event_id, ...
  * modifiers: contains startswith endswith all re cidr base64 base64offset windash gt gte lt lte exists cased
  * conditions: and / or / not / parentheses, "1 of selection*", "all of them"
  * a field with no mapping is searched as text in the raw record and the rule is marked "approximate"

No third-party library is required: a small YAML reader handles the Sigma subset (PyYAML is used if present).
"""
import base64
import os
import re
import time
from pathlib import Path

import config_store
import domain_forensics
import hunt
import rules as rule_catalogue

SIGMA_DIR_NAME = "sigma"
MAX_RULE_BYTES = 256 * 1024

FIELD_MAP = {
    "eventid": "event_id", "event_id": "event_id", "eventcode": "event_id",
    "image": "process", "newprocessname": "process", "processname": "process", "application": "process",
    "sourceimage": "process", "originalfilename": "process",
    "parentimage": "parent_process", "parentprocessname": "parent_process",
    "commandline": "command", "processcommandline": "command", "scriptblocktext": "command",
    "parentcommandline": "command", "imagepath": "command", "servicefilename": "command", "payload": "command",
    "user": "any_user", "username": "any_user", "targetusername": "any_user", "subjectusername": "subject_user",
    "accountname": "any_user", "samaccountname": "any_user", "sourceuser": "any_user",
    "computer": "host", "computername": "host", "hostname": "host", "workstationname": "src_host",
    "workstation": "src_host", "sourcehostname": "src_host",
    "ipaddress": "src_ip", "sourceip": "src_ip", "src_ip": "src_ip", "sourceaddress": "src_ip", "clientaddress": "src_ip",
    "c-ip": "src_ip", "destinationip": "dst_ip", "dst_ip": "dst_ip", "destaddress": "dst_ip",
    "sourceport": "src_port", "ipport": "src_port", "destinationport": "dst_port", "dst_port": "dst_port",
    "destport": "dst_port", "logontype": "logon_type", "protocol": "protocol",
    "queryname": "domain", "destinationhostname": "domain", "query": "domain", "cs-host": "domain",
    "targetfilename": "file_path", "objectname": "file_path", "targetimage": "file_path", "targetobject": "file_path",
    "hashes": "hash", "hash": "hash", "md5": "hash", "sha1": "hash", "sha256": "hash", "imphash": "hash",
    "servicename": "service", "taskname": "service", "groupname": "group_name",
    "cs-uri-query": "url", "cs-uri-stem": "url", "c-uri": "url", "url": "url", "uri": "url", "c-uri-query": "url",
    "cs-method": "method", "sc-status": "status", "c-useragent": "user_agent", "cs-user-agent": "user_agent",
    "useragent": "user_agent", "provider_name": "vendor", "channel": "signature", "level": "severity",
    "status": "outcome", "failurereason": "outcome", "logonid": "session_id", "targetlogonid": "session_id",
}
IP_FIELDS = {"src_ip", "dst_ip", "assigned_ip"}
INT_FIELDS = hunt.INT_COLS


class SigmaError(ValueError):
    pass


# ------------------------------------------------------------------ minimal YAML (Sigma subset)

def _scalar(v):
    v = v.strip()
    if not v:
        return None
    if v[0] in "\"'":
        q = v[0]
        end = v.rfind(q)
        body = v[1:end] if end > 0 else v[1:]
        if q == '"':
            body = body.encode("utf-8").decode("unicode_escape") if "\\" in body else body
        else:
            body = body.replace("''", "'")
        return body
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        return [_scalar(x) for x in _split_flow(inner)] if inner else []
    if v.startswith("{") and v.endswith("}"):
        out = {}
        for part in _split_flow(v[1:-1]):
            if ":" in part:
                k, val = part.split(":", 1)
                out[_scalar(k)] = _scalar(val)
        return out
    low = v.lower()
    if low in ("null", "~"):
        return None
    if low == "true":
        return True
    if low == "false":
        return False
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    return v


def _split_flow(s):
    parts, depth, cur, q = [], 0, "", None
    for ch in s:
        if q:
            cur += ch
            if ch == q:
                q = None
            continue
        if ch in "\"'":
            q = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts


def _strip_comment(line):
    out, q = "", None
    for i, ch in enumerate(line):
        if q:
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"):
            break
        out += ch
    return out.rstrip()


def yaml_load(text):
    """Parse the YAML subset Sigma rules use (first document only)."""
    try:
        import yaml  # noqa: PLC0415 - optional
        docs = [d for d in yaml.safe_load_all(text) if d is not None]
        return docs[0] if docs else {}
    except ImportError:
        pass
    except Exception as e:  # noqa: BLE001 - yaml.YAMLError without importing it
        raise SigmaError(f"YAML error: {str(e)[:200]}") from None
    lines = []
    raw = text.replace("\t", "    ").splitlines()
    i = 0
    started = False
    while i < len(raw):
        ln = raw[i]
        if ln.strip() == "---":
            if started:
                break
            i += 1
            continue
        stripped = _strip_comment(ln)
        if stripped.strip():
            started = True
            # block scalars: key: | / key: >
            m = re.match(r"^(\s*)(.*?):\s*([|>])[-+]?\s*$", stripped)
            if m:
                ind = len(m.group(1))
                block, j = [], i + 1
                while j < len(raw) and (not raw[j].strip() or len(raw[j]) - len(raw[j].lstrip()) > ind):
                    block.append(raw[j].strip())
                    j += 1
                joiner = "\n" if m.group(3) == "|" else " "
                lines.append((ind, f"{m.group(2)}: {_quote(joiner.join(block).strip())}"))
                i = j
                continue
            lines.append((len(stripped) - len(stripped.lstrip()), stripped.strip()))
        i += 1
    val, pos = _parse_block(lines, 0, lines[0][0] if lines else 0)
    return val if val is not None else {}


def _quote(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def _parse_block(lines, pos, indent):
    if pos >= len(lines):
        return None, pos
    if lines[pos][1].startswith("- ") or lines[pos][1] == "-":
        out = []
        while pos < len(lines) and lines[pos][0] == indent and (lines[pos][1].startswith("- ") or lines[pos][1] == "-"):
            item = lines[pos][1][1:].strip()
            if not item:
                val, pos = _parse_block(lines, pos + 1, lines[pos + 1][0] if pos + 1 < len(lines) else indent + 2)
                out.append(val)
                continue
            if re.match(r"^[^\"'\[{][^:]*:(\s|$)", item) or re.match(r"^[\"'][^\"']+[\"']:(\s|$)", item):
                # "- key: value" starts a mapping inside the list
                sub = [(indent + 2, item)]
                pos += 1
                while pos < len(lines) and lines[pos][0] > indent:
                    sub.append(lines[pos])
                    pos += 1
                val, _ = _parse_block(sub, 0, indent + 2)
                out.append(val)
                continue
            out.append(_scalar(item))
            pos += 1
        return out, pos
    out = {}
    while pos < len(lines) and lines[pos][0] == indent:
        text = lines[pos][1]
        m = re.match(r"^(\"[^\"]*\"|'[^']*'|[^:]+?):(?:\s+(.*))?$", text)
        if not m:
            raise SigmaError(f"YAML: cannot read line: {text[:80]}")
        key = _scalar(m.group(1))
        rest = m.group(2)
        pos += 1
        if rest is not None and rest.strip() != "":
            out[str(key)] = _scalar(rest)
        elif pos < len(lines) and lines[pos][0] > indent:
            val, pos = _parse_block(lines, pos, lines[pos][0])
            out[str(key)] = val
        elif pos < len(lines) and lines[pos][0] == indent and lines[pos][1].startswith("-"):
            val, pos = _parse_block(lines, pos, indent)
            out[str(key)] = val
        else:
            out[str(key)] = None
    return out, pos


# ------------------------------------------------------------------ compiler

def _like_escape(v):
    return v.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _sigma_wild(v):
    """Sigma wildcards (* ?) with \\* / \\? escapes -> LIKE pattern."""
    out, i = "", 0
    while i < len(v):
        ch = v[i]
        if ch == "\\" and i + 1 < len(v) and v[i + 1] in "*?\\":
            out += _like_escape(v[i + 1])
            i += 2
            continue
        out += "%" if ch == "*" else "_" if ch == "?" else _like_escape(ch)
        i += 1
    return out


def _b64_offsets(v):
    b = v.encode()
    out = []
    for i in range(3):
        enc = base64.b64encode(b"\x00" * i + b).decode()
        start = (0, 2, 3)[i]
        end = len(enc) - (0, 3, 2)[(len(b) + i) % 3] if (len(b) + i) % 3 else len(enc)
        out.append(enc[start:end])
    return out


def _windash(v):
    dashes = ["-", "/", "\u2013", "\u2014", "\u2015"]
    variants = {v}
    for d in dashes:
        variants.add(re.sub(r"(?<![\w])[-/]", d, v))
    return sorted(variants)


class Compiled:
    def __init__(self):
        self.params = []
        self.approximate = []


def _cond_for(col, value, mods, c):
    """One field / value / modifiers -> SQL."""
    cols = hunt.PSEUDO.get(col, [col])
    if value is None:
        return "(" + " AND ".join(f"({x} IS NULL OR {x} = '')" for x in cols) + ")"
    sval = str(value)
    if "cased" in mods:
        mods = [m for m in mods if m != "cased"]
    if "exists" in mods:
        want = bool(value) if isinstance(value, bool) else str(value).lower() == "true"
        inner = " OR ".join(f"({x} IS NOT NULL AND {x} != '')" for x in cols)
        return f"({inner})" if want else f"NOT ({inner})"
    if "re" in mods:
        hunt._rx(sval)
        c.params += [sval] * len(cols)
        return "(" + " OR ".join(f"regexp(?, {x})" for x in cols) + ")"
    if "cidr" in mods:
        try:
            hunt._net(sval)
        except ValueError:
            raise SigmaError(f"bad CIDR {sval}") from None
        c.params += [sval] * len(cols)
        return "(" + " OR ".join(f"ip_in({x}, ?) = 1" for x in cols) + ")"
    for op, sql in (("gt", ">"), ("gte", ">="), ("lt", "<"), ("lte", "<=")):
        if op in mods:
            c.params += [value] * len(cols)
            return "(" + " OR ".join(f"{x} {sql} ?" for x in cols) + ")"
    values = [sval]
    if "base64offset" in mods:
        values = _b64_offsets(sval)
        mods = [m for m in mods if m != "base64offset"] + ["contains"]
    elif "base64" in mods:
        values = [base64.b64encode(sval.encode()).decode()]
    if "windash" in mods:
        values = [w for v in values for w in _windash(v)]
    if "wide" in mods or "utf16le" in mods or "utf16" in mods:
        raise SigmaError("utf16 / wide modifiers are not supported")
    parts = []
    for v in values:
        pat = _sigma_wild(v)
        if "contains" in mods:
            pat = "%" + pat + "%"
        elif "startswith" in mods:
            pat = pat + "%"
        elif "endswith" in mods:
            pat = "%" + pat
        for x in cols:
            if x in INT_FIELDS and pat == _like_escape(v) and re.fullmatch(r"-?\d+", v):
                c.params.append(int(v))
                parts.append(f"{x} = ?")
            elif x == "event_id" and pat == _like_escape(v):
                c.params.append(v)
                parts.append(f"{x} = ?")
            elif "%" in pat or "_" in pat.replace("\\_", ""):
                c.params.append(pat)
                parts.append(f"{x} LIKE ? ESCAPE '\\'")
            else:
                c.params.append(v)
                parts.append(f"{x} = ?")
    return "(" + " OR ".join(parts) + ")"


def _raw_cond(field, value, mods, c):
    """Unmapped field: look for the value in the raw record (approximate)."""
    c.approximate.append(field)
    if value is None:
        return "1=1"
    v = str(value)
    if "re" in mods:
        hunt._rx(v)
        c.params.append(v)
        return "regexp(?, raw)"
    vals = _b64_offsets(v) if "base64offset" in mods else [v]
    parts = []
    for x in vals:
        core = _sigma_wild(x).strip("%")
        if "contains" in mods or "base64offset" in mods or "startswith" in mods or "endswith" in mods:
            c.params.append("%" + core + "%")
        else:
            c.params.append("%" + _like_escape(field) + "=" + core + "%")
        parts.append("raw LIKE ? ESCAPE '\\'")
    return "(" + " OR ".join(parts) + ")"


def _selection(sel, c):
    if isinstance(sel, list):
        if all(isinstance(x, (str, int)) for x in sel):          # keyword list
            parts = []
            for kw in sel:
                c.params.append("%" + _sigma_wild(str(kw)).strip("%") + "%")
                parts.append("raw LIKE ? ESCAPE '\\'")
            return "(" + " OR ".join(parts) + ")"
        return "(" + " OR ".join(_selection(x, c) for x in sel) + ")"
    if isinstance(sel, (str, int)):
        c.params.append("%" + _sigma_wild(str(sel)).strip("%") + "%")
        return "raw LIKE ? ESCAPE '\\'"
    if not isinstance(sel, dict):
        raise SigmaError("selection must be a map or a list")
    parts = []
    for key, val in sel.items():
        field, *mods = str(key).split("|")
        mods = [m.lower() for m in mods]
        col = FIELD_MAP.get(field.lower().replace(" ", ""))
        if col is None and field.lower() in hunt.COLS:
            col = field.lower()
        vals = val if isinstance(val, list) else [val]
        if not vals:
            continue
        build = (lambda v: _cond_for(col, v, mods, c)) if col else (lambda v: _raw_cond(field, v, mods, c))
        sub = [build(v) for v in vals]
        joiner = " AND " if "all" in mods else " OR "
        parts.append("(" + joiner.join(sub) + ")")
    return "(" + " AND ".join(parts) + ")" if parts else "1=1"


COND_TOK = re.compile(r"\s*(\(|\)|\band\b|\bor\b|\bnot\b|\b1 of\b|\ball of\b|\bany of\b|[\w*.\-]+)", re.I)


def _condition(cond, sels):
    toks = []
    pos = 0
    cond = cond.strip()
    while pos < len(cond):
        m = COND_TOK.match(cond, pos)
        if not m:
            raise SigmaError(f"cannot read condition near: {cond[pos:pos + 20]}")
        toks.append(m.group(1))
        pos = m.end()
    i = 0

    def names(pattern):
        if pattern.lower() == "them":
            return [k for k in sels if not k.startswith("_")]
        rx = re.compile("^" + re.escape(pattern).replace("\\*", ".*") + "$")
        found = [k for k in sels if rx.match(k)]
        if not found:
            raise SigmaError(f"condition refers to unknown selection '{pattern}'")
        return found

    def expr():
        nonlocal i
        left = term()
        while i < len(toks) and toks[i].lower() == "or":
            i += 1
            left = f"({left} OR {term()})"
        return left

    def term():
        nonlocal i
        left = factor()
        while i < len(toks) and toks[i].lower() == "and":
            i += 1
            left = f"({left} AND {factor()})"
        return left

    def factor():
        nonlocal i
        if i >= len(toks):
            raise SigmaError("condition ends too early")
        t = toks[i]
        low = t.lower()
        if low == "not":
            i += 1
            return f"(NOT IFNULL({factor()}, 0))"     # a missing field is "no match", not unknown
        if t == "(":
            i += 1
            v = expr()
            if i >= len(toks) or toks[i] != ")":
                raise SigmaError("missing ) in condition")
            i += 1
            return v
        if low in ("1 of", "any of", "all of"):
            i += 1
            if i >= len(toks):
                raise SigmaError("'of' needs a selection name")
            ns = names(toks[i])
            i += 1
            j = " AND " if low == "all of" else " OR "
            return "(" + j.join(sels[n] for n in ns) + ")"
        if t not in sels:
            raise SigmaError(f"condition refers to unknown selection '{t}'")
        i += 1
        return sels[t]

    out = expr()
    if i != len(toks):
        raise SigmaError(f"unexpected '{toks[i]}' in condition")
    return out


def compile_rule(rule):
    """Sigma rule dict -> dict(where, params, approximate, ...). Raises SigmaError."""
    if not isinstance(rule, dict):
        raise SigmaError("not a Sigma rule (expected a YAML map)")
    det = rule.get("detection")
    if not isinstance(det, dict):
        raise SigmaError("rule has no detection section")
    cond = det.get("condition")
    if isinstance(cond, list):
        cond = " or ".join(f"({x})" for x in cond)
    if not isinstance(cond, str) or not cond.strip():
        raise SigmaError("rule has no condition")
    if "|" in cond:
        raise SigmaError("aggregation conditions (| count ...) are not supported; use a hunt query instead")
    c = Compiled()
    sel_sql = {}
    for name, sel in det.items():
        if name in ("condition", "timeframe"):
            continue
        sub = Compiled()
        sel_sql[name] = (_selection(sel, sub), sub.params, sub.approximate)
    # placeholders, then substitution in textual order: parameters line up even when a selection is reused
    tokens = {name: f"__SEL_{i}__" for i, name in enumerate(sel_sql)}
    rev = {v: k for k, v in tokens.items()}
    for _, _, approx in sel_sql.values():
        c.approximate += approx
    where_tpl = _condition(cond, tokens)
    params = []

    def put(m):
        sql, ps, _ = sel_sql[rev[m.group(0)]]
        params.extend(ps)
        return sql

    out = re.sub(r"__SEL_\d+__", put, where_tpl)
    tags = [str(t).lower() for t in (rule.get("tags") or []) if t]
    techniques = sorted({t[7:].upper() for t in tags if re.fullmatch(r"attack\.t\d{4}(\.\d{3})?", t)})
    return {"where": out, "params": params, "approximate": sorted(set(c.approximate)), "techniques": techniques}


def _meta(rule, path=None, text=""):
    tags = [str(t).lower() for t in (rule.get("tags") or []) if t] if isinstance(rule, dict) else []
    ls = rule.get("logsource") or {} if isinstance(rule, dict) else {}
    return {"id": str(rule.get("id") or (Path(path).stem if path else ""))[:80] if isinstance(rule, dict) else "",
            "title": str(rule.get("title") or (Path(path).stem if path else "untitled"))[:200] if isinstance(rule, dict) else "",
            "level": str(rule.get("level") or "medium").lower() if isinstance(rule, dict) else "",
            "status": str(rule.get("status") or "") if isinstance(rule, dict) else "",
            "description": str(rule.get("description") or "")[:1000] if isinstance(rule, dict) else "",
            "tags": tags, "logsource": ls if isinstance(ls, dict) else {},
            "falsepositives": rule.get("falsepositives") if isinstance(rule, dict) else None,
            "file": Path(path).name if path else ""}


def sigma_dir():
    d = config_store.CONFIG_DIR / SIGMA_DIR_NAME
    return d


def load_rules():
    """All rules in config/sigma/ (recursive) with their compile status."""
    d = sigma_dir()
    out = []
    if not d.exists():
        return out
    for p in sorted(list(d.rglob("*.yml")) + list(d.rglob("*.yaml")))[:5000]:
        try:
            if p.stat().st_size > MAX_RULE_BYTES:
                raise SigmaError("file too large")
            text = p.read_text(encoding="utf-8", errors="replace")
            rule = yaml_load(text)
            meta = _meta(rule, p)
            comp = compile_rule(rule)
            meta.update(ok=True, techniques=comp["techniques"], approximate=comp["approximate"], _compiled=comp)
        except (SigmaError, hunt.HuntError, OSError, ValueError, RecursionError) as e:
            meta = {"id": p.stem, "title": p.stem, "file": p.name, "ok": False, "error": str(e)[:300], "tags": [],
                    "techniques": [], "level": ""}
        out.append(meta)
    return out


def public(rule):
    return {k: v for k, v in rule.items() if not k.startswith("_")}


def save_rule(text, actor):
    """Validate and store a rule pasted in the UI. Returns its metadata."""
    if len(text.encode()) > MAX_RULE_BYTES:
        raise SigmaError("rule too large")
    rule = yaml_load(text)
    comp = compile_rule(rule)
    meta = _meta(rule)
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", meta["title"] or meta["id"] or "rule").strip("._")[:80] or "rule"
    d = sigma_dir()
    d.mkdir(parents=True, exist_ok=True)
    p = d / (name + ".yml")
    n = 1
    while p.exists():
        p = d / f"{name}-{n}.yml"
        n += 1
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(text)
    config_store.audit(actor, "sigma", "add_rule", p.name)
    meta.update(file=p.name, ok=True, techniques=comp["techniques"], approximate=comp["approximate"])
    return meta


def delete_rule(file_name, actor):
    if not re.fullmatch(r"[A-Za-z0-9._-]+\.ya?ml", file_name or ""):
        raise SigmaError("bad rule file name")
    p = sigma_dir() / file_name
    if not p.is_file() or p.resolve().parent != sigma_dir().resolve():
        return False
    p.unlink()
    config_store.audit(actor, "sigma", "delete_rule", file_name)
    return True


def run_rule(rule_or_text, time_from=None, time_to=None, limit=200, seconds=hunt.QUERY_SECONDS, id_range=None):
    """Run one rule (dict from load_rules, or YAML text) against the store."""
    if isinstance(rule_or_text, str):
        rule = yaml_load(rule_or_text)
        meta = _meta(rule)
        comp = compile_rule(rule)
    else:
        meta, comp = public(rule_or_text), rule_or_text.get("_compiled")
        if not comp:
            raise SigmaError(rule_or_text.get("error") or "rule does not compile")
    if not hunt.db_path().exists():
        return {"rule": meta, "rows": [], "total": 0, "ms": 0}
    where, params = comp["where"], list(comp["params"])
    if time_from:
        where = f"({where}) AND ts >= ?"
        params.append(hunt.parse_time(time_from))
    if time_to:
        where = f"({where}) AND ts <= ?"
        params.append(hunt.parse_time(time_to))
    if id_range:
        where = f"({where}) AND id BETWEEN ? AND ?"
        params.extend([int(id_range[0]), int(id_range[1])])
    conn = hunt.connect()
    try:
        hunt._deadline(conn, seconds)
        t0 = time.monotonic()
        try:
            rows = [dict(r) for r in conn.execute(
                f"SELECT id, ts, event_id, host, user, src_ip, dst_ip, process, command, domain, url, source_type, "
                f"message, file, line FROM events WHERE {where} ORDER BY ts DESC LIMIT ?",
                params + [min(int(limit), hunt.MAX_ROWS)])]
            total = conn.execute(f"SELECT COUNT(*) FROM (SELECT 1 FROM events WHERE {where} LIMIT 100001)",
                                 params).fetchone()[0]
        except Exception as e:  # noqa: BLE001 - sqlite3.OperationalError / regex errors
            if "interrupted" in str(e):
                raise SigmaError(f"rule took longer than {seconds} s - add a time range") from None
            raise SigmaError(f"rule failed: {e}") from None
        ms = int((time.monotonic() - t0) * 1000)
    finally:
        conn.close()
    return {"rule": meta, "rows": rows, "total": total, "ms": ms, "approximate": comp["approximate"],
            "sql_where": comp["where"]}


def run_all(time_from=None, time_to=None, seconds=10):
    out = []
    for r in load_rules():
        if not r.get("ok"):
            out.append({"rule": public(r), "total": None, "error": r.get("error")})
            continue
        try:
            res = run_rule(r, time_from, time_to, limit=20, seconds=seconds)
            out.append({"rule": public(r), "total": res["total"], "rows": res["rows"][:5], "ms": res["ms"]})
        except (SigmaError, hunt.HuntError) as e:
            out.append({"rule": public(r), "total": None, "error": str(e)})
    out.sort(key=lambda x: -(x["total"] or 0))
    return out


# ------------------------------------------------------------------ ATT&CK coverage

def coverage():
    """technique -> sources that can detect it, grouped by tactic (built-in rules, hunt packs, domain forensics,
    Sigma rules)."""
    techs = {}

    def add(tid, source, name):
        tid = tid.upper()
        t = techs.get(tid)
        if t is None:
            info = domain_forensics.technique(tid)
            t = techs[tid] = {"id": tid, "name": info.get("name") or "", "tactic": info.get("tactic") or "",
                              "sources": []}
        if not t["name"]:
            t["name"] = name if source == "sigma" else t["name"]
        t["sources"].append({"type": source, "name": name})

    cat, _ = rule_catalogue.load()
    for r in cat.values():
        for tid in r.get("mitre") or []:
            add(tid, "rule", f"{r['id']} {r['name']}")
    for p in hunt.PACKS:
        add(p["technique"], "hunt", f"{p['id']} {p['name']}")
    for det, (title, *_rest) in domain_forensics.DETECTIONS.items():
        add(domain_forensics.DETECTIONS[det][3], "evtx", title)
    tactic_tags = {t.lower().replace(" ", "_"): t for t in rule_catalogue.TACTIC_ORDER}
    for r in load_rules():
        if not r.get("ok"):
            continue
        for tid in r.get("techniques") or []:
            add(tid, "sigma", r["title"])
            if not techs[tid.upper()]["tactic"]:
                for tag in r.get("tags") or []:
                    if tag.startswith("attack.") and tag[7:] in tactic_tags:
                        techs[tid.upper()]["tactic"] = tactic_tags[tag[7:]]
                        break
    by_tactic = {t: [] for t in rule_catalogue.TACTIC_ORDER}
    for t in sorted(techs.values(), key=lambda x: x["id"]):
        by_tactic.setdefault(t["tactic"] or "Other", []).append(t)
    return {"tactics": [{"tactic": k, "techniques": v} for k, v in by_tactic.items()],
            "total": len(techs), "sources": {s: sum(1 for t in techs.values() for x in t["sources"] if x["type"] == s)
                                             for s in ("rule", "hunt", "evtx", "sigma")}}
