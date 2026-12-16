"""Offline reader for Windows XML event logs (.evtx), pure Python, no dependencies.

Reads Security.evtx, System.evtx, Application.evtx, Sysmon, PowerShell and any other channel copied
from a Windows machine, without Windows and without network access. Built for forensics:

  * read-only: the file is opened read-only and never modified (hash it before and after if you need to prove it)
  * dirty files (copied from a running system) and files whose header undercounts chunks are read; every
    64 KB chunk with a valid signature is parsed, so chunks after the header's count are recovered too
  * header and chunk checksums are verified and reported, never trusted blindly
  * a damaged chunk or record is skipped and reported; it never stops the rest of the file
  * hard limits on nesting, record size and values, so a crafted file cannot exhaust memory or recurse forever

Format reference: Microsoft MS-EVEN6 BinXML, and the libevtx format documentation (Joachim Metz).

    for rec in evtx.records("Security.evtx"):
        rec["EventID"], rec["TimeCreated"], rec["Computer"], rec["Data"]["TargetUserName"]
"""
import binascii
import mmap
import struct
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

FILE_MAGIC = b"ElfFile\x00"
CHUNK_MAGIC = b"ElfChnk\x00"
RECORD_MAGIC = b"\x2a\x2a\x00\x00"
CHUNK_SIZE = 0x10000
HEADER_SIZE = 0x1000
MAX_DEPTH = 64            # element nesting / nested BinXML
MAX_VALUES = 4096         # substitution values in one template instance
EPOCH_1601 = datetime(1601, 1, 1)

_u8 = struct.Struct("<B").unpack_from
_u16 = struct.Struct("<H").unpack_from
_u32 = struct.Struct("<I").unpack_from
_u64 = struct.Struct("<Q").unpack_from


class EvtxError(ValueError):
    pass


# ------------------------------------------------------------------ value rendering

