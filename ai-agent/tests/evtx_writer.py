"""Test-only writer for small, valid .evtx files (BinXML with resident templates).

Used to build attack fixtures (DCSync, Kerberoasting, log clearing, ...) for the offline forensic engine,
because real attack logs cannot be shipped with the project. Output was checked against python-evtx and
the Rust `evtx` reader during development.

    write("Security.evtx", [ev(4624, "Security", "DC01", "2026-10-18T02:00:00",
                               TargetUserName="alice", LogonType="3", IpAddress="203.0.113.7")])
"""
import binascii
import struct
from datetime import datetime

CHUNK = 0x10000
EPOCH = datetime(1601, 1, 1)


def _crc(b):
    return binascii.crc32(b) & 0xFFFFFFFF


def ft(ts):
    if isinstance(ts, str):
        ts = datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S")
    d = ts - EPOCH
    return (d.days * 86400 + d.seconds) * 10_000_000 + d.microseconds * 10


def ev(event_id, channel, computer, ts, provider="Microsoft-Windows-Security-Auditing", **data):
    return {"EventID": event_id, "Channel": channel, "Computer": computer, "ts": ts, "Provider": provider,
            "Data": {k: str(v) for k, v in data.items()}}


def _hash(name):
    h = 0
    for c in name:
        h = (h * 65599 + ord(c)) & 0xFFFFFFFF
    return h & 0xFFFF


class _Buf:
    """BinXML builder; `base` is the chunk-relative offset of byte 0 of this buffer."""

    def __init__(self, base):
        self.base, self.b = base, bytearray()

    @property
    def pos(self):
        return self.base + len(self.b)

    def name(self, text, node_start):
        # name offset points right here (resident): node bytes up to the offset field were already written
        off = self.pos + 4
        self.b += struct.pack("<I", off)
        self.b += struct.pack("<IHH", 0, _hash(text), len(text)) + text.encode("utf-16-le") + b"\x00\x00"

    def element(self, name, attrs=(), children=None, sub=None):
        """attrs: [(name, sub_index)] ; sub: substitution index for the text ; children: callables."""
        start = len(self.b)
        self.b += bytes([0x41 if attrs else 0x01]) + struct.pack("<HI", 0xFFFF, 0)
        self.name(name, start)
        if attrs:
            al = len(self.b)
            self.b += struct.pack("<I", 0)
            a0 = len(self.b)
            for i, (an, idx) in enumerate(attrs):
                self.b += bytes([0x46 if i < len(attrs) - 1 else 0x06])
                self.name(an, len(self.b) - 1)
                self.b += bytes([0x0E]) + struct.pack("<HB", idx, 0x01)
            struct.pack_into("<I", self.b, al, len(self.b) - a0)
        if sub is None and not children:
            self.b += b"\x03"
        else:
            self.b += b"\x02"
            if sub is not None:
                self.b += bytes([0x0E]) + struct.pack("<HB", sub[0], sub[1])
            for c in children or ():
                c()
            self.b += b"\x04"
        struct.pack_into("<I", self.b, start + 3, len(self.b) - start - 7)


