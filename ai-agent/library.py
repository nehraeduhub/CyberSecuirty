"""Knowledge Library: everything the AI answers from.

One full-text index (SQLite FTS5, BM25 ranking, fully offline) over:
  * documents you upload: department policy, CERT-In advisories / recommendations for compromised systems,
    SOPs, playbooks, reports, notes (PDF, Word, Excel, text, scanned images via OCR)
  * built-in expert playbooks shipped with the portal (knowledge/*.md)
  * knowledge packs an administrator downloads once (MITRE ATT&CK, CISA KEV, LOLBAS, NIST, CERT-In ...)
  * the Case Library reports, Report Digests and stored log analyses
  * the portal's own records (portal_memory.py): SOC cases and alerts, vulnerability assessments, the
    compromised-systems inventory, Trusted Networks, monitored systems and saved hunts
  * the portal guide (knowledge/portal-guide.md), so the AI knows every tab and how the portal works
plus a live search of the imported log events (Threat Hunting store) for indicators named in the question.

search() returns ranked excerpts with their source, so every AI answer can cite where it came from.
Policy and CERT-In documents are searched separately (policy_hits) and always given to the AI, so its
recommendations follow your department policy and CERT-In guidance.
"""
import hashlib
import json
import re
import sqlite3
import threading
import time
from pathlib import Path

import config_store

ROOT = Path(__file__).resolve().parent
BUILTIN = ROOT / "knowledge"
CATEGORIES = {
    "policy": "Department policy / SOP",
    "certin": "CERT-In advisory / recommendation",
    "playbook": "Playbook / runbook",
    "framework": "Framework / knowledge pack",
    "report": "Report",
    "log": "Log extract",
    "portal": "Portal guide",
    "other": "Other",
}
GUIDANCE = ("policy", "certin")
MAX_BYTES = 200 * 1024 * 1024
TEXT_EVIDENCE = (".txt", ".log", ".csv", ".json", ".xml", ".md", ".eml", ".tsv", ".ini", ".conf")
CHUNK = 1400
OVERLAP = 200
STOP = set("""a an and are as at be but by can do does for from has have how i if in into is it its me my no not of on or our
should so that the their them then there these this to was we what when where which who why will with you your about after
any all also been before being both each give tell show list explain please case report reports log logs""".split())

_lock = threading.RLock()
_synced = {"t": 0.0}


def _dir():
    d = config_store.DATA_DIR / "library"
    (d / "files").mkdir(parents=True, exist_ok=True)
    try:
        d.chmod(0o700)
    except OSError:
        pass
    return d


