"""Report Digest: any report (PDF, Word, Excel, PowerPoint, images, handwritten notes) -> a conclusion, a short
report and a one-page handy report, as a branded Word (.docx) file.

Everything runs on this machine:
  * reading     - PDF text layer / OCR (Tesseract), .docx .xlsx .pptx .odt .ods .csv .rtf .html .txt (stdlib),
                  old .doc / .xls / .ppt through LibreOffice or catdoc when installed
  * analysis    - sentence ranking, findings, recommendations, numbers, dates, risk, ATT&CK and indicators
                  (case_intel.extract), spreadsheet column statistics
  * writing     - local AI (Ollama / LM Studio) when reachable; every AI sentence that names a number, date, IP,
                  domain, hash or ID not found in the source is removed. Without AI the rules text is used.
The analyst can correct the extracted text (handwriting OCR), edit every section and finalise before download.
Data is kept in data/digests/<id>/ (git-ignored).
"""
import csv
import io
import json
import math
import re
import shutil
import subprocess
import tempfile
import threading
import time
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

import config_store

MAX_BYTES = 150 * 1024 * 1024
MAX_TEXT = 3_000_000
DOC_EXT = (".pdf", ".docx", ".doc", ".docm", ".odt", ".rtf", ".xlsx", ".xlsm", ".xls", ".ods", ".csv", ".tsv",
           ".pptx", ".ppt", ".odp", ".txt", ".md", ".log", ".json", ".html", ".htm", ".png", ".jpg", ".jpeg",
           ".tif", ".tiff", ".bmp", ".webp", ".gif")
PARTS = {"brief": "Report digest", "conclusion": "Conclusion", "short": "Short report", "handy": "Handy report"}

_lock = threading.RLock()
_queue = []
_worker = None
_live = {}          # id -> in-memory progress for running jobs


class DigestError(ValueError):
    pass


# ====================================================================== storage

def _root():
    d = config_store.DATA_DIR / "digests"
    d.mkdir(parents=True, exist_ok=True)
    try:
        d.chmod(0o700)
    except OSError:
        pass
    return d


def _dir(did):
    return _root() / str(int(did))


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def _save(did, rec):
    if not _dir(did).is_dir():      # deleted while running
        return
    p = _dir(did) / "digest.json"
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
    tmp.replace(p)