def _record_binxml(base, e):
    names = list(e["Data"])
    vals = [(0x01, e["Provider"].encode("utf-16-le")), (0x06, struct.pack("<H", int(e["EventID"]))),
            (0x11, struct.pack("<Q", ft(e["ts"]))), (0x0A, struct.pack("<Q", e["rid"])),
            (0x01, e["Channel"].encode("utf-16-le")), (0x01, e["Computer"].encode("utf-16-le"))]
    dnames = []
    for n in names:
        dnames.append((0x01, n.encode("utf-16-le")))
    for n in names:
        vals.append((0x01, e["Data"][n].encode("utf-16-le")))
    vals += dnames
    nd = len(names)

    out = _Buf(base)
    out.b += b"\x0f\x01\x01\x00"
    out.b += bytes([0x0C, 0x01]) + struct.pack("<I", 0)
    tpl_off = out.pos + 4
    out.b += struct.pack("<I", tpl_off)
    t = _Buf(tpl_off)
    t.b += struct.pack("<I", 0) + bytes(16) + struct.pack("<I", 0)
    body0 = len(t.b)
    t.b += b"\x0f\x01\x01\x00"

    def system():
        t.element("Provider", [("Name", 0)])
        t.element("EventID", sub=(1, 0x06))
        t.element("TimeCreated", [("SystemTime", 2)])
        t.element("EventRecordID", sub=(3, 0x0A))
        t.element("Channel", sub=(4, 0x01))
        t.element("Computer", sub=(5, 0x01))

    def data():
        for i in range(nd):
            t.element("Data", [("Name", 6 + nd + i)], sub=(6 + i, 0x01))

    t.element("Event", children=[lambda: t.element("System", children=[system]),
                                 lambda: t.element("EventData", children=[data])])
    t.b += b"\x00"
    struct.pack_into("<I", t.b, 20, len(t.b) - body0)
    out.b += t.b
    out.b += struct.pack("<I", len(vals))
    for typ, raw in vals:
        out.b += struct.pack("<HBB", len(raw), typ, 0)
    for typ, raw in vals:
        out.b += raw
    out.b += b"\x00"
    return bytes(out.b)


def _chunk(events, first_rid):
    c = bytearray(CHUNK)
    p = 512
    last = 512
    for i, e in enumerate(events):
        e = dict(e, rid=first_rid + i)
        body = _record_binxml(p + 24, e)
        size = 24 + len(body) + 4
        size += (-size) % 8
        rec = bytearray(size)
        rec[0:4] = b"\x2a\x2a\x00\x00"
        struct.pack_into("<IQQ", rec, 4, size, e["rid"], ft(e["ts"]))
        rec[24:24 + len(body)] = body
        struct.pack_into("<I", rec, size - 4, size)
        if p + size > CHUNK:
            raise ValueError("too many events for one chunk")
        c[p:p + size] = rec
        last = p
        p += size
    c[0:8] = b"ElfChnk\x00"
    n = len(events)
    struct.pack_into("<QQQQIII", c, 8, first_rid, first_rid + n - 1, first_rid, first_rid + n - 1, 128, last, p)
    struct.pack_into("<I", c, 52, _crc(bytes(c[512:p])))
    struct.pack_into("<I", c, 124, _crc(bytes(c[:120]) + bytes(c[128:512])))
    return bytes(c)


def _groups(events, per_chunk):
    """Split events into chunks: at most per_chunk each, fewer when the records would not fit in 64 KB."""
    out, i = [], 0
    while i < len(events):
        n = min(per_chunk, len(events) - i)
        while n > 1:
            try:
                _chunk(events[i:i + n], 1)
                break
            except ValueError:
                n = max(1, n * 2 // 3)
        out.append(events[i:i + n])
        i += n
    return out


def write(path, events, per_chunk=60, declared_chunks=None, dirty=False, corrupt_chunk=None):
    """Write events into one or more chunks. declared_chunks < real count simulates a dirty / undercounted file;
    corrupt_chunk=N overwrites the middle of chunk N with garbage (its checksum then fails)."""
    groups = _groups(events, per_chunk) or [[]]
    chunks, rid = [], 1
    for g in groups:
        chunks.append(bytearray(_chunk(g, rid)) if g else bytearray(CHUNK))
        rid += len(g)
    if corrupt_chunk is not None:
        chunks[corrupt_chunk][600:900] = b"\xff" * 300
    h = bytearray(4096)
    h[0:8] = b"ElfFile\x00"
    n = declared_chunks if declared_chunks is not None else len(chunks)
    struct.pack_into("<QQQIHHHH", h, 8, 0, max(n - 1, 0), rid, 128, 2, 3, 4096, n)
    struct.pack_into("<I", h, 120, 1 if dirty else 0)
    struct.pack_into("<I", h, 124, _crc(bytes(h[:120])))
    with open(path, "wb") as fh:
        fh.write(h)
        for c in chunks:
            fh.write(c)
    return path