def connect():
    conn = sqlite3.connect(str(_dir() / "library.db"), timeout=30)
    conn.row_factory = sqlite3.Row
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS docs(key TEXT PRIMARY KEY, source TEXT, ref TEXT, title TEXT, category TEXT,
            sig TEXT, added TEXT, actor TEXT, bytes INTEGER DEFAULT 0, chunks INTEGER DEFAULT 0, name TEXT DEFAULT '',
            kind TEXT DEFAULT '', note TEXT DEFAULT '');
        CREATE VIRTUAL TABLE IF NOT EXISTS chunks USING fts5(title, body, key UNINDEXED, source UNINDEXED,
            category UNINDEXED, seq UNINDEXED, tokenize='porter unicode61');
    """)
    return conn


# ------------------------------------------------------------------ text -> chunks
def _tail(text, n):
    """The last ~n characters, starting at a word boundary."""
    if len(text) <= n:
        return text
    t = text[-n:]
    sp = t.find(" ")
    return t[sp + 1:] if 0 <= sp < 40 else t


def chunks_of(text, size=CHUNK, overlap=OVERLAP):
    """Split into ~size-character chunks on paragraph / sentence ends; each chunk starts with its section heading."""
    text = re.sub(r"[ \t]+", " ", text or "").strip()
    if not text:
        return []
    paras = [p.strip() for p in re.split(r"\n\s*\n|\n(?=#+ )", text) if p.strip()]
    out, cur, head, cur_head = [], "", "", ""

    def flush():
        nonlocal cur
        if cur.strip():
            body = cur.strip()
            if cur_head and not body.startswith(cur_head):
                body = cur_head + "\n" + body
            out.append(body)
        cur = ""
    for p in paras:
        if p.startswith("#"):
            first = p.split("\n", 1)[0]
            if first.startswith("## ") or not head:
                flush()
                head = first[:200]
                cur_head = head
        while len(p) > size:                      # one very long paragraph: cut at sentence ends
            cut = p.rfind(". ", 0, size)
            cut = cut + 1 if cut > size // 2 else size
            if cur:
                flush()
            cur = p[:cut]
            flush()
            p = _tail(p[:cut], overlap) + " " + p[cut:].lstrip()
        if len(cur) + len(p) + 2 > size and cur:
            prev = cur
            flush()
            cur = _tail(prev, overlap) + "\n" + p
        else:
            cur = (cur + "\n\n" + p) if cur else p
        cur_head = head
    flush()
    return out


def _index(conn, key, source, ref, title, category, text, sig, actor="", nbytes=0, name="", kind="", note=""):
    conn.execute("DELETE FROM chunks WHERE key=?", (key,))
    parts = chunks_of(text)
    conn.executemany("INSERT INTO chunks(title, body, key, source, category, seq) VALUES (?,?,?,?,?,?)",
                     [(title, p, key, source, category, i) for i, p in enumerate(parts)])
    conn.execute("INSERT OR REPLACE INTO docs(key, source, ref, title, category, sig, added, actor, bytes, chunks, name, kind, note) "
                 "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                 (key, source, str(ref), title[:300], category, sig, config_store.now_iso(), actor, nbytes, len(parts),
                  name[:200], kind, note[:500]))
    return len(parts)


# ------------------------------------------------------------------ uploads
def add_document(data, name, category="other", title="", actor="", cfg=None, note=""):
    """Store and index one uploaded document. Known knowledge-pack files (ATT&CK STIX JSON, CISA KEV JSON,
    LOLBAS JSON) are recognised and turned into readable entries, so an air-gapped server can import them by hand."""
    import report_digest
    if not data:
        raise ValueError("empty file")
    if len(data) > MAX_BYTES:
        raise ValueError(f"file is larger than {MAX_BYTES // 1048576} MB")
    category = category if category in CATEGORIES else "other"
    sha = hashlib.sha256(data).hexdigest()
    key = "doc:" + sha[:24]
    pack = _pack_from_json(data, name)
    if pack:
        return import_pack_text(pack["id"], pack["title"], pack["text"], actor, note=f"imported from {name}")
    try:
        r = report_digest.read(data, name, cfg)
        text, kind = r["text"], r["kind"]
        if r.get("sheets"):
            text = report_digest.sheet_text(r["sheets"]) or text
    except Exception as e:  # noqa: BLE001 - report why the file could not be read
        raise ValueError(f"{name}: {e}") from None
    ext = Path(name).suffix.lower() if re.fullmatch(r"\.[a-z0-9]{1,5}", Path(name).suffix.lower()) else ".bin"
    fp = _dir() / "files" / (sha + ext)
    fp.write_bytes(data)
    try:
        fp.chmod(0o600)
    except OSError:
        pass
    (_dir() / "files" / (sha + ".txt")).write_text(text, encoding="utf-8")
    title = (title or "").strip() or Path(name).stem.replace("_", " ")[:200]
    with _lock:
        conn = connect()
        try:
            n = _index(conn, key, "upload", sha, title, category, text, sha, actor, len(data), name, kind, note)
            conn.commit()
        finally:
            conn.close()
    config_store.audit(actor, "library", "add", name, None, {"category": category, "chunks": n})
    return {"key": key, "title": title, "category": category, "chunks": n, "kind": kind}


def update_document(key, actor="", title=None, category=None, note=None):
    with _lock:
        conn = connect()
        try:
            d = conn.execute("SELECT * FROM docs WHERE key=?", (key,)).fetchone()
            if not d:
                raise ValueError("no such document")
            t = (title or d["title"]).strip()[:300]
            c = category if category in CATEGORIES else d["category"]
            conn.execute("UPDATE docs SET title=?, category=?, note=? WHERE key=?", (t, c, (note if note is not None else d["note"])[:500], key))
            conn.execute("UPDATE chunks SET title=?, category=? WHERE key=?", (t, c, key))
            conn.commit()
        finally:
            conn.close()
    config_store.audit(actor, "library", "update", key, None, {"title": t, "category": c})


def delete_document(key, actor=""):
    with _lock:
        conn = connect()
        try:
            d = conn.execute("SELECT * FROM docs WHERE key=?", (key,)).fetchone()
            if not d or d["source"] not in ("upload", "pack"):
                raise ValueError("only uploaded documents and knowledge packs can be removed here")
            conn.execute("DELETE FROM chunks WHERE key=?", (key,))
            conn.execute("DELETE FROM docs WHERE key=?", (key,))
            conn.commit()
        finally:
            conn.close()
    if d["source"] == "upload":
        for f in (_dir() / "files").glob(d["ref"] + ".*"):
            f.unlink(missing_ok=True)
    else:
        (_dir() / "packs" / (d["ref"] + ".txt")).unlink(missing_ok=True)
    config_store.audit(actor, "library", "delete", d["title"], None, None)


def doc_text(key):
    """Readable text of one library document (shown in the portal; nothing is downloaded)."""
    conn = connect()
    try:
        d = conn.execute("SELECT * FROM docs WHERE key=?", (key,)).fetchone()
        if not d:
            return None
        parts = [r["body"] for r in conn.execute("SELECT body FROM chunks WHERE key=? ORDER BY CAST(seq AS INTEGER)", (key,))]
    finally:
        conn.close()
    return {"title": d["title"], "category": d["category"], "source": d["source"], "text": _join_chunks(parts)[:400_000]}


def _join_chunks(parts):
    out = ""
    for p in parts:
        if out:
            ov = out[-OVERLAP:]
            i = p.find(ov[-80:]) if len(ov) >= 80 else -1
            p = p[i + 80:] if i >= 0 else p
        out += ("\n\n" if out else "") + p.strip()
    return out


# ------------------------------------------------------------------ built-in, packs and portal data
def _sources():
    """(key, source, ref, title, category, sig, loader) for everything that is not a manual upload."""
    out = []
    if BUILTIN.is_dir():
        for p in sorted(BUILTIN.glob("*.md")):
            st = p.stat()
            title = p.read_text(encoding="utf-8").split("\n", 1)[0].lstrip("# ").strip() or p.stem
            cat = "certin" if p.stem.startswith("certin") else "policy" if p.stem.startswith("policy") else \
                "portal" if p.stem.startswith("portal") else "playbook"
            out.append(("builtin:" + p.stem, "builtin", p.name, title, cat, f"{st.st_mtime_ns}-{st.st_size}",
                        lambda p=p: p.read_text(encoding="utf-8")))
    try:
        import case_intel
        conn = case_intel.connect()
        try:
            rows = conn.execute("SELECT id, title, sha256, crime_type, summary, notes FROM cases").fetchall()
        finally:
            conn.close()
        store = case_intel._dir() / "files"
        for r in rows:
            fp = store / (r["sha256"] + ".txt.extracted")
            sig = f"{fp.stat().st_mtime_ns if fp.exists() else 0}-{hash((r['title'], r['notes'], r['crime_type']))}"
            out.append((f"case:{r['id']}", "case", r["id"], f"Case #{r['id']}: {r['title']}", "report", sig,
                        lambda r=r, fp=fp: f"{r['title']}\nType of crime: {r['crime_type']}\nSummary: {r['summary']}\n"
                                           f"Analyst notes: {r['notes'] or ''}\n\n" +
                                           (fp.read_text(encoding="utf-8", errors="replace") if fp.exists() else "")))
    except Exception:  # noqa: BLE001 - the library still works without the Case Library
        pass
    try:
        import report_digest
        for p in report_digest._root().iterdir():
            tp = p / "text.txt"
            if p.name.isdigit() and tp.exists():
                rec = report_digest.get(int(p.name)) or {}
                res = rec.get("result") or {}
                title = (rec.get("edits") or {}).get("title") or res.get("title") or rec.get("name") or f"Digest {p.name}"
                out.append((f"digest:{p.name}", "digest", p.name, f"Report: {title}", "report",
                            str(tp.stat().st_mtime_ns), lambda tp=tp: tp.read_text(encoding="utf-8", errors="replace")))
    except Exception:  # noqa: BLE001
        pass
    try:
        import detector
        import history
        for m in history.list_all()[:500]:
            aid = m.get("id")
            if not aid:
                continue
            title = f"Log analysis {m.get('created') or ''}: {', '.join(f.get('name', '') for f in (m.get('files') or [])[:3])}".strip()
            out.append((f"analysis:{aid}", "analysis", aid, title[:200], "log", str(m.get("created") or aid),
                        lambda aid=aid: detector.ai_context(history.load(aid) or {}, max_findings=40)))
    except Exception:  # noqa: BLE001
        pass
    try:
        import case_builder
        for bd in case_builder._root().iterdir():
            if not bd.name.isdigit():
                continue
            outs = [bd / "out" / f"{d}.md" for d in ("forensic_report", "email_report", "case_study")]
            outs = [p for p in outs if p.exists()]
            ev = [p for p in (bd / "evidence").iterdir() if p.is_file() and p.suffix.lower() in TEXT_EVIDENCE] \
                if (bd / "evidence").is_dir() else []
            if not outs and not ev:
                continue
            sig = "-".join(str(p.stat().st_mtime_ns) for p in outs + ev)

            def load(outs=outs, ev=ev):
                parts = [p.read_text(encoding="utf-8", errors="replace") for p in outs]
                for p in ev[:40]:
                    with open(p, "rb") as fh:
                        parts.append(f"# Evidence file {p.name}\n" + fh.read(2_000_000).decode("utf-8", errors="replace"))
                return "\n\n".join(parts)
            out.append((f"build:{bd.name}", "build", bd.name, f"Case Builder #{bd.name}: reports and uploaded evidence",
                        "report", sig, load))
    except Exception:  # noqa: BLE001
        pass
    try:
        import activity
        for m in activity.list_collections():
            sp = activity._dir(m["id"]) / "summary.json"
            if m.get("status") == "done" and sp.exists():
                out.append((f"collection:{m['id']}", "collection", m["id"], f"Endpoint collection {m.get('host') or m['id']} "
                            f"{(m.get('collected') or '')[:10]}", "log", str(sp.stat().st_mtime_ns),
                            lambda sp=sp: collection_text(json.loads(sp.read_text(encoding="utf-8")))))
    except Exception:  # noqa: BLE001
        pass
    try:
        import hunt_api
        import reports_hub
        for c in hunt_api.list_cases()["cases"]:
            cp = hunt_api._case_dir(c["id"]) / "case.json"
            if cp.exists():
                out.append((f"evtx:{c['id']}", "evtx", c["id"], f"EVTX forensic case {c.get('name') or c['id']}", "log",
                            str(cp.stat().st_mtime_ns), lambda cid=c["id"]: reports_hub.evtx_text(cid)))
    except Exception:  # noqa: BLE001
        pass
    try:
        import portal_memory
        out += portal_memory.sources()
        rep = [o for o in out if o[1] in ("case", "build", "evtx", "collection")]
        if rep:
            out.append(portal_memory.inventory_source(str(hash(tuple((o[0], o[5]) for o in rep)))))
    except Exception:  # noqa: BLE001
        pass
    pdir = _dir() / "packs"
    if pdir.is_dir():
        for p in sorted(pdir.glob("*.txt")):
            meta = json.loads((p.with_suffix(".json")).read_text(encoding="utf-8")) if p.with_suffix(".json").exists() else {}
            out.append(("pack:" + p.stem, "pack", p.stem, meta.get("title") or p.stem, "framework",
                        str(p.stat().st_mtime_ns), lambda p=p: p.read_text(encoding="utf-8", errors="replace")))
    return out


def collection_text(s):
    """Plain-text version of an Endpoint Activity summary, for the AI."""
    o, n = s.get("overview") or {}, s.get("network") or {}
    lines = [f"# Endpoint collection of {o.get('hostname')} (collected {o.get('collected_utc')} UTC, case {o.get('case_ref') or '-'})",
             f"Operating system: {o.get('os')} {o.get('os_version')}. Domain status: {o.get('domain_state')} {o.get('domain') or o.get('workgroup') or ''}, "
             f"role {o.get('domain_role')}, logon server {o.get('logon_server')}. Time zone {o.get('timezone')}. Signed-in user {o.get('logged_on_user')}.",
             "", "## What needs attention"] + [f"- [{f['severity']}] {f['area']}: {f['text']}" for f in s.get("flags") or []]
    lines += ["", "## Default routes (traffic path)"] + [f"- via {r.get('next_hop')} on {r.get('interface')}" for r in n.get("default_routes") or []]
    lines += [f"- tracert {t['target']}: " + " -> ".join(h["ip"] for h in t["hops"]) for t in n.get("traceroute") or []]
    lines += ["", "## External connections"] + [f"- {c.get('process')} -> {c.get('remote')} ({c.get('class')}, {c.get('state')})"
                                                  for c in n.get("connections") or [] if c.get("class") in ("external", "suspicious")][:200]
    lines += ["", "## Installed programs"] + [f"- {r['name']} {r.get('version') or ''} installed {r.get('installed') or '?'} {r.get('tag') or ''}"
                                               for r in s.get("installed") or []][:600]
    lines += ["", "## Install / uninstall history"] + [f"- {h.get('time')} {h.get('action')}: {h.get('name')}" for h in s.get("install_history") or []][:400]
    lines += ["", "## Downloads"] + [f"- {d.get('time')} {d.get('file')} from {d.get('url') or d.get('via')} {d.get('tag') or ''}" for d in s.get("downloads") or []][:400]
    lines += ["", "## Programs run"] + [f"- {u.get('time')} {u.get('program')} ({u.get('evidence')}) {u.get('tag') or ''}" for u in s.get("used") or []][:600]
    lines += ["", "## Browser: most visited sites"] + [f"- {x['site']}: {x['visits']} visits, last {x['last']}" for x in (s.get("browser") or {}).get("sites") or []][:150]
    lines += ["", "## Autoruns"] + [f"- {a.get('key')} {a.get('name')}: {a.get('command')} {a.get('tag') or ''}" for a in (s.get("persistence") or {}).get("autoruns") or []][:200]
    lines += ["", "## USB devices"] + [f"- {u.get('device')} ({u.get('id')})" for u in (s.get("usb") or {}).get("devices") or []][:100]
    return "\n".join(str(x) for x in lines)


def sync(force=False):
    """Bring the index up to date with built-in playbooks, packs and portal data (cheap when nothing changed)."""
    with _lock:
        here = str(config_store.DATA_DIR)
        if not force and _synced.get("dir") == here and time.time() - _synced["t"] < 30:
            return 0
        _synced.update(t=time.time(), dir=here)
        conn = connect()
        changed = 0
        try:
            have = {r["key"]: r["sig"] for r in conn.execute("SELECT key, sig FROM docs WHERE source!='upload'")}
            seen = set()
            for key, source, ref, title, cat, sig, loader in _sources():
                seen.add(key)
                if have.get(key) == sig:
                    continue
                try:
                    text = loader()
                except Exception:  # noqa: BLE001 - skip one unreadable item
                    continue
                _index(conn, key, source, ref, title, cat, text or "", sig)
                changed += 1
            for key in set(have) - seen:          # deleted cases / digests / analyses
                conn.execute("DELETE FROM chunks WHERE key=?", (key,))
                conn.execute("DELETE FROM docs WHERE key=?", (key,))
                changed += 1
            conn.commit()
        finally:
            conn.close()
        return changed


# ------------------------------------------------------------------ search
def terms(q):
    words = re.findall(r"[A-Za-z0-9][A-Za-z0-9._:/@\\-]*", q or "")
    out = []
    for w in words:
        w = w.strip("._:-/").lower()
        if len(w) < 2 or w in STOP or w in out:
            continue
        out.append(w)
    return out[:24]


def _fts_query(q):
    ts = terms(q)
    return " OR ".join('"' + t.replace('"', '') + '"' for t in ts) if ts else ""


def search(q, k=8, categories=None, sources=None, keys=None):
    """-> [{key, title, source, category, text, score}] best first."""
    sync()
    fq = _fts_query(q)
    if not fq:
        return []
    where, params = ["chunks MATCH ?"], [fq]
    if categories:
        where.append(f"category IN ({','.join('?' * len(categories))})")
        params += list(categories)
    if sources:
        where.append(f"source IN ({','.join('?' * len(sources))})")
        params += list(sources)
    if keys:
        where.append(f"key IN ({','.join('?' * len(keys))})")
        params += list(keys)
    conn = connect()
    try:
        rows = conn.execute(f"SELECT key, title, source, category, body, bm25(chunks, 4.0, 1.0) AS score FROM chunks "
                            f"WHERE {' AND '.join(where)} ORDER BY score LIMIT ?", params + [k * 3]).fetchall()
    except sqlite3.OperationalError:
        return []
    finally:
        conn.close()
    out, per = [], {}
    for r in rows:                                 # at most 3 excerpts from one document
        if per.get(r["key"], 0) >= 3:
            continue
        per[r["key"]] = per.get(r["key"], 0) + 1
        out.append({"key": r["key"], "title": r["title"], "source": r["source"], "category": r["category"],
                    "text": r["body"], "score": round(-r["score"], 3)})
        if len(out) >= k:
            break
    return out


def policy_hits(q, k=4):
    """Department policy and CERT-In guidance relevant to the question (always given to the AI)."""
    hits = search(q, k, categories=GUIDANCE)
    if not hits:                                    # nothing matched the words: still give the policy headline
        conn = connect()
        try:
            rows = conn.execute("SELECT c.key, c.title, c.source, c.category, c.body FROM chunks c "
                                "WHERE c.category IN ('policy','certin') AND CAST(c.seq AS INTEGER)=0 LIMIT ?", (k,)).fetchall()
        finally:
            conn.close()
        hits = [{"key": r["key"], "title": r["title"], "source": r["source"], "category": r["category"], "text": r["body"],
                 "score": 0} for r in rows]
    return hits


IOC_RX = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b|\b[a-f0-9]{32,64}\b|\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|net|org|in|gov|io|info|ru|cn|xyz|top)\b|"
                    r"\b(?:[A-Z][A-Z0-9]+-){1,3}[A-Z0-9]+\b", re.I)


def log_hits(q, k=12):
    """Imported log events that mention an indicator / host named in the question."""
    try:
        import hunt
    except Exception:  # noqa: BLE001
        return []
    out = []
    for tok in list(dict.fromkeys(IOC_RX.findall(q or "")))[:4]:
        try:
            res = hunt.query(f'"{tok}"', limit=k, seconds=3, count_total=False)
        except Exception:  # noqa: BLE001
            continue
        for r in res.get("rows") or []:
            line = " ".join(f"{c}={r[c]}" for c in ("ts", "host", "source", "user", "src_ip", "dst_ip", "event_id", "message")
                            if r.get(c) not in (None, ""))
            out.append({"key": f"log:{tok}", "title": f"Imported logs matching {tok}", "source": "logs", "category": "log",
                        "text": line[:600], "score": 0})
    return out[:k]


def context(question, k=8, budget=9000, keys=None, with_policy=True, with_logs=True):
    """Excerpts for the AI: [n] numbered, plus the list of sources. -> (text, sources)"""
    hits = search(question, k, keys=keys)
    if with_policy:
        seen = {(h["key"], h["text"][:80]) for h in hits}
        hits += [h for h in policy_hits(question) if (h["key"], h["text"][:80]) not in seen]
    if with_logs and not keys:
        hits += log_hits(question)
    parts, sources, used = [], [], 0
    for h in hits:
        label = CATEGORIES.get(h["category"], h["category"])
        block = f"[{len(sources) + 1}] {h['title']} ({label}, {h['source']}):\n{h['text'].strip()}"
        if used + len(block) > budget:
            block = block[: max(0, budget - used)]
            if len(block) < 200:
                break
        parts.append(block)
        sources.append({"n": len(sources) + 1, "title": h["title"], "category": h["category"], "source": h["source"],
                        "key": h["key"]})
        used += len(block)
    return "\n\n".join(parts), sources


LIBRARY_RULES = """LIBRARY: numbered excerpts from the user's own knowledge library follow (department policy, CERT-In \
advisories, playbooks, frameworks, case reports, report digests, log analyses and imported log events).
- Answer from these excerpts first and cite them like [2]. If they do not contain the answer, say so and then \
answer from your own expertise, marked as general guidance.
- Department policy and CERT-In guidance take precedence: check every recommendation against them, say which \
policy clause or CERT-In point applies, and flag anything in the case that breaks the policy.
- Never invent facts about the user's systems; only the excerpts and logs are evidence."""