def filetime(v):
    """FILETIME (100 ns since 1601) -> naive UTC datetime, or None."""
    if not v or v >= 0x7FFFFFFFFFFFFFFF:
        return None
    try:
        return EPOCH_1601 + timedelta(microseconds=v // 10)
    except OverflowError:
        return None


def _iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ") if dt else ""


def _ft_str(v):
    """FILETIME rendered the way Event Viewer shows it: 7 fractional digits (100 ns)."""
    dt = filetime(v)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.") + "%07dZ" % (v % 10_000_000) if dt else ""


def _guid(b):
    d1, d2, d3 = struct.unpack_from("<IHH", b)
    return "{%08x-%04x-%04x-%s-%s}" % (d1, d2, d3, b[8:10].hex(), b[10:16].hex())


def _sid(b):
    if len(b) < 8:
        return b.hex()
    rev, n = b[0], b[1]
    auth = int.from_bytes(b[2:8], "big")
    subs = [str(_u32(b, 8 + 4 * i)[0]) for i in range(min(n, (len(b) - 8) // 4))]
    return "S-%d-%d%s" % (rev, auth, "".join("-" + s for s in subs))


def _systemtime(b):
    try:
        y, mo, _dow, d, h, mi, s, ms = struct.unpack_from("<8H", b)
        return _iso(datetime(y, mo, d, h, mi, s, ms * 1000))
    except (ValueError, struct.error):
        return b.hex()


_SCALAR = {0x03: ("<b", 1), 0x04: ("<B", 1), 0x05: ("<h", 2), 0x06: ("<H", 2), 0x07: ("<i", 4), 0x08: ("<I", 4),
           0x09: ("<q", 8), 0x0A: ("<Q", 8), 0x0B: ("<f", 4), 0x0C: ("<d", 8)}


def _scalar(t, b):
    if t in _SCALAR:
        fmt, n = _SCALAR[t]
        v = struct.unpack_from(fmt, b)[0] if len(b) >= n else 0
        return repr(v) if isinstance(v, float) else str(v)
    if t == 0x0D:
        return "true" if (_u32(b)[0] if len(b) >= 4 else 0) else "false"
    if t == 0x0E:
        return b.hex().upper()
    if t == 0x0F:
        return _guid(b) if len(b) >= 16 else b.hex()
    if t == 0x10:
        return "0x%016x" % _u64(b)[0] if len(b) >= 8 else "0x%08x" % (_u32(b)[0] if len(b) >= 4 else 0)
    if t == 0x11:
        return _ft_str(_u64(b)[0]) if len(b) >= 8 else ""
    if t == 0x12:
        return _systemtime(b) if len(b) >= 16 else b.hex()
    if t == 0x13:
        return _sid(b)
    if t == 0x14:
        return "0x%x" % _u32(b)[0] if len(b) >= 4 else ""
    if t == 0x15:
        return "0x%x" % _u64(b)[0] if len(b) >= 8 else ""
    if t == 0x01:
        return b.decode("utf-16-le", "replace").rstrip("\x00")
    if t == 0x02:
        return b.decode("cp1252", "replace").rstrip("\x00")
    return b.hex()


_ITEM = {0x03: 1, 0x04: 1, 0x05: 2, 0x06: 2, 0x07: 4, 0x08: 4, 0x09: 8, 0x0A: 8, 0x0B: 4, 0x0C: 8, 0x0D: 4,
         0x0F: 16, 0x11: 8, 0x12: 16, 0x14: 4, 0x15: 8}


def _array(t, b):
    if t == 0x01:
        return [s for s in b.decode("utf-16-le", "replace").split("\x00") if s] if b else []
    if t == 0x02:
        return [s for s in b.decode("cp1252", "replace").split("\x00") if s] if b else []
    n = _ITEM.get(t)
    if not n:
        return [b.hex()]
    return [_scalar(t, b[i:i + n]) for i in range(0, len(b) - n + 1, n)]


# ------------------------------------------------------------------ BinXML

class _Sub:
    """Substitution placeholder inside a template."""
    __slots__ = ("index", "optional")

    def __init__(self, index, optional):
        self.index, self.optional = index, optional


class _Elem:
    __slots__ = ("name", "attrs", "children")

    def __init__(self, name):
        self.name, self.attrs, self.children = name, [], []


class _Chunk:
    """One 64 KB chunk: resolves names and templates by their offset inside the chunk."""

    def __init__(self, data, base, file_offset):
        self.d, self.base, self.file_offset = data, base, file_offset
        self.names, self.templates = {}, {}

    # names: next offset (4), hash (2), length in characters (2), UTF-16 text, NUL (2)
    def name_at(self, off):
        n = self.names.get(off)
        if n is None:
            p = self.base + off
            if off < 0 or off + 8 > CHUNK_SIZE:
                raise EvtxError("name offset outside the chunk")
            ln = _u16(self.d, p + 6)[0]
            if off + 8 + ln * 2 > CHUNK_SIZE:
                raise EvtxError("name runs past the chunk")
            n = self.d[p + 8:p + 8 + ln * 2].decode("utf-16-le", "replace")
            self.names[off] = n
        return n

    def name_len(self, off):
        return 8 + _u16(self.d, self.base + off + 6)[0] * 2 + 2

    def template_at(self, off, depth):
        """Template definition: next offset (4), id/GUID (16), data size (4), BinXML. Parsed once, then cached."""
        t = self.templates.get(off)
        if t is None:
            if off < 0 or off + 24 > CHUNK_SIZE:
                raise EvtxError("template offset outside the chunk")
            size = _u32(self.d, self.base + off + 20)[0]
            start, end = self.base + off + 24, self.base + off + 24 + size
            if end > self.base + CHUNK_SIZE:
                raise EvtxError("template runs past the chunk")
            nodes, _ = _Parser(self, depth + 1).content(start, end, top=True)
            t = (nodes, 24 + size)
            self.templates[off] = t
        return t


class _Parser:
    def __init__(self, chunk, depth=0):
        if depth > MAX_DEPTH:
            raise EvtxError("BinXML nested too deeply")
        self.c, self.d, self.depth = chunk, chunk.d, depth

    def _rel(self, p):
        return p - self.c.base

    def _name(self, p, node_start):
        """Name reference at p (u32 offset). Returns (name, new p): a resident name is defined inline right here."""
        off = _u32(self.d, p)[0]
        p += 4
        name = self.c.name_at(off)
        if off > self._rel(node_start):
            p += self.c.name_len(off)
        return name, p

    def content(self, p, end, top=False, stop_at_close=False):
        """Parse nodes until EOF / end-of-element. Returns (nodes, p)."""
        out = []
        d = self.d
        while p < end:
            tok = d[p]
            t = tok & 0x0F
            if t == 0x00:                                   # end of fragment
                return out, p + 1
            if t == 0x0F:                                   # fragment header: token, major, minor, flags
                p += 4
            elif t == 0x01:
                el, p = self.element(p, end)
                out.append(el)
            elif t == 0x04:                                 # close element
                if stop_at_close:
                    return out, p + 1
                raise EvtxError("unexpected end of element")
            elif t == 0x05:                                 # value text: token, type, u16 length, UTF-16
                if d[p + 1] != 0x01:
                    raise EvtxError("unsupported inline value type")
                ln = _u16(d, p + 2)[0]
                out.append(d[p + 4:p + 4 + ln * 2].decode("utf-16-le", "replace"))
                p += 4 + ln * 2
            elif t in (0x0D, 0x0E):                         # substitution: token, u16 index, u8 type
                out.append(_Sub(_u16(d, p + 1)[0], t == 0x0E))
                p += 4
            elif t == 0x07:                                 # CDATA: token, u16 length, UTF-16
                ln = _u16(d, p + 1)[0]
                out.append(d[p + 3:p + 3 + ln * 2].decode("utf-16-le", "replace"))
                p += 3 + ln * 2
            elif t == 0x08:                                 # character reference
                out.append(chr(_u16(d, p + 1)[0]))
                p += 3
            elif t == 0x09:                                 # entity reference
                name, p = self._name(p + 1, p)
                out.append({"amp": "&", "lt": "<", "gt": ">", "quot": '"', "apos": "'"}.get(name, f"&{name};"))
            elif t == 0x0A:                                 # processing instruction target (ignored)
                _, p = self._name(p + 1, p)
            elif t == 0x0B:                                 # processing instruction data (ignored)
                p += 3 + _u16(d, p + 1)[0] * 2
            elif t == 0x0C:                                 # template instance
                el, p = self.template_instance(p, end)
                out.extend(el)
            else:
                raise EvtxError(f"unexpected BinXML token 0x{tok:02x}")
        if stop_at_close:
            raise EvtxError("element not closed")
        return out, p

    def element(self, p, end):
        start = p
        tok = self.d[p]
        # token (1), dependency id (2), data size (4), name offset (4), [attribute list size (4)]
        has_attrs = bool(tok & 0x40)
        name_ref = p + 7
        p += 11 + (4 if has_attrs else 0)
        off = _u32(self.d, name_ref)[0]
        el = _Elem(self.c.name_at(off))
        if off > self._rel(start):
            p += self.c.name_len(off)
        if has_attrs:
            while p < end and self.d[p] & 0x0F == 0x06:
                a_start = p
                aname, p = self._name(p + 1, a_start)
                parts = []
                t = self.d[p] & 0x0F
                if t == 0x05:
                    ln = _u16(self.d, p + 2)[0]
                    parts.append(self.d[p + 4:p + 4 + ln * 2].decode("utf-16-le", "replace"))
                    p += 4 + ln * 2
                elif t in (0x0D, 0x0E):
                    parts.append(_Sub(_u16(self.d, p + 1)[0], t == 0x0E))
                    p += 4
                elif t == 0x08:
                    parts.append(chr(_u16(self.d, p + 1)[0]))
                    p += 3
                elif t == 0x09:
                    name, p = self._name(p + 1, p)
                    parts.append({"amp": "&", "lt": "<", "gt": ">", "quot": '"', "apos": "'"}.get(name, ""))
                else:
                    raise EvtxError("unsupported attribute value")
                el.attrs.append((aname, parts))
        if p >= end:
            raise EvtxError("element truncated")
        t = self.d[p] & 0x0F
        if t == 0x03:                                       # close empty element
            return el, p + 1
        if t != 0x02:
            raise EvtxError("bad element start")
        if self.depth >= MAX_DEPTH:
            raise EvtxError("elements nested too deeply")
        sub = _Parser(self.c, self.depth + 1)
        el.children, p = sub.content(p + 1, end, stop_at_close=True)
        return el, p

    def template_instance(self, p, end):
        """Template instance: token, unknown (1), template id (4), definition offset (4), [resident definition],
        then the substitution array: count (4), count x (size u16, type u8, pad u8), values."""
        off = _u32(self.d, p + 6)[0]
        start = p
        p += 10
        nodes, deflen = self.c.template_at(off, self.depth)
        if off > self._rel(start):
            p += deflen
        n = _u32(self.d, p)[0]
        if n > MAX_VALUES:
            raise EvtxError("too many substitution values")
        p += 4
        decl = []
        for i in range(n):
            decl.append((_u16(self.d, p)[0], self.d[p + 2]))
            p += 4
        values = []
        for size, typ in decl:
            if p + size > end:
                raise EvtxError("substitution value runs past the record")
            raw = self.d[p:p + size]
            if typ == 0x21:                                 # embedded BinXML (e.g. UserData / EventData blobs)
                inner, _ = _Parser(self.c, self.depth + 1).content(p, p + size, top=True)
                values.append((typ, inner))
            else:
                values.append((typ, raw))
            p += size
        return _instantiate(nodes, values), p


def _render(typ, raw):
    if typ == 0x00:
        return None
    if typ & 0x80:
        return ", ".join(_array(typ & 0x7F, raw))
    return _scalar(typ, raw)


def _instantiate(nodes, values):
    """Fill a cached template tree with one record's values. Returns a new list of nodes (elements / strings)."""
    out = []
    for n in nodes:
        if isinstance(n, str):
            out.append(n)
        elif isinstance(n, _Sub):
            if n.index >= len(values):
                continue
            typ, raw = values[n.index]
            if typ == 0x21:
                out.extend(raw)                             # already instantiated nested BinXML
            else:
                v = _render(typ, raw)
                if v is not None:
                    out.append(v)
        else:
            el = _Elem(n.name)
            for aname, parts in n.attrs:
                vals, skip = [], False
                for part in parts:
                    if isinstance(part, _Sub):
                        if part.index >= len(values):
                            skip = part.optional
                            continue
                        typ, raw = values[part.index]
                        v = _render(typ, raw) if typ != 0x21 else ""
                        if v is None:
                            skip = skip or part.optional
                            continue
                        vals.append(v)
                    else:
                        vals.append(part)
                if not skip:
                    el.attrs.append((aname, "".join(vals)))
            el.children = _instantiate(n.children, values)
            out.append(el)
    return out


# ------------------------------------------------------------------ element tree -> record

def _text(el):
    return "".join(c if isinstance(c, str) else _text(c) for c in el.children)


def _attr(el, name):
    for k, v in el.attrs:
        if k == name:
            return v
    return ""


def _child(el, name):
    for c in el.children:
        if isinstance(c, _Elem) and c.name == name:
            return c
    return None


def to_xml(el, indent=""):
    attrs = "".join(f" {k}={quoteattr(v)}" for k, v in el.attrs)
    kids = [c for c in el.children if not (isinstance(c, str) and not c.strip() and len(el.children) > 1)]
    if not kids:
        return f"{indent}<{el.name}{attrs}></{el.name}>" if el.name == "Data" else f"{indent}<{el.name}{attrs}/>"
    if all(isinstance(c, str) for c in kids):
        return f"{indent}<{el.name}{attrs}>{escape(''.join(kids))}</{el.name}>"
    inner = "\n".join(to_xml(c, indent + "  ") if isinstance(c, _Elem) else indent + "  " + escape(c) for c in kids)
    return f"{indent}<{el.name}{attrs}>\n{inner}\n{indent}</{el.name}>"


def _flatten(el, out, prefix=""):
    """UserData / unnamed structures: leaf element name -> text."""
    leafs = [c for c in el.children if isinstance(c, _Elem)]
    if not leafs:
        key = _attr(el, "Name") or el.name
        k, i = prefix + key, 2
        while k in out:
            k, i = f"{prefix}{key}_{i}", i + 1
        out[k] = _text(el)
        return
    for c in leafs:
        _flatten(c, out, prefix)


def _record(tree, rid, written, chunk_no, with_xml):
    ev = next((n for n in tree if isinstance(n, _Elem)), None)
    if ev is None:
        raise EvtxError("record has no Event element")
    sysel = _child(ev, "System") or _Elem("System")
    g = lambda n: (_child(sysel, n) or _Elem(n))
    eid = g("EventID")
    tc = _attr(g("TimeCreated"), "SystemTime")
    rec = {
        "EventRecordID": rid,
        "EventID": _text(eid).strip(),
        "Qualifiers": _attr(eid, "Qualifiers"),
        "Provider": _attr(g("Provider"), "Name") or _attr(g("Provider"), "EventSourceName"),
        "Channel": _text(g("Channel")).strip(),
        "Computer": _text(g("Computer")).strip(),
        "Level": _text(g("Level")).strip(),
        "Task": _text(g("Task")).strip(),
        "Opcode": _text(g("Opcode")).strip(),
        "Keywords": _text(g("Keywords")).strip(),
        "TimeCreated": tc or _iso(written),
        "ProcessID": _attr(g("Execution"), "ProcessID"),
        "ThreadID": _attr(g("Execution"), "ThreadID"),
        "UserID": _attr(g("Security"), "UserID"),
        "ActivityID": _attr(g("Correlation"), "ActivityID"),
        "Data": {},
        "chunk": chunk_no,
    }
    data = rec["Data"]
    for name in ("EventData", "UserData", "ProcessingErrorData", "DebugData", "BinaryEventData"):
        sec = _child(ev, name)
        if sec is None:
            continue
        if name == "EventData":
            n = 0
            for c in sec.children:
                if isinstance(c, _Elem):
                    key = _attr(c, "Name")
                    if not key:
                        n += 1
                        key = c.name if c.name != "Data" else f"Data{n}"
                    data[key] = _text(c)
        else:
            _flatten(sec, data)
    if with_xml:
        rec["xml"] = to_xml(ev)
    return rec


# ------------------------------------------------------------------ file

def _crc(b):
    return binascii.crc32(b) & 0xFFFFFFFF


def header(path):
    """File header: version, chunk count, dirty / full flags, checksum status."""
    with open(path, "rb") as fh:
        h = fh.read(HEADER_SIZE)
    if len(h) < 128 or h[:8] != FILE_MAGIC:
        raise EvtxError("not an EVTX file (missing ElfFile signature)")
    flags = _u32(h, 120)[0]
    return {"first_chunk": _u64(h, 8)[0], "last_chunk": _u64(h, 16)[0], "next_record_id": _u64(h, 24)[0],
            "minor_version": _u16(h, 36)[0], "major_version": _u16(h, 38)[0], "chunk_count": _u16(h, 42)[0],
            "dirty": bool(flags & 1), "full": bool(flags & 2),
            "checksum_ok": _u32(h, 124)[0] == _crc(h[:120])}


def is_evtx(path):
    try:
        with open(path, "rb") as fh:
            return fh.read(8) == FILE_MAGIC
    except OSError:
        return False


class Reader:
    """Iterate the records of one .evtx file. `stats` collects chunk/record errors and checksum results."""

    def __init__(self, path, with_xml=False):
        self.path = Path(path)
        self.with_xml = with_xml
        try:
            self.header = header(self.path)
        except EvtxError:
            # damaged file header: still recover the chunks if the data area looks like EVTX
            with open(self.path, "rb") as fh:
                fh.seek(HEADER_SIZE)
                if fh.read(8) != CHUNK_MAGIC:
                    raise
            self.header = {"first_chunk": 0, "last_chunk": 0, "next_record_id": 0, "minor_version": 0,
                           "major_version": 0, "chunk_count": 0, "dirty": True, "full": False,
                           "checksum_ok": False, "header_damaged": True}
        self.stats = {"chunks": 0, "chunks_recovered": 0, "chunk_checksum_bad": 0, "records": 0, "record_errors": 0,
                      "errors": [], "first": None, "last": None}

    def _err(self, msg):
        self.stats["record_errors"] += 1
        if len(self.stats["errors"]) < 50:
            self.stats["errors"].append(msg)

    def __iter__(self):
        size = self.path.stat().st_size
        if size < HEADER_SIZE + CHUNK_SIZE:
            return
        with open(self.path, "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as mm:
            n_chunks = (size - HEADER_SIZE) // CHUNK_SIZE
            declared = self.header["chunk_count"]
            for i in range(n_chunks):
                off = HEADER_SIZE + i * CHUNK_SIZE
                if mm[off:off + 8] != CHUNK_MAGIC:
                    continue
                self.stats["chunks"] += 1
                if declared and i >= declared:
                    self.stats["chunks_recovered"] += 1     # beyond the header's count (dirty / recovered)
                yield from self._chunk(mm, off, i)

    def _chunk(self, mm, off, idx):
        data = mm[off:off + CHUNK_SIZE]                     # one copy per chunk; all offsets are chunk-relative
        hdr_ok = _u32(data, 124)[0] == _crc(data[:120] + data[128:512])
        free = _u32(data, 48)[0]
        if not hdr_ok:
            self.stats["chunk_checksum_bad"] += 1
        if not 512 <= free <= CHUNK_SIZE:
            free = CHUNK_SIZE
        chunk = _Chunk(data, 0, off)
        p = 512
        while p + 28 <= free:
            if data[p:p + 4] != RECORD_MAGIC:
                break
            size = _u32(data, p + 4)[0]
            if size < 28 or p + size > CHUNK_SIZE:
                self._err(f"chunk {idx} @0x{p:x}: bad record size")
                break
            rid = _u64(data, p + 8)[0]
            written = filetime(_u64(data, p + 16)[0])
            try:
                tree, _ = _Parser(chunk).content(p + 24, p + size - 4, top=True)
                rec = _record(_instantiate(tree, []), rid, written, idx, self.with_xml)
            except Exception as e:                          # noqa: BLE001 - a damaged record must never stop the file
                self._err(f"record {rid} (chunk {idx}): {e}")
            else:
                self.stats["records"] += 1
                t = rec["TimeCreated"]
                if t:
                    self.stats["first"] = min(self.stats["first"] or t, t)
                    self.stats["last"] = max(self.stats["last"] or t, t)
                yield rec
            p += size


def records(path, with_xml=False):
    return iter(Reader(path, with_xml))


def to_xml_file(src, dest):
    """Write the records as a Windows Event Viewer style XML export (<Events><Event>...).
    Returns the reader stats. The XML is what Event Viewer's "Save as XML" produces, so any XML tool can read it."""
    r = Reader(src, with_xml=True)
    with open(dest, "w", encoding="utf-8") as fh:
        fh.write('<?xml version="1.0" encoding="utf-8"?>\n<Events>\n')
        for rec in r:
            fh.write(rec["xml"] + "\n")
        fh.write("</Events>\n")
    return r.stats


def parse_time(s):
    """'2026-10-18T02:55:07.123456Z' -> naive UTC datetime."""
    if not s:
        return None
    s = s.rstrip("Z")
    for fmt in ("%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s[:26], fmt)
        except ValueError:
            continue
    return None


def now_utc():
    return datetime.now(timezone.utc).replace(tzinfo=None)