def _load(did):
    try:
        return json.loads((_dir(did) / "digest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _next_id():
    ids = [int(p.name) for p in _root().iterdir() if p.is_dir() and p.name.isdigit()]
    return (max(ids) + 1) if ids else 1


# ====================================================================== readers

def _xml(data):
    return ET.fromstring(data)


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _col_index(ref):
    letters = re.match(r"[A-Z]+", ref or "")
    n = 0
    for ch in (letters.group(0) if letters else "A"):
        n = n * 26 + ord(ch) - 64
    return n - 1


def xlsx_rows(data, max_rows=20000, max_cols=60):
    """.xlsx -> [(sheet name, [[cell, ...], ...])], stdlib only."""
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as e:
        raise DigestError("not a readable .xlsx file") from e
    with z:
        if sum(i.file_size for i in z.infolist()) > 400 * 1024 * 1024:
            raise DigestError("the workbook is too large")
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in _xml(z.read("xl/sharedStrings.xml")):
                shared.append("".join(t.text or "" for t in si.iter() if _local(t.tag) == "t"))
        rels = {}
        if "xl/_rels/workbook.xml.rels" in z.namelist():
            for r in _xml(z.read("xl/_rels/workbook.xml.rels")):
                tgt = r.get("Target", "")
                rels[r.get("Id")] = tgt.lstrip("/") if tgt.startswith("/") else "xl/" + tgt
        sheets = []
        wb = _xml(z.read("xl/workbook.xml"))
        for s in wb.iter():
            if _local(s.tag) != "sheet":
                continue
            rid = next((v for k, v in s.attrib.items() if k.endswith("}id")), None)
            path = rels.get(rid) or f"xl/worksheets/sheet{len(sheets) + 1}.xml"
            if path not in z.namelist():
                continue
            rows = []
            for row in _xml(z.read(path)).iter():
                if _local(row.tag) != "row":
                    continue
                cells = {}
                for c in row:
                    if _local(c.tag) != "c":
                        continue
                    i = _col_index(c.get("r"))
                    if i >= max_cols:
                        continue
                    t, v = c.get("t"), None
                    for ch in c:
                        if _local(ch.tag) == "v":
                            v = ch.text
                        elif _local(ch.tag) == "is":
                            v = "".join(x.text or "" for x in ch.iter() if _local(x.tag) == "t")
                    if t == "s" and v is not None:
                        try:
                            v = shared[int(v)]
                        except (ValueError, IndexError):
                            v = ""
                    elif t == "b":
                        v = "TRUE" if v == "1" else "FALSE"
                    elif v is not None and re.fullmatch(r"-?\d+\.0+", v):
                        v = v.split(".")[0]
                    if v not in (None, ""):
                        cells[i] = str(v).strip()
                if cells:
                    rows.append([cells.get(i, "") for i in range(max(cells) + 1)])
                if len(rows) >= max_rows:
                    break
            sheets.append((s.get("name") or f"Sheet{len(sheets) + 1}", rows))
    return sheets


def ods_rows(data, max_rows=20000, max_cols=60):
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            root = _xml(z.read("content.xml"))
    except (zipfile.BadZipFile, KeyError) as e:
        raise DigestError("not a readable .ods file") from e
    sheets = []
    for tbl in root.iter():
        if _local(tbl.tag) != "table":
            continue
        rows = []
        for row in tbl.iter():
            if _local(row.tag) != "table-row":
                continue
            cells = []
            for c in row:
                if _local(c.tag) not in ("table-cell", "covered-table-cell"):
                    continue
                rep = min(int(next((v for k, v in c.attrib.items() if k.endswith("number-columns-repeated")), 1)), max_cols)
                txt = "\n".join("".join(p.itertext()) for p in c if _local(p.tag) == "p").strip()
                cells.extend([txt] * rep)
            while cells and not cells[-1]:
                cells.pop()
            if cells:
                rows.append(cells[:max_cols])
            if len(rows) >= max_rows:
                break
        sheets.append((next((v for k, v in tbl.attrib.items() if k.endswith("}name")), "Sheet"), rows))
    return sheets


def csv_rows(data, name):
    raw = data.decode("utf-8-sig", "replace")
    try:
        dialect = csv.Sniffer().sniff(raw[:5000], delimiters=",;\t|")
    except csv.Error:
        dialect = "excel-tab" if name.lower().endswith(".tsv") else "excel"
    rows = [[c.strip() for c in r] for r in csv.reader(io.StringIO(raw), dialect)]
    return [(Path(name).stem, [r for r in rows if any(r)][:20000])]


def _zip_text(data, member_rx, para_tags, name):
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as e:
        raise DigestError(f"not a readable {name} file") from e
    with z:
        names = sorted((n for n in z.namelist() if re.fullmatch(member_rx, n)),
                       key=lambda n: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", n)])
        out = []
        for i, n in enumerate(names):
            root = _xml(z.read(n))
            if name == ".pptx":
                out.append(f"\n[Slide {i + 1}]")
            for el in root.iter():
                if _local(el.tag) in para_tags:
                    t = "".join(el.itertext()).strip()
                    if t:
                        out.append(t)
    return "\n".join(out)


def rtf_to_text(raw):
    raw = re.sub(r"\\par[d]?\b", "\n", raw)
    raw = re.sub(r"\\'([0-9a-f]{2})", lambda m: bytes.fromhex(m.group(1)).decode("latin-1"), raw)
    raw = re.sub(r"\{\\\*[^{}]*\}|\\[a-z]+-?\d* ?|[{}]", "", raw)
    return raw


def _convert(data, name, target):
    """Old binary Office files -> text through LibreOffice (preferred) or catdoc / xls2csv."""
    low = name.lower()
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / ("in" + Path(low).suffix)
        src.write_bytes(data)
        office = shutil.which("soffice") or shutil.which("libreoffice")
        if office:
            try:
                subprocess.run([office, "--headless", "--norestore", f"-env:UserInstallation=file://{td}/profile",
                                "--convert-to", target, "--outdir", td, str(src)], capture_output=True, timeout=180)
            except subprocess.TimeoutExpired:
                pass
            out = Path(td) / ("in." + target)
            if out.is_file():
                return out.read_bytes(), "libreoffice"
        tool = {"docx": "catdoc", "xlsx": "xls2csv", "pptx": "catppt"}[target]
        if shutil.which(tool):
            try:
                r = subprocess.run([tool, str(src)], capture_output=True, timeout=120)
                if r.stdout.strip():
                    return r.stdout, tool
            except subprocess.TimeoutExpired:
                pass
    raise DigestError(f"{Path(low).suffix} files need LibreOffice or catdoc on the server: run "
                      f"'sudo ./scripts/install-tools.sh --office' (or save the file as .{target[:4]} and upload again)")


def sheet_text(sheets):
    out = []
    for name, rows in sheets:
        out.append(f"[Sheet: {name}]")
        out.extend(" | ".join(c for c in r) for r in rows)
    return "\n".join(out)


def read(data, name, cfg=None, progress=None):
    """-> dict(text, kind, method, title, sheets, ocr) or DigestError."""
    import case_intel
    if len(data) > MAX_BYTES:
        raise DigestError(f"the file is larger than {MAX_BYTES // 1024 // 1024} MB")
    low = name.lower()
    ext = Path(low).suffix
    zipped = data[:2] == b"PK"
    sheets, title = None, ""
    if ext in (".xlsx", ".xlsm") and zipped:
        sheets, kind, method = xlsx_rows(data), "spreadsheet", "xlsx"
    elif ext == ".ods" and zipped:
        sheets, kind, method = ods_rows(data), "spreadsheet", "ods"
    elif ext in (".csv", ".tsv"):
        sheets, kind, method = csv_rows(data, name), "spreadsheet", "csv"
    elif ext == ".xls":
        conv, method = _convert(data, name, "xlsx")
        if conv[:2] == b"PK":
            sheets = xlsx_rows(conv)
        else:
            sheets = csv_rows(conv, name)
        kind, method = "spreadsheet", f"xls ({method})"
    elif ext in (".docx", ".docm") and zipped:
        return _done(case_intel.docx_to_text(data), "word", "docx", "", None)
    elif ext in (".doc", ".docm"):
        conv, method = _convert(data, name, "docx")
        text = case_intel.docx_to_text(conv) if conv[:2] == b"PK" else conv.decode("utf-8", "replace")
        return _done(text, "word", f"doc ({method})", "", None)
    elif ext in (".pptx",) and zipped:
        return _done(_zip_text(data, r"ppt/slides/slide\d+\.xml", {"p"}, ".pptx"), "slides", "pptx", "", None)
    elif ext in (".ppt", ".odp"):
        conv, method = _convert(data, name, "pptx")
        text = _zip_text(conv, r"ppt/slides/slide\d+\.xml", {"p"}, ".pptx") if conv[:2] == b"PK" else \
            conv.decode("utf-8", "replace")
        return _done(text, "slides", f"{ext[1:]} ({method})", "", None)
    elif ext == ".odt" and zipped:
        return _done(_zip_text(data, r"content\.xml", {"p", "h"}, ".odt"), "word", "odt", "", None)
    elif ext == ".rtf" or data[:5] == b"{\\rtf":
        return _done(rtf_to_text(data.decode("latin-1", "replace")), "word", "rtf", "", None)
    else:
        try:
            text, title, kind, method = case_intel.to_text(data, name, cfg, progress)
        except ValueError as e:
            raise DigestError(str(e)) from e
        kind = {"docx": "word"}.get(kind, kind)
        return _done(text, kind, method, title, None)
    if not any(rows for _, rows in sheets):
        raise DigestError("the spreadsheet is empty")
    return _done(sheet_text(sheets), kind, method, title, sheets)


HEADISH = re.compile(r"^\s*(?:[\-•*·▪●○]|\(?[0-9ivxIVX]{1,4}[.)]|[0-9]{1,2}(?:\.[0-9]{1,2})+\.?|[A-Z][.)])\s+|^\s*\[(?:Sheet|Slide)")


def unwrap(text):
    """Join lines that a PDF / OCR layout broke in the middle of a sentence."""
    lines = text.replace("\r", "").split("\n")
    widths = sorted(len(x.strip()) for x in lines if len(x.strip()) > 20)
    wide = widths[int(len(widths) * 0.9)] if widths else 80
    out = []
    for ln in lines:
        cur = ln.strip()
        if out and cur and out[-1]:
            prev = out[-1]
            ends = prev.rstrip()[-1:]
            joinable = (ends not in ".!?:;|" and not HEADISH.match(cur) and " | " not in prev and
                        (len(prev) >= 0.8 * wide or cur[:1].islower() or ends in ",(-–&/"))
            if joinable and not (len(prev) < 40 and cur[:1].isupper() and not ends in ",(-–&/"):
                out[-1] = (prev[:-1] if prev.endswith("-") and cur[:1].islower() else prev + " ") + cur
                continue
        out.append(cur)
    return "\n".join(out)


def _done(text, kind, method, title, sheets):
    text = (text or "")[:MAX_TEXT]
    if kind in ("pdf", "image") or re.search(r"ocr|catdoc|catppt", method or ""):
        text = unwrap(text)
    if len(text.strip()) < 20:
        raise DigestError("no readable text was found in this file")
    return {"text": text, "kind": kind, "method": method, "title": title, "sheets": sheets,
            "ocr": "ocr" in (method or "")}


def ocr_quality(text):
    """Share of words that look like real words (OCR of handwriting is often poor)."""
    words = re.findall(r"\S+", text)
    if not words:
        return 0.0
    good = sum(1 for w in words if re.fullmatch(r"[A-Za-z\u0900-\u097F][a-z\u0900-\u097F'’-]*[.,;:!?)]*|\(?\d[\d.,:/%-]*\)?[.,;:]*|"
                                                 r"[A-Z]{2,}[\d-]*[.,;:]?", w))
    return round(good / len(words), 2)


# ====================================================================== analysis

STOP = set("""a an the and or but if of to in on at by for with from as is are was were be been being this that these
those it its into over under than then so such not no nor can could may might must shall should will would do does did
done has have had having he she they we you i our your their his her them us there here which who whom whose what when
where why how all any each few more most other some own same only very also per via about above after again against
before below between both during further once out up down off same too s t just don now page report table figure
annexure annex section chapter""".split())
FIND_RX = re.compile(r"\b(found|identified|observed|detected|discovered|confirmed|revealed|shows?|indicat|vulnerab|"
                     r"compromis|breach|exploit|unauthori[sz]ed|malicious|malware|ransomware|phishing|exposed|leak|"
                     r"misconfig|weak|outdated|unpatched|missing|failed|critical|high risk|non[- ]?complian|gap|issue|"
                     r"incident|attack|loss|fraud|deficien|violation|default (?:password|credential)|open port)", re.I)
REC_RX = re.compile(r"\b(recommend|should|must|advised?|ensure|implement|patch|upgrade|update|disable|enable|"
                    r"restrict|block|rotate|reset|enforce|apply|review|remove|isolate|harden|deploy|configure|train|"
                    r"monitor|back ?up (?:the|all|daily)|segment|mitigat|remediat|need to|required to)\b", re.I)
ACTION_LINE = re.compile(r"^\s*(?:actions?|to ?do|next steps?|recommendations?|remedy|fix)\s*[:\-–]\s*(.{8,})", re.I)
NUM_RX = re.compile(r"\b\d[\d,]*(?:\.\d+)?\s*(?:%|percent|per cent|lakh|crore|million|billion|rs\.?|inr|usd|\$|"
                    r"hosts?|systems?|servers?|users?|accounts?|devices?|machines?|endpoints?|vulnerabilit\w*|"
                    r"findings?|issues?|incidents?|alerts?|events?|records?|files?|emails?|ips?|domains?|days?|hours?|"
                    r"critical|high|medium|low)\b|(?:rs\.?|inr|₹|\$)\s?\d[\d,]*", re.I)
CONC_HEAD = re.compile(r"conclusion|summary|executive|overall|verdict|opinion|key takeaway|outcome|result", re.I)
FINAL_HEAD = re.compile(r"conclu|verdict|opinion|final|way ahead|overall assessment|key takeaway", re.I)
SUM_HEAD = re.compile(r"summary|executive|overview|abstract|synopsis|highlights", re.I)
SKIP_HEAD = re.compile(r"scope|method|introduction|background|about|objective|approach|disclaimer|contents|"
                       r"document control|revision|distribution|glossary|abbreviation|reference|annex|appendix", re.I)
TITLED_RX = re.compile(r"^(?:[\dA-Z]{1,3}(?:\.\d{1,3}){0,3}[.)]?\s+)?(?:(?:finding|issue|observation|vuln\w*)\s*"
                       r"(?:no\.?\s*)?[#:]?\s*\d*\s*[:.\-–]\s*)?(.{4,110}?)\s*[\[(\-–:|]\s*"
                       r"(critical|high|medium|moderate|low|informational|info)\s*(?:risk|severity)?\s*[\])]?\s*$", re.I)
SCOPE_RX = re.compile(r"\b(?:was|were|has been|have been) (?:carried out|conducted|performed|undertaken|done)\b|"
                      r"\bin scope\b|\bthe scope\b|\bthis (?:report|document) (?:describes|presents|covers)\b", re.I)
SEV_COUNT_RX = re.compile(r"(\d[\d,]*)\s+(critical|high|medium|moderate|low)\b", re.I)
REC_HEAD = re.compile(r"recommend|remediat|mitigat|action|way forward|next step|suggest|countermeasure", re.I)
FIND_HEAD = re.compile(r"finding|observation|issue|vulnerab|gap|analysis|detail|incident|evidence|result", re.I)
SEV_WORDS = ("critical", "high", "medium", "low", "info")
DOC_TYPES = [
    ("VAPT / vulnerability assessment report", r"vapt|penetration test|pen[- ]?test|vulnerability assessment|cvss|owasp"),
    ("Incident / forensic report", r"incident response|forensic|compromis|breach|ransomware|root cause|chain of custody"),
    ("Security audit / compliance report", r"\baudit\b|compliance|iso ?27001|cert-in guideline|non[- ]?conformit|control objective"),
    ("Threat advisory / intelligence report", r"advisory|threat actor|campaign|indicators of compromise|\biocs?\b|apt\d*"),
    ("SOC / log analysis report", r"\bsiem\b|log analysis|alerts?|event id|\bsoc\b|correlation"),
    ("Cyber crime / fraud complaint", r"complaint|fir\b|victim|fraud|cyber ?crime|police|it act"),
    ("Policy / SOP document", r"\bpolicy\b|procedure|\bsop\b|guideline|responsibilit"),
]


def _clean_lines(text):
    import case_intel
    lines = case_intel._sentences(text.replace("\r", ""))
    rep = Counter(ln for ln in lines if len(ln) < 120)
    return [ln for ln in lines if rep.get(ln, 0) < 3]


def _words(s):
    return [w for w in re.findall(r"[a-z\u0900-\u097F][a-z0-9\u0900-\u097F'-]{2,}", s.lower()) if w not in STOP]


def _sentence_ok(s):
    letters = sum(ch.isalpha() for ch in s)
    n = len(s.split())
    return 35 <= len(s) <= 450 and letters >= 0.55 * len(s) and n >= 6 and " | " not in s and \
        (s.rstrip()[-1:] in ".!?:;)\"”'" or n >= 14)


def _tidy(s, limit=320):
    s = re.sub(r"\s+", " ", s).strip(" -•·\t")
    s = re.sub(r"^\*(?!\*)\s*", "", s)
    s = re.sub(r"^\(?[0-9ivx]{1,4}[.)]\s+", "", s, flags=re.I)
    if len(s) > limit:
        cut = s[:limit].rsplit(" ", 1)[0]
        s = cut.rstrip(",;:") + "…"
    return s[:1].upper() + s[1:] if s else s


def _dedupe(items, limit):
    out, seen = [], []
    for s in items:
        ws = set(_words(s))
        if not ws or any(len(ws & o) / max(1, len(ws | o)) > 0.6 for o in seen):
            continue
        seen.append(ws)
        out.append(s)
        if len(out) >= limit:
            break
    return out


def rank(sections):
    """[(heading, line)] -> [(score, index, line, heading)] for prose sentences."""
    cand = [(i, h, ln) for i, (h, ln) in enumerate(sections) if _sentence_ok(ln)]
    freq = Counter(w for _, _, ln in cand for w in set(_words(ln)))
    n = max(1, len(cand))
    out = []
    for k, (i, h, ln) in enumerate(cand):
        ws = _words(ln)
        if not ws:
            continue
        base = sum(math.log(1 + freq[w]) for w in set(ws)) / (len(set(ws)) ** 0.6)
        boost = 1.0
        if CONC_HEAD.search(h or ""):
            boost += 0.8
        if FIND_RX.search(ln):
            boost += 0.35
        if NUM_RX.search(ln):
            boost += 0.2
        boost += 0.3 * (1 - k / n)                     # earlier sentences carry the story
        out.append((base * boost, i, ln, h))
    out.sort(reverse=True)
    return out


def sheet_stats(sheets):
    """Per sheet: header, rows, and counts for status / severity style columns, totals for numbers."""
    out = []
    for name, rows in sheets or []:
        if not rows:
            continue
        hi = next((i for i, r in enumerate(rows[:15]) if sum(1 for c in r if c) >= 2), 0)
        header = [c or f"Column {i + 1}" for i, c in enumerate(rows[hi])]
        body = [r for r in rows[hi + 1:] if any(r)]
        cols = []
        for ci, h in enumerate(header[:40]):
            vals = [r[ci] for r in body if ci < len(r) and r[ci]]
            if not vals:
                continue
            nums = []
            for v in vals:
                try:
                    nums.append(float(v.replace(",", "")))
                except ValueError:
                    pass
            col = {"name": h[:60], "filled": len(vals)}
            distinct = Counter(v[:60] for v in vals)
            keyish = re.search(r"sever|risk|status|priority|impact|categor|type|state|result|owner|rating|level|"
                               r"criticality|compliance|closed|open", h, re.I)
            if len(nums) >= 0.8 * len(vals) and not keyish:
                col.update({"sum": round(sum(nums), 2), "min": min(nums), "max": max(nums)})
            elif len(distinct) <= 12 and (keyish or len(vals) >= 2 * len(distinct)):
                col["counts"] = distinct.most_common(12)
                col["key"] = bool(keyish)
            cols.append(col)
        out.append({"sheet": name, "header": header[:40], "rows": len(body), "columns": cols})
    return out


def _sheet_sentences(stats):
    out = []
    for s in stats:
        bits = []
        for c in s["columns"]:
            if c.get("counts") and c.get("key"):
                bits.append(f"{c['name']}: " + ", ".join(f"{v} {n}" for v, n in c["counts"][:8]))
        for c in s["columns"]:
            if "sum" in c and len(bits) < 6:
                bits.append(f"{c['name']} total {c['sum']:,.10g} (range {c['min']:,.10g}–{c['max']:,.10g})")
        out.append(f"Sheet '{s['sheet']}' has {s['rows']:,} rows and {len(s['header'])} columns"
                   + (f". {'; '.join(bits)}." if bits else "."))
    return out


def _sheet_findings(sheets, stats):
    """Rows of a findings tracker -> ('ID — Finding (Critical, Open)', remediation lines, open-items sentence)."""
    order = {k: i for i, k in enumerate(SEV_WORDS)}
    found, fixes, note = [], [], ""
    for (name, rows), st in zip([s for s in sheets if s[1]], stats):
        hdr = [h.lower() for h in st["header"]]
        hi = next((i for i, r in enumerate(rows[:15]) if sum(1 for c in r if c) >= 2), 0)
        body = [r for r in rows[hi + 1:] if any(r)]

        def col(rx):
            return next((i for i, h in enumerate(hdr) if re.search(rx, h)), None)
        sev_c = col(r"sever|risk rating|^risk$|criticality|priority|rating")
        title_c = col(r"finding|title|issue|vulnerab|observation|name|subject|description|summary")
        stat_c = col(r"status|state|closed|open")
        id_c = col(r"^id$|^#$|^s\.? ?no|ref|^no\.?$")
        fix_c = col(r"recommend|remediat|mitigat|action|fix|solution")
        if title_c is None or sev_c is None:
            continue

        def cell(r, c):
            return r[c].strip() if c is not None and c < len(r) else ""

        def sev_of(r):
            v = cell(r, sev_c).lower()
            return next((w for w in SEV_WORDS if v.startswith(w)), "info")
        ranked = sorted(body, key=lambda r: (order[sev_of(r)], 0 if re.search(r"open|pending|progress|new", cell(r, stat_c), re.I)
                                             or stat_c is None else 1))
        for r in ranked[:8]:
            st_txt = cell(r, stat_c)
            found.append((f"{cell(r, id_c)} — " if cell(r, id_c) else "") + f"**{cell(r, title_c)[:120]}** "
                         f"({sev_of(r).title()}{', ' + st_txt if st_txt else ''})")
            if cell(r, fix_c):
                fixes.append(_tidy(f"{cell(r, title_c)[:60]}: {cell(r, fix_c)}", 220))
        if stat_c is not None:
            opn = [r for r in body if re.search(r"open|pending|progress|new|not ?fixed|unresolved", cell(r, stat_c), re.I)]
            crit = sum(1 for r in opn if sev_of(r) in ("critical", "high"))
            note = (f"{len(opn)} of {len(body)} items in '{name}' are still open"
                    + (f", including {crit} critical / high" if crit else "") + ".")
        break
    return found, fixes, note


def _severity_counts(text, stats, titled=None):
    counts = Counter()
    # 1. the author's own totals: "14 vulnerabilities: 2 critical, 4 high, 5 medium and 3 low"
    best = Counter()
    for m_line in re.finditer(r"[^\n.]*\b\d[\d,]*\s+(?:critical|high)\b[^\n.]*", text[:400000], re.I):
        c = Counter()
        for n, w in SEV_COUNT_RX.findall(m_line.group(0)):
            c["medium" if w.lower() == "moderate" else w.lower()] += int(n.replace(",", ""))
        if len(c) >= 2 and sum(c.values()) > sum(best.values()):
            best = c
    if best:
        return dict(best)
    # 2. titled findings "SQL injection (Critical)"
    if titled:
        return dict(Counter(t["severity"] for t in titled))
    for s in stats or []:
        for c in s["columns"]:
            if c.get("counts") and re.search(r"sever|risk|rating|priority|criticality|impact", c["name"], re.I):
                for v, n in c["counts"]:
                    lv = v.strip().lower()
                    for w in SEV_WORDS:
                        if lv.startswith(w):
                            counts[w] += n
    if not counts:
        for w in SEV_WORDS[:4]:
            counts[w] = len(re.findall(rf"\b{w}\b\s*(?:risk|severity|impact|priority|finding|vulnerab)", text, re.I))
    return {k: v for k, v in counts.items() if v}


def _doc_type(text, kind, is_ocr, quality):
    if kind == "spreadsheet":
        base = "Spreadsheet / tracker"
    elif kind == "slides":
        base = "Presentation"
    else:
        base = ""
    low = text[:200000].lower()
    best = max(DOC_TYPES, key=lambda t: len(re.findall(t[1], low)))
    if len(re.findall(best[1], low)) >= 2:
        base = f"{best[0]}" + (f" ({base.lower()})" if base else "")
    if is_ocr and kind == "image":
        base = (base or "Scanned note / image") + (" — handwritten or poor scan" if quality < 0.7 else "")
    return base or "General report"


def analyse(text, name, kind="text", sheets=None, is_ocr=False, title_hint=""):
    """Rules-only digest of the text. -> dict of sections."""
    import case_intel
    lines = _clean_lines(text)
    sections = case_intel._sections(lines)
    intel = case_intel.extract(text, title_hint, name)
    stats = sheet_stats(sheets) if sheets else []
    quality = ocr_quality(text) if is_ocr else 1.0
    ranked = rank(sections)
    words = len(re.findall(r"\S+", text))

    # conclusion / summary sentences the author already wrote
    own_final = [ln for h, ln in sections if h and FINAL_HEAD.search(h) and _sentence_ok(ln)]
    own_sum = [ln for h, ln in sections if h and SUM_HEAD.search(h) and not FINAL_HEAD.search(h) and _sentence_ok(ln)]
    own = own_final + own_sum
    body_ranked = [r for r in ranked if not (r[3] and SKIP_HEAD.search(r[3]))]
    overview = [ln for _, _, ln, _ in sorted(body_ranked[:12], key=lambda x: x[1])]
    overview = _dedupe([_tidy(s) for s in (own_sum[:4] + overview)], 6)

    # titled findings ("3.1 SQL Injection (Critical)") with the sentence that follows each title
    titled = []
    for i, (h, ln) in enumerate(sections):
        m = TITLED_RX.match(ln)
        if not m or len(ln) > 140 or (h and SKIP_HEAD.search(h)):
            continue
        sev = m.group(2).lower()
        sev = {"moderate": "medium", "informational": "info"}.get(sev, sev)
        nxt = next((x for _, x in sections[i + 1:i + 3] if _sentence_ok(x) and not TITLED_RX.match(x)), "")
        titled.append({"title": _tidy(m.group(1), 110).rstrip(" -–:"), "severity": sev, "detail": _tidy(nxt, 220)})
    order = {k: i for i, k in enumerate(SEV_WORDS)}
    titled_sorted = sorted(titled, key=lambda t: order.get(t["severity"], 9))
    findings = [f"**{t['title']}** ({t['severity'].title()})" + (f" — {t['detail']}" if t["detail"] else "")
                for t in titled_sorted]
    pool = [ln for s, i, ln, h in body_ranked if FIND_RX.search(ln) and not REC_RX.search(ln) and not SCOPE_RX.search(ln)
            and not (h and FINAL_HEAD.search(h))]
    pool += [ln for h, ln in sections if h and FIND_HEAD.search(h) and not SKIP_HEAD.search(h) and _sentence_ok(ln)
             and not REC_RX.search(ln)]
    extra = _dedupe([_tidy(s, 260) for s in pool], 2 if len(titled) >= 3 else 8)
    findings = _dedupe(findings + extra, 8 if len(titled) < 8 else 10)

    recs = [ACTION_LINE.match(ln).group(1) for _, ln in sections if ACTION_LINE.match(ln)]
    recs += [ln for h, ln in sections if h and REC_HEAD.search(h) and len(ln) >= 25 and not REC_HEAD.fullmatch(ln.strip(" :"))]
    recs += [r for r in intel.get("recommendations", [])]
    recs += [ln for s, i, ln, h in ranked if REC_RX.search(ln)]
    recs = _dedupe([_tidy(s, 240) for s in recs if len(s.split()) >= 4], 8)

    numbers = _dedupe([_tidy(ln, 220) for s, i, ln, h in ranked if NUM_RX.search(ln)], 6)
    sheet_lines = _sheet_sentences(stats)
    rows_f, rows_r, open_note = _sheet_findings(sheets, stats) if sheets else ([], [], "")
    if rows_f:
        findings = _dedupe(rows_f + findings, 10)
    if rows_r:
        recs = _dedupe(rows_r + recs, 8)
    if rows_f and not recs:
        urgent = [re.sub(r"[*]", "", f).split(" (")[0] for f in rows_f
                  if re.search(r"\((?:critical|high)(?:, (?:open|pending|in progress|new)[^)]*)?\)", f, re.I)][:6]
        if urgent:
            recs = [f"Fix the open critical / high items first: {'; '.join(urgent)}.",
                    "Assign an owner and a target date to every open item and track it to closure.",
                    "Re-test the fixed items and update the tracker status."]
    sev_counts = _severity_counts(text, stats, titled)
    severity = intel.get("severity") or "info"
    if sev_counts.get("critical"):
        severity = "critical"
    elif sev_counts.get("high") and severity not in ("critical",):
        severity = "high"
    doc_type = _doc_type(text, kind, is_ocr, quality)
    title = (title_hint or "").strip()
    if kind == "spreadsheet" or not title or len(title) < 5:
        title = intel.get("title") if kind != "spreadsheet" else Path(name).stem
    title = _tidy(title or Path(name).stem, 140)

    timeline = [{"date": t["date"], "text": _tidy(t["text"], 200)} for t in intel.get("timeline", [])[:10]]
    iocs = [{"type": e["type"], "value": e["value"]} for e in intel.get("entities", [])
            if e.get("role") == "indicator"][:20]
    techs = [f"{t['id']} {t['name']}" for t in intel.get("techniques", [])[:10]]

    # ---- rules conclusion
    sev_txt = {"critical": "critical", "high": "high", "medium": "moderate", "low": "low", "info": "informational"}[severity]
    parts = [f"This {doc_type[:1].lower() + doc_type[1:] if not doc_type[:4].isupper() else doc_type} "
             f"({words:,} words) was reviewed in full."]
    if own_final:
        parts.append(" ".join(_tidy(x, 300) for x in own_final[:3]))
    else:
        lead = next((x for x in own_sum + overview if not (FIND_RX.search(x) is None and len(own_sum) > 1)), "")
        if lead:
            parts.append(_tidy(lead, 300).rstrip(".…") + ".")
        top = next((f for f in findings if _words(f) and _words(f) != _words(lead)), "")
        if top:
            parts.append(f"The most important finding is: {re.sub(r'[*]', '', top).rstrip('.…')}.")
    if sev_counts:
        parts.append("Severity spread: " + ", ".join(f"{v} {k}" for k, v in
                                                     sorted(sev_counts.items(), key=lambda x: SEV_WORDS.index(x[0]))) + ".")
    if sheet_lines and not own_final:
        parts.append(sheet_lines[0])
    if open_note:
        parts.append(open_note)
    parts.append(f"Overall risk is assessed as {sev_txt}.")
    if recs:
        parts.append(f"Priority action: {recs[0].rstrip('.…')}.")
    conclusion = " ".join(parts)

    kp = [f"**{t['title']}** ({t['severity'].title()})" for t in titled_sorted[:3]] or findings[:3]
    key_points = _dedupe([_tidy(s, 170) for s in (kp + own_final[:1] + overview[:3] + numbers[:2] + sheet_lines[:2])], 6)
    head = re.sub(r"[*]", "", titled_sorted[0]["title"]) if titled_sorted else \
        (re.sub(r"[*]", "", findings[0])[:140].rstrip(".…") if findings else "")
    spread = ", ".join(f"{v} {k}" for k, v in sorted(sev_counts.items(), key=lambda x: SEV_WORDS.index(x[0])
                                                    if x[0] in SEV_WORDS else 9))
    one_liner = f"{doc_type}: {sev_txt} risk" + (f" ({spread})" if spread else "") + \
        (f"; top issue — {head}" if head else "") + "."
    read_min = max(1, round(words / 200))
    return {
        "title": title, "doc_type": doc_type, "severity": severity, "severity_counts": sev_counts,
        "conclusion": conclusion, "overview": overview, "findings": findings, "recommendations": recs,
        "numbers": numbers, "sheets": stats, "sheet_lines": sheet_lines, "timeline": timeline, "iocs": iocs,
        "techniques": techs, "crime_type": intel.get("crime_type") or "", "refs": intel.get("refs", [])[:5],
        "report_date": intel.get("report_date") or "", "one_liner": one_liner, "key_points": key_points,
        "actions": recs[:5], "stats": {"words": words, "sentences": len(ranked), "read_minutes": read_min},
        "ocr_quality": quality if is_ocr else None, "by": "rules", "model": None, "dropped": 0,
        "own_conclusion": bool(own_final), "titled_findings": titled_sorted[:30],
    }


# ====================================================================== local AI

AI_SYSTEM = ("You are a senior cyber-security analyst who explains long reports to busy officers. Use ONLY the "
             "report text you are given. Never invent names, numbers, dates, IP addresses, domains or events. "
             "Write plain English, no markdown headings, no preamble.")
NUM_TOKEN = re.compile(r"\b\d[\d,]*(?:\.\d+)?\b")


def _check(text, source_low):
    """Drop sentences / bullets that carry a number, date, IP, domain, hash or ID not in the source."""
    import case_builder
    text = re.sub(r"[*#`_]{1,3}", "", text or "").strip()
    text = re.sub(r"^(?:here (?:is|are)|sure|certainly|okay)[^:\n]*:\s*", "", text, flags=re.I)
    kept, dropped = [], 0
    for s in re.split(r"(?<=[.!?])\s+|\n+", text):
        s = s.strip()
        if not s:
            continue
        bad = [t for t in case_builder.TOKEN_RX.findall(s) if t.lower() not in source_low]
        bad += [n for n in NUM_TOKEN.findall(s) if len(n.replace(",", "")) >= 2 and n.replace(",", "") not in
                source_low.replace(",", "")]
        if bad:
            dropped += 1
            continue
        kept.append(s)
    return kept, dropped


def _bullets(lines):
    out = []
    for ln in lines:
        ln = re.sub(r"^\s*(?:[-*•·]|\d{1,2}[.)])\s*", "", ln).strip()
        if len(ln.split()) >= 3:
            out.append(_tidy(ln, 220))
    return out


def ai_write(d, text, cfg, log=lambda m: None, check=lambda: None):
    """Replace the rules wording with local-AI wording where the AI output passes the fact check."""
    import agent
    cfg = {**agent.DEFAULTS, **(cfg or {})}
    try:
        if not agent.list_models(cfg):
            raise agent.LLMError("the AI server has no models")
        model = agent.resolve_model(cfg)
    except Exception as e:  # noqa: BLE001
        log(f"Local AI not reachable ({str(e)[:140]}): rules text kept")
        return d
    ctx_chars = max(3000, min(14000, int(cfg.get("num_ctx", 4096)) * 2))
    picked = d["overview"] + d["findings"] + d["recommendations"] + d["numbers"] + d.get("sheet_lines", [])
    src = (f"TITLE: {d['title']}\nTYPE: {d['doc_type']}\nRISK (rules): {d['severity']}\n"
           + "\n".join(f"- {s}" for s in picked))
    lines = _clean_lines(text)
    body = "\n".join(lines)
    room = ctx_chars - len(src) - 600
    if room > 500:
        src += "\n\nREPORT TEXT (start):\n" + body[:room]
    low = text.lower()
    tasks = [
        ("conclusion", "Write the CONCLUSION of this report in one paragraph of at most 110 words: what it is about, "
                       "the main result, the overall risk and the single most important action.", 110),
        ("overview", "Write a SHORT SUMMARY of this report in at most 170 words for a senior officer who will not "
                     "read it.", 170),
        ("key_points", "List the 5 MOST IMPORTANT POINTS of this report, one per line, each starting with '- ' and "
                       "at most 22 words.", 140),
        ("actions", "List the 5 ACTIONS the reader must take, most urgent first, one per line, each starting with "
                    "'- ' and at most 18 words.", 120),
    ]
    d.update({"by": "ai", "model": model})
    for key, ask, words in tasks:
        check()
        msgs = [{"role": "system", "content": AI_SYSTEM},
                {"role": "user", "content": f"REPORT\n{src}\n\nTASK\n{ask}"}]
        parts, n, t1 = [], 0, time.time()
        log(f"Local AI ({model}) writing the {key.replace('_', ' ')}…")
        try:
            for chunk in agent.stream_chat(cfg, msgs, use_cache=False):
                parts.append(chunk)
                n += 1
                if n > words * 4:
                    break
                if n % 40 == 0:
                    check()
        except Exception as e:  # noqa: BLE001
            if isinstance(e, Cancelled):
                raise
            log(f"AI failed on {key} ({str(e)[:120]}): rules text kept for the rest")
            d["by"] = "ai+rules"
            break
        kept, dropped = _check("".join(parts), low)
        d["dropped"] += dropped
        log(f"AI wrote the {key.replace('_', ' ')} in {time.time() - t1:.0f} s"
            + (f"; {dropped} unsupported line(s) removed" if dropped else ""))
        if key in ("key_points", "actions"):
            items = _bullets(kept)
            if len(items) >= 3:
                d[key] = items[:6]
            else:
                d["by"] = "ai+rules"
        else:
            para = " ".join(kept)
            if len(para.split()) >= 15:
                if key == "overview":
                    d["overview_ai"] = para
                else:
                    d[key] = para
            else:
                d["by"] = "ai+rules"
    return d


# ====================================================================== jobs

class Cancelled(Exception):
    pass


def create(data, name, actor="", use_ai=True):
    with _lock:
        did = _next_id()
        d = _dir(did)
        d.mkdir(parents=True)
        safe = re.sub(r"[^\w.\- ]+", "_", Path(name).name)[:150] or "report"
        (d / ("original" + Path(safe).suffix.lower())).write_bytes(data)
        rec = {"id": did, "name": safe, "bytes": len(data), "created": _now(), "actor": actor, "use_ai": bool(use_ai),
               "status": "queued", "log": [], "result": None, "final": False, "edits": {}}
        _save(did, rec)
        return rec


def _original(did):
    d = _dir(did)
    return next((p for p in d.glob("original*")), None)


def start(did, cfg, text=None):
    with _lock:
        rec = _load(did)
        if not rec:
            raise LookupError("no such digest")
        if rec["status"] in ("queued", "running") and did in _queue:
            return rec
        rec.update({"status": "queued", "error": "", "log": rec.get("log", [])[-50:] + [f"{_now()} queued"]})
        _save(did, rec)
        _live[did] = {"text_override": text, "cfg": dict(cfg or {}), "cancel": False}
        _queue.append(did)
        _ensure_worker()
        return rec


def _ensure_worker():
    global _worker
    if _worker and _worker.is_alive():
        return
    _worker = threading.Thread(target=_work, name="report-digest", daemon=True)
    _worker.start()


def _work():
    while True:
        with _lock:
            if not _queue:
                return
            did = _queue.pop(0)
        try:
            _run(did)
        except Cancelled:
            rec = _load(did)
            if rec:
                rec.update({"status": "cancelled", "error": ""})
                _save(did, rec)
        except Exception as e:  # noqa: BLE001 - one bad file never stops the queue
            rec = _load(did)
            if rec:
                rec.update({"status": "error", "error": str(e)[:400]})
                _save(did, rec)
        finally:
            _live.pop(did, None)


def _run(did):
    rec = _load(did)
    live = _live.get(did, {})
    cfg = live.get("cfg") or {}
    t0 = time.time()

    def log(msg):
        rec["log"] = (rec.get("log") or [])[-200:] + [f"{_now()} {msg}"]
        _save(did, rec)

    def check():
        if _live.get(did, {}).get("cancel"):
            raise Cancelled("cancelled")

    rec.update({"status": "running", "started": _now(), "error": ""})
    log(f"Reading {rec['name']} ({rec['bytes']:,} bytes)")
    src = _original(did)
    text_path = _dir(did) / "text.txt"
    if live.get("text_override"):
        text = live["text_override"][:MAX_TEXT]
        info = dict(rec.get("read") or {}, text=text)
        text_path.write_text(text, encoding="utf-8")
        log("Using the text corrected by the analyst")
        sheets = None
    else:
        try:
            info = read(src.read_bytes(), rec["name"], cfg, None)
        except DigestError as e:
            rec.update({"status": "error", "error": str(e)})
            log(f"✖ {e}")
            return
        text = info["text"]
        text_path.write_text(text, encoding="utf-8")
        sheets = info.get("sheets")
        if sheets:
            (_dir(did) / "sheets.json").write_text(json.dumps(sheets)[:50_000_000], encoding="utf-8")
        log(f"Read with {info['method']}: {len(text):,} characters")
    if sheets is None and (_dir(did) / "sheets.json").exists() and not live.get("text_override"):
        sheets = json.loads((_dir(did) / "sheets.json").read_text(encoding="utf-8"))
    rec["read"] = {k: info.get(k) for k in ("kind", "method", "title", "ocr")}
    check()
    d = analyse(text, rec["name"], info.get("kind") or "text", sheets, bool(info.get("ocr")), info.get("title") or "")
    log(f"Rules analysis: {d['doc_type']}, risk {d['severity']}, {len(d['findings'])} findings, "
        f"{len(d['recommendations'])} recommendations")
    if d.get("ocr_quality") is not None and d["ocr_quality"] < 0.7:
        log(f"⚠ OCR quality is low ({int(d['ocr_quality'] * 100)} % readable words), typical for handwriting: "
            f"check the extracted text, correct it and press Re-run")
    if rec.get("use_ai") and cfg.get("digest_ai", True):
        d = ai_write(d, text, cfg, log, check)
    rec.update({"status": "done", "result": d, "finished": _now(), "seconds": round(time.time() - t0, 1),
                "edits": {}, "final": False})
    log(f"Done in {time.time() - t0:.0f} s ({d['by']})")


def cancel(did):
    if did in _live:
        _live[did]["cancel"] = True
    with _lock:
        if did in _queue:
            _queue.remove(did)
            rec = _load(did)
            if rec:
                rec.update({"status": "cancelled"})
                _save(did, rec)
    return True


def get(did):
    rec = _load(did)
    if not rec:
        return None
    if rec.get("status") == "running" and did not in _live:
        rec["status"] = "error"
        rec["error"] = "the portal restarted while this digest was running: press Re-run"
    return rec


def text(did):
    p = _dir(did) / "text.txt"
    return p.read_text(encoding="utf-8") if p.exists() else ""


def list_all():
    out = []
    for p in sorted(_root().iterdir(), key=lambda x: int(x.name) if x.name.isdigit() else 0, reverse=True):
        if not p.name.isdigit():
            continue
        r = get(int(p.name))
        if not r:
            continue
        res = r.get("result") or {}
        out.append({"id": r["id"], "name": r["name"], "created": r["created"], "status": r["status"],
                    "final": r.get("final"), "doc_type": res.get("doc_type", ""), "severity": res.get("severity", ""),
                    "title": (r.get("edits") or {}).get("title") or res.get("title", ""), "by": res.get("by", ""),
                    "error": r.get("error", ""), "actor": r.get("actor", "")})
    return out


EDITABLE = {"title": str, "conclusion": str, "overview_text": str, "one_liner": str, "key_points": list,
            "actions": list, "findings": list, "recommendations": list, "analyst_note": str}


def update(did, edits, actor="", final=None):
    with _lock:
        rec = _load(did)
        if not rec:
            raise LookupError("no such digest")
        if rec.get("status") != "done":
            raise DigestError("the digest is not finished yet")
        cur = dict(rec.get("edits") or {})
        for k, v in (edits or {}).items():
            if k not in EDITABLE:
                continue
            if EDITABLE[k] is list:
                v = [str(x).strip()[:600] for x in (v if isinstance(v, list) else str(v).split("\n")) if str(x).strip()][:20]
            else:
                v = str(v or "").strip()[:6000]
            cur[k] = v
        rec["edits"] = cur
        if final is not None:
            rec["final"] = bool(final)
            rec["finalised_by"] = actor if final else ""
            rec["finalised_at"] = _now() if final else ""
        rec["log"] = (rec.get("log") or [])[-200:] + [f"{_now()} {'finalised' if rec.get('final') else 'edited'} by {actor or 'analyst'}"]
        _save(did, rec)
        return rec


def delete(did):
    with _lock:
        cancel(did)
        d = _dir(did)
        if not (d / "digest.json").exists():
            return False
        shutil.rmtree(d, ignore_errors=True)
        return True


# ====================================================================== documents

def view(rec):
    """Result with the analyst's edits applied."""
    d = dict(rec.get("result") or {})
    e = rec.get("edits") or {}
    for k in ("title", "conclusion", "one_liner", "key_points", "actions", "findings", "recommendations"):
        if e.get(k):
            d[k] = e[k]
    d["overview_text"] = e.get("overview_text") or d.get("overview_ai") or " ".join(d.get("overview") or [])
    d["analyst_note"] = e.get("analyst_note", "")
    return d


SEV_COLOUR = {"critical": "B91C1C", "high": "DC2626", "medium": "D97706", "low": "2563EB", "info": "6B7280"}


def blocks(rec, part="brief"):
    d = view(rec)
    sev = d.get("severity") or "info"
    st = d.get("stats") or {}
    who = rec.get("finalised_by") or rec.get("actor") or ""
    facts = [("Document", rec["name"]), ("Title", d.get("title")), ("Type", d.get("doc_type")),
             ("Overall risk", sev.upper()), ("Report date", d.get("report_date")),
             ("Reference", ", ".join(d.get("refs") or [])), ("Length", f"{st.get('words', 0):,} words "
                                                                        f"(≈ {st.get('read_minutes', 1)} min to read)"),
             ("Prepared", f"{_now()}" + (f" · {who}" if who else "")),
             ("Written by", {"ai": f"local AI ({d.get('model')}) + rules, fact-checked",
                             "ai+rules": f"local AI ({d.get('model')}) + rules, fact-checked",
                             "rules": "rules engine (offline)"}.get(d.get("by"), "rules engine")
              + (" · reviewed and finalised by the analyst" if rec.get("final") else " · draft"))]
    if d.get("ocr_quality") is not None:
        facts.append(("OCR quality", f"{int(d['ocr_quality'] * 100)} % readable words"
                      + (" (handwriting / poor scan: verify against the original)" if d["ocr_quality"] < 0.7 else "")))
    head = {"brief": "Report digest", "conclusion": "Conclusion", "short": "Short report", "handy": "Handy report"}[part]
    out = [("title", f"{head}: {d.get('title')}"),
           ("subtitle", f"{d.get('doc_type')} · overall risk {sev.upper()} · {datetime.now().strftime('%d %b %Y')}")]

    def conclusion():
        out.append(("h1", "Conclusion"))
        out.append(("callout", d.get("conclusion") or "", SEV_COLOUR.get(sev)))
        if d.get("analyst_note"):
            out.append(("h2", "Analyst's note"))
            out.append(("p", d["analyst_note"]))

    def handy():
        out.append(("h1", "Handy report — the report on one page"))
        out.append(("callout", f"**In one line:** {d.get('one_liner')}", SEV_COLOUR.get(sev)))
        if d.get("key_points"):
            out.append(("h2", "Key points"))
            out.append(("bullets", d["key_points"]))
        if d.get("actions"):
            out.append(("h2", "Do this now"))
            out.append(("numbered", d["actions"]))
        kv = [("Overall risk", sev.upper())]
        if d.get("severity_counts"):
            kv.append(("Severity spread", ", ".join(f"{k.title()}: {v}" for k, v in d["severity_counts"].items())))
        if d.get("crime_type") and d.get("doc_type", "").startswith(("Incident", "Cyber", "Threat")):
            kv.append(("Nature of incident", d["crime_type"]))
        if d.get("techniques"):
            kv.append(("ATT&CK", ", ".join(d["techniques"][:5])))
        if d.get("iocs"):
            kv.append(("Indicators", ", ".join(i["value"] for i in d["iocs"][:8])))
        kv.append(("Time saved", f"original ≈ {st.get('read_minutes', 1)} min · this page ≈ 1 min"))
        out.append(("h2", "At a glance"))
        out.append(("kv", kv))

    def short():
        out.append(("h1", "Short report"))
        out.append(("h2", "Summary"))
        out.append(("p", d.get("overview_text") or ""))
        if d.get("findings"):
            out.append(("h2", "Key findings"))
            out.append(("numbered", d["findings"]))
        if d.get("sheet_lines"):
            out.append(("h2", "What the data shows"))
            out.append(("bullets", d["sheet_lines"]))
            for s in (d.get("sheets") or [])[:3]:
                for c in s["columns"]:
                    if c.get("counts") and c.get("key"):
                        out.append(("table", [f"{s['sheet']} · {c['name']}", "Count"],
                                    [[v, str(n)] for v, n in c["counts"][:12]], [7000, 2638]))
        if d.get("numbers"):
            out.append(("h2", "Key numbers"))
            out.append(("bullets", d["numbers"]))
        if d.get("timeline"):
            out.append(("h2", "Timeline"))
            out.append(("table", ["Date", "Event"], [[t["date"], t["text"]] for t in d["timeline"]], [1700, 7938]))
        if d.get("recommendations"):
            out.append(("h2", "Recommendations"))
            out.append(("numbered", d["recommendations"]))
        if d.get("iocs"):
            out.append(("h2", "Indicators mentioned"))
            out.append(("table", ["Type", "Value"], [[i["type"], i["value"]] for i in d["iocs"]], [2200, 7438]))
        if d.get("techniques"):
            out.append(("h2", "MITRE ATT&CK techniques mentioned"))
            out.append(("bullets", d["techniques"]))

    if part == "conclusion":
        out.append(("kv", facts[:5]))
        conclusion()
    elif part == "handy":
        handy()
        out.append(("muted", f"Source: {rec['name']} · {facts[-1][1] if facts[-1][0] == 'OCR quality' else ''}".rstrip(" ·")))
    elif part == "short":
        out.append(("kv", facts))
        conclusion()
        short()
    else:
        out.append(("kv", facts))
        conclusion()
        handy()
        out.append(("pagebreak",))
        short()
    out.append(("muted", "This digest was produced offline by the portal from the uploaded document. Statements are "
                         "taken from the document; verify critical facts against the original before acting."))
    return out


def docx(rec, part="brief"):
    import docx_writer
    if part not in PARTS:
        raise DigestError("unknown part")
    d = view(rec)
    return docx_writer.build(blocks(rec, part), f"{PARTS[part]}: {d.get('title')}", author=rec.get("actor") or "")


def filename(rec, part):
    stem = re.sub(r"[^\w.-]+", "_", Path(rec["name"]).stem)[:60] or "report"
    return f"{stem}_{part}-{datetime.now().strftime('%Y%m%d')}.docx"


def wait_idle(timeout=300):
    end = time.time() + timeout
    while time.time() < end:
        with _lock:
            busy = bool(_queue) or bool(_live)
        if not busy:
            return True
        time.sleep(0.1)
    return False