def unique_hits(hits):
    """One entry per document: excerpts of the same document are joined, so each source gets one number."""
    out, by = [], {}
    for h in hits:
        if h["key"] in by:
            by[h["key"]]["text"] += "\n" + h["text"]
        else:
            by[h["key"]] = dict(h)
            out.append(by[h["key"]])
    return out


def extractive_answer(question, hits, n=6):
    """Offline answer when the AI engine is not running: the best-matching sentences, with citations."""
    ts = set(terms(question))
    scored = []
    for i, h in enumerate(hits, 1):
        for s in re.split(r"(?<=[.!?])\s+|\n+", h["text"]):
            s = s.strip()
            if 30 <= len(s) <= 500 and s.count("|") < 2:
                w = set(terms(s))
                hit = len(ts & w)
                if hit:
                    scored.append((hit + (0.5 if h["category"] in GUIDANCE else 0), i, s))
    scored.sort(key=lambda x: -x[0])
    lines, seen = [], set()
    for _, i, s in scored:
        if s.lower() in seen:
            continue
        seen.add(s.lower())
        lines.append(f"- {s} [{i}]")
        if len(lines) >= n:
            break
    if not lines:
        return "The library has nothing that matches this question."
    return ("The AI engine is offline, so these are the most relevant passages from your library:\n\n" + "\n".join(lines))


