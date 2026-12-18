"""Tiny OLE compound-file writer for tests: builds an Outlook-style .msg without Outlook.

Every stream is stored in regular 512-byte sectors (the header's mini-stream cutoff is 0), which any
spec-following reader - including email_forensics.cfb_streams - accepts.
"""
import struct

MAGIC = bytes.fromhex("D0CF11E0A1B11AE1")
FREE, END, FATSECT, NOSTREAM = 0xFFFFFFFF, 0xFFFFFFFE, 0xFFFFFFFD, 0xFFFFFFFF


def _u16(s):
    return s.encode("utf-16-le")


def msg_bytes(subject, headers, body, attachments=()):
    """attachments: [(file name, bytes)]. Returns the .msg file content."""
    top = [("__substg1.0_0037001F", _u16(subject)), ("__substg1.0_007D001F", _u16(headers)),
           ("__substg1.0_1000001F", _u16(body))]
    # entries: 0 root, then top-level streams / storages chained through the right sibling
    ents = [{"name": "Root Entry", "type": 5, "child": NOSTREAM, "right": NOSTREAM, "data": None}]
    level = []
    for name, data in top:
        ents.append({"name": name, "type": 2, "child": NOSTREAM, "right": NOSTREAM, "data": data})
        level.append(len(ents) - 1)
    for i, (fname, blob) in enumerate(attachments):
        st = len(ents)
        ents.append({"name": f"__attach_version1.0_#{i:08X}", "type": 1, "child": NOSTREAM, "right": NOSTREAM, "data": None})
        level.append(st)
        kids = []
        for name, data in (("__substg1.0_3707001F", _u16(fname)), ("__substg1.0_37010102", blob)):
            ents.append({"name": name, "type": 2, "child": NOSTREAM, "right": NOSTREAM, "data": data})
            kids.append(len(ents) - 1)
        ents[st]["child"] = kids[0]
        for a, b in zip(kids, kids[1:]):
            ents[a]["right"] = b
    ents[0]["child"] = level[0]
    for a, b in zip(level, level[1:]):
        ents[a]["right"] = b

    n_dir = (len(ents) * 128 + 511) // 512
    fat = [FATSECT] + [i + 2 for i in range(n_dir - 1)] + [END]
    payload = []
    for e in ents:
        data = e["data"]
        if not data:
            e["start"], e["size"] = END, len(data or b"")
            continue
        n = (len(data) + 511) // 512
        e["start"], e["size"] = len(fat), len(data)
        fat += [len(fat) + k + 1 for k in range(n - 1)] + [END]
        payload.append(data + b"\x00" * (n * 512 - len(data)))
    if len(fat) > 128:
        raise ValueError("test .msg too large for one FAT sector")
    fat += [FREE] * (128 - len(fat))

    hdr = bytearray(512)
    hdr[0:8] = MAGIC
    struct.pack_into("<HHHHH", hdr, 24, 0x3E, 3, 0xFFFE, 9, 6)
    struct.pack_into("<I", hdr, 44, 1)            # FAT sectors
    struct.pack_into("<I", hdr, 48, 1)            # first directory sector
    struct.pack_into("<III", hdr, 56, 0, END, 0)  # mini cutoff 0 -> no mini stream; no mini FAT
    struct.pack_into("<II", hdr, 68, END, 0)      # no DIFAT sectors
    struct.pack_into("<109I", hdr, 76, 0, *([FREE] * 108))

    d = bytearray(n_dir * 512)
    for i, e in enumerate(ents):
        o = i * 128
        nm = _u16(e["name"]) + b"\x00\x00"
        d[o:o + len(nm)] = nm
        struct.pack_into("<HB", d, o + 64, len(nm), e["type"])
        d[o + 67] = 1  # black
        struct.pack_into("<III", d, o + 68, NOSTREAM, e["right"], e["child"])
        struct.pack_into("<II", d, o + 116, e["start"] if e["type"] != 5 else END, e["size"] if e["type"] == 2 else 0)
    return bytes(hdr) + struct.pack("<128I", *fat) + bytes(d) + b"".join(payload)
