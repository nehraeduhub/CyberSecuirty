"""Minimal standard-library DNS client for the VA e-mail / DNS checks, used when dnspython is not installed.

Read-only queries (A, AAAA, MX, NS, TXT, CNAME, SOA, CAA) over UDP, falling back to TCP when the answer is
truncated. Answers are returned as text in the same form dnspython's to_text() gives, so the checks treat both
the same. The resolver is the one this machine uses (/etc/resolv.conf, or nslookup's default server on Windows).
"""
from __future__ import annotations

import ipaddress
import os
import random
import re
import socket
import struct
import subprocess

TYPES = {"A": 1, "NS": 2, "CNAME": 5, "SOA": 6, "MX": 15, "TXT": 16, "AAAA": 28, "CAA": 257}
_server_cache = []


def servers():
    if _server_cache:
        return _server_cache
    found = []
    try:
        with open("/etc/resolv.conf", encoding="utf-8") as fh:
            found = [ln.split()[1] for ln in fh if ln.strip().startswith("nameserver") and len(ln.split()) > 1]
    except OSError:
        pass
    if not found and os.name == "nt":
        try:
            out = subprocess.run(["nslookup", "localhost"], capture_output=True, text=True, timeout=8,
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
            m = re.search(r"Address:\s*([0-9a-fA-F:.]+)", out)
            if m:
                found = [m.group(1)]
        except (OSError, subprocess.SubprocessError):
            pass
    good = []
    for s in found:
        try:
            ipaddress.ip_address(s.split("%")[0])
            good.append(s.split("%")[0])
        except ValueError:
            continue
    _server_cache.extend(good or ["127.0.0.53"])
    return _server_cache


def _qname(name):
    out = b""
    for label in name.rstrip(".").split("."):
        b = label.encode("idna") if label else b""
        if not 0 < len(b) < 64:
            raise ValueError("bad DNS name")
        out += bytes([len(b)]) + b
    return out + b"\0"


def _name(msg, off, depth=0):
    labels = []
    while True:
        if off >= len(msg) or depth > 20:
            raise ValueError("bad DNS message")
        n = msg[off]
        if n & 0xC0 == 0xC0:
            ptr = struct.unpack("!H", msg[off:off + 2])[0] & 0x3FFF
            sub, _ = _name(msg, ptr, depth + 1)
            labels.append(sub.rstrip("."))
            return ".".join(x for x in labels if x) + ".", off + 2
        off += 1
        if n == 0:
            return ".".join(labels) + ".", off
        labels.append(msg[off:off + n].decode("ascii", "replace"))
        off += n


def _rdata(msg, rtype, off, ln):
    d = msg[off:off + ln]
    if rtype == 1:
        return socket.inet_ntoa(d)
    if rtype == 28:
        return socket.inet_ntop(socket.AF_INET6, d)
    if rtype in (2, 5):
        return _name(msg, off)[0]
    if rtype == 15:
        return f"{struct.unpack('!H', d[:2])[0]} {_name(msg, off + 2)[0]}"
    if rtype == 16:
        parts, i = [], 0
        while i < len(d):
            n = d[i]
            parts.append('"' + d[i + 1:i + 1 + n].decode("utf-8", "replace").replace('"', '\\"') + '"')
            i += 1 + n
        return " ".join(parts)
    if rtype == 6:
        mname, o = _name(msg, off)
        rname, o = _name(msg, o)
        nums = struct.unpack("!IIIII", msg[o:o + 20])
        return f"{mname} {rname} " + " ".join(str(x) for x in nums)
    if rtype == 257:
        flags, tlen = d[0], d[1]
        tag = d[2:2 + tlen].decode("ascii", "replace")
        return f'{flags} {tag} "{d[2 + tlen:].decode("utf-8", "replace")}"'
    return d.hex()


def _exchange(packet, server, timeout):
    fam = socket.AF_INET6 if ":" in server else socket.AF_INET
    with socket.socket(fam, socket.SOCK_DGRAM) as s:
        s.settimeout(timeout)
        s.sendto(packet, (server, 53))
        data, _ = s.recvfrom(65535)
    if len(data) > 2 and data[2] & 0x02:          # truncated: ask again over TCP
        with socket.create_connection((server, 53), timeout=timeout) as s:
            s.sendall(struct.pack("!H", len(packet)) + packet)
            want = struct.unpack("!H", s.recv(2))[0]
            data = b""
            while len(data) < want:
                chunk = s.recv(want - len(data))
                if not chunk:
                    break
                data += chunk
    return data


def query(name, rtype, timeout=8.0):
    """Return (answers as text, authenticated-data flag)."""
    t = TYPES[rtype.upper()]
    qid = random.randint(0, 0xFFFF)
    # RD + AD (ask the resolver to report DNSSEC validation, RFC 6840), with an EDNS0 OPT record and the DO bit
    packet = struct.pack("!HHHHHH", qid, 0x0120, 1, 0, 0, 1) + _qname(name) + struct.pack("!HH", t, 1)
    packet += b"\0" + struct.pack("!HHIH", 41, 1232, 0x8000, 0)
    last = None
    for server in servers():
        try:
            msg = _exchange(packet, server, timeout)
        except OSError as e:
            last = e
            continue
        if len(msg) < 12 or struct.unpack("!H", msg[:2])[0] != qid:
            continue
        flags, qd, an = struct.unpack("!HHH", msg[2:8])
        if flags & 0x000F:                          # NXDOMAIN, SERVFAIL...
            return [], False
        off = 12
        for _ in range(qd):
            _, off = _name(msg, off)
            off += 4
        out = []
        for _ in range(an):
            _, off = _name(msg, off)
            atype, _cls, _ttl, ln = struct.unpack("!HHIH", msg[off:off + 10])
            off += 10
            if atype == t:
                out.append(_rdata(msg, atype, off, ln))
            off += ln
        return out, bool(flags & 0x0020)
    if last:
        raise last
    return [], False


def resolve(name, rtype, timeout=8.0):
    try:
        return query(name, rtype, timeout)[0]
    except (OSError, ValueError, struct.error, IndexError):
        return []