# ------------------------------------------------------------------ listing
def list_docs(source=None, q=None):
    sync()
    conn = connect()
    try:
        sql, params = "SELECT * FROM docs", []
        conds = []
        if source:
            conds.append("source=?")
            params.append(source)
        if q:
            conds.append("(title LIKE ? OR name LIKE ?)")
            params += [f"%{q}%", f"%{q}%"]
        if conds:
            sql += " WHERE " + " AND ".join(conds)
        sql += " ORDER BY CASE source WHEN 'upload' THEN 0 WHEN 'pack' THEN 1 WHEN 'builtin' THEN 2 ELSE 3 END, added DESC LIMIT 2000"
        return [dict(r) for r in conn.execute(sql, params)]
    finally:
        conn.close()


def stats():
    sync()
    conn = connect()
    try:
        by = {r["source"]: {"docs": r["n"], "chunks": r["c"] or 0} for r in
              conn.execute("SELECT source, COUNT(*) n, SUM(chunks) c FROM docs GROUP BY source")}
        cats = {r["category"]: r["n"] for r in conn.execute(
            "SELECT category, COUNT(*) n FROM docs WHERE source IN ('upload','pack','builtin') GROUP BY category")}
    finally:
        conn.close()
    return {"by_source": by, "by_category": cats, "categories": CATEGORIES, "packs": [dict(p, installed=_pack_installed(p["id"]))
                                                                                           for p in PACKS]}


# ------------------------------------------------------------------ knowledge packs (admin, one-time download)
PACKS = [
    {"id": "mitre-attack", "title": "MITRE ATT&CK Enterprise (techniques, detection, mitigations)",
     "url": "https://raw.githubusercontent.com/mitre/cti/master/enterprise-attack/enterprise-attack.json", "size": "~45 MB"},
    {"id": "mitre-attack-ics", "title": "MITRE ATT&CK for ICS (OT / SCADA)",
     "url": "https://raw.githubusercontent.com/mitre/cti/master/ics-attack/ics-attack.json", "size": "~4 MB"},
    {"id": "cisa-kev", "title": "CISA Known Exploited Vulnerabilities catalogue",
     "url": "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json", "size": "~1.5 MB"},
    {"id": "lolbas", "title": "LOLBAS: Windows living-off-the-land binaries and scripts",
     "url": "https://lolbas-project.github.io/api/lolbas.json", "size": "~1 MB"},
    {"id": "nist-800-61r3", "title": "NIST SP 800-61r3: Incident Response Recommendations",
     "url": "https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-61r3.pdf", "size": "~1 MB"},
    {"id": "nist-800-86", "title": "NIST SP 800-86: Integrating Forensic Techniques into Incident Response",
     "url": "https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-86.pdf", "size": "~1 MB"},
    {"id": "certin-directions-2022", "title": "CERT-In Directions 70B (28 April 2022): incident reporting within 6 hours",
     "url": "https://www.cert-in.org.in/PDF/CERT-In_Directions_70B_28.04.2022.pdf", "size": "~0.3 MB"},
]
PACK_HOSTS = sorted({re.sub(r"^https://([^/]+)/.*", r"\1", p["url"]) for p in PACKS})


def _pack_installed(pid):
    return (_dir() / "packs" / (pid + ".txt")).exists()


def import_pack_text(pid, title, text, actor="", note=""):
    d = _dir() / "packs"
    d.mkdir(exist_ok=True)
    (d / (pid + ".txt")).write_text(text, encoding="utf-8")
    (d / (pid + ".json")).write_text(json.dumps({"title": title, "installed": config_store.now_iso(), "note": note}),
                                     encoding="utf-8")
    sync(force=True)
    config_store.audit(actor, "library", "pack", pid, None, {"bytes": len(text)})
    return {"key": "pack:" + pid, "title": title, "category": "framework", "chunks": None}


def _stix_text(bundle, title):
    objs = bundle.get("objects") or []
    by_id = {o.get("id"): o for o in objs}
    mitig = {}
    for o in objs:
        if o.get("type") == "relationship" and o.get("relationship_type") == "mitigates":
            m = by_id.get(o.get("source_ref"))
            if m and not m.get("revoked"):
                mitig.setdefault(o.get("target_ref"), []).append(m.get("name", ""))
    out = [f"# {title}"]
    for o in objs:
        if o.get("type") != "attack-pattern" or o.get("revoked") or o.get("x_mitre_deprecated"):
            continue
        tid = next((r.get("external_id") for r in o.get("external_references") or [] if r.get("source_name", "").startswith("mitre")), "")
        tactics = ", ".join(p.get("phase_name", "") for p in o.get("kill_chain_phases") or [])
        desc = re.sub(r"\(Citation:[^)]*\)", "", o.get("description") or "")
        det = re.sub(r"\(Citation:[^)]*\)", "", o.get("x_mitre_detection") or "")
        out.append(f"## {tid} {o.get('name', '')}\nTactics: {tactics}\nPlatforms: {', '.join(o.get('x_mitre_platforms') or [])}\n"
                   f"Data sources: {', '.join(o.get('x_mitre_data_sources') or [])}\n\n{desc.strip()}\n\n"
                   + (f"Detection: {det.strip()}\n\n" if det.strip() else "")
                   + (f"Mitigations: {', '.join(sorted(set(mitig.get(o['id'], []))))}\n" if mitig.get(o["id"]) else ""))
    for o in objs:
        if o.get("type") == "intrusion-set" and not o.get("revoked"):
            out.append(f"## Threat group {o.get('name', '')} (aliases: {', '.join(o.get('aliases') or [])})\n"
                       + re.sub(r"\(Citation:[^)]*\)", "", o.get("description") or "").strip())
    return "\n\n".join(out)


def _kev_text(d):
    out = [f"# CISA Known Exploited Vulnerabilities ({d.get('catalogVersion', '')}, {d.get('count', '')} entries)"]
    for v in d.get("vulnerabilities") or []:
        out.append(f"## {v.get('cveID')} {v.get('vendorProject')} {v.get('product')}: {v.get('vulnerabilityName')}\n"
                   f"Added {v.get('dateAdded')}; due {v.get('dueDate')}; ransomware use: {v.get('knownRansomwareCampaignUse')}\n"
                   f"{v.get('shortDescription', '')}\nRequired action: {v.get('requiredAction', '')}")
    return "\n\n".join(out)


def _lolbas_text(items):
    out = ["# LOLBAS - Windows living-off-the-land binaries, scripts and libraries"]
    for it in items:
        cmds = "\n".join(f"- {c.get('Category', '')}: {c.get('Description', '')} `{c.get('Command', '')}` ({c.get('MitreID', '')})"
                         for c in (it.get("Commands") or [])[:8])
        det = "; ".join(str(x.get("Sigma") or x.get("IOC") or x.get("Elastic") or "") for x in it.get("Detection") or [] if isinstance(x, dict))[:600]
        out.append(f"## {it.get('Name')} ({it.get('Description', '')})\nPaths: {', '.join(p.get('Path', '') for p in it.get('Full_Path') or [])[:400]}\n"
                   f"{cmds}\nDetection: {det}")
    return "\n\n".join(out)


def _pack_from_json(data, name):
    if not name.lower().endswith(".json") or len(data) < 50:
        return None
    try:
        d = json.loads(data)
    except ValueError:
        return None
    if isinstance(d, dict) and d.get("type") == "bundle":
        ics = any((o.get("x_mitre_domains") or [""])[0] == "ics-attack" for o in (d.get("objects") or [])[:50])
        pid, t = ("mitre-attack-ics", "MITRE ATT&CK for ICS") if ics else ("mitre-attack", "MITRE ATT&CK Enterprise")
        return {"id": pid, "title": t, "text": _stix_text(d, t)}
    if isinstance(d, dict) and "vulnerabilities" in d and "catalogVersion" in d:
        return {"id": "cisa-kev", "title": "CISA Known Exploited Vulnerabilities catalogue", "text": _kev_text(d)}
    if isinstance(d, list) and d and isinstance(d[0], dict) and "Commands" in d[0] and "Name" in d[0]:
        return {"id": "lolbas", "title": "LOLBAS: Windows living-off-the-land binaries and scripts", "text": _lolbas_text(d)}
    return None


_jobs = {}


def pack_status():
    return dict(_jobs)


def download_pack(pid, actor="", cfg=None):
    """Download one knowledge pack in the background (administrator action, internet exception)."""
    pack = next((p for p in PACKS if p["id"] == pid), None)
    if not pack:
        raise ValueError("unknown knowledge pack")
    if _jobs.get(pid, {}).get("state") == "running":
        raise ValueError("this pack is already downloading")
    _jobs[pid] = {"state": "running", "started": config_store.now_iso(), "error": ""}

    def run():
        import urllib.request
        try:
            req = urllib.request.Request(pack["url"], headers={"User-Agent": "SOC-portal-knowledge-pack/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r:   # honours HTTPS_PROXY (corporate proxy)
                data = r.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise ValueError("the download is too large")
            name = pack["url"].rsplit("/", 1)[-1]
            info = _pack_from_json(data, name)
            if info:
                text = info["text"]
            else:
                import report_digest
                text = report_digest.read(data, name, cfg)["text"]
            import_pack_text(pid, pack["title"], text, actor, note=pack["url"])
            _jobs[pid] = {"state": "done", "finished": config_store.now_iso(), "error": ""}
        except Exception as e:  # noqa: BLE001 - shown to the admin
            _jobs[pid] = {"state": "error", "error": f"{type(e).__name__}: {e}"[:300]}
    threading.Thread(target=run, daemon=True, name="pack-" + pid).start()
    return _jobs[pid]
