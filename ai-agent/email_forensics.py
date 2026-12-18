"""Offline e-mail forensics: phishing, spoofing, business e-mail compromise (BEC) and malicious attachments.

Reads .eml (RFC 822), Outlook .msg (built-in compound-file reader, no extra package), .mbox and pasted header
text, and examines every message the way an e-mail forensic examiner does:

  headers         sender identity: From / Sender / Reply-To / Return-Path / Message-ID, display-name tricks,
                  look-alike and punycode domains, free-mail senders, mailer, time-zone and date checks
  authentication  SPF, DKIM, DMARC and composite results from the receiving server, domain alignment with the
                  visible From, and an offline DKIM body-hash check (proves whether the body was altered after
                  signing; the signature itself needs the public key from DNS, which is not fetched offline)
  delivery path   every Received hop in order with IPs, servers, protocol and delays; the origin IP; hops that go
                  back in time; private and trusted addresses are marked and never become indicators
  content         links (shown text vs real target, IP hosts, shorteners, look-alikes, risky TLDs, file-sharing
                  hosts, downloads), credential forms, tracking pixels and social-engineering wording
  attachments     MD5 / SHA-1 / SHA-256, real file type from the bytes, extension tricks (double extension, RTLO),
                  Office macros and remote templates, PDF actions, RTF objects, HTML smuggling, archive contents
  correlation     message trace / gateway / proxy / DNS / firewall logs searched for the Message-ID, sender, link
                  domains and origin IP: who else received it and who opened the links
  verdict         weighted score with reasons and ATT&CK mapping: malicious / suspicious / no malicious indicator

Nothing is fetched from the network and the evidence is only read.
"""
import base64
import email
import email.policy
import email.utils
import hashlib
import html as htmlmod
import io
import ipaddress
import re
import struct
import zipfile
from datetime import timezone

# ====================================================================== Outlook .msg (compound file binary) reader

CFB_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
_FREESECT, _ENDOFCHAIN = 0xFFFFFFFF, 0xFFFFFFFE


class CFBError(ValueError):
    pass


def cfb_streams(data, max_streams=4000):
    """{path: bytes} for every stream of an OLE compound file (Outlook .msg, legacy Office .doc / .xls)."""
    if data[:8] != CFB_MAGIC or len(data) < 512:
        raise CFBError("not an OLE compound file")
    ssz = 1 << struct.unpack_from("<H", data, 30)[0]
    msz = 1 << struct.unpack_from("<H", data, 32)[0]
    if ssz not in (512, 4096) or msz != 64:
        raise CFBError("unsupported sector size")
    n_fat, dir_start = struct.unpack_from("<I", data, 44)[0], struct.unpack_from("<I", data, 48)[0]
    cutoff, mfat_start, n_mfat = struct.unpack_from("<III", data, 56)
    difat_start, n_difat = struct.unpack_from("<II", data, 68)
    n_sec = (len(data) - ssz) // ssz + 1

    def sector(i):
        if i >= n_sec:
            raise CFBError("sector out of range")
        return data[(i + 1) * ssz:(i + 2) * ssz]
    difat = [x for x in struct.unpack_from("<109I", data, 76) if x not in (_FREESECT, _ENDOFCHAIN)]
    s, guard = difat_start, 0
    while s not in (_FREESECT, _ENDOFCHAIN) and guard < n_difat + 1:
        vals = struct.unpack("<%dI" % (ssz // 4), sector(s))
        difat += [x for x in vals[:-1] if x not in (_FREESECT, _ENDOFCHAIN)]
        s, guard = vals[-1], guard + 1
    fat = []
    for fs in difat[:n_fat]:
        fat += struct.unpack("<%dI" % (ssz // 4), sector(fs))

    def chain(start, table, limit):
        out, cur, seen = [], start, set()
        while cur not in (_FREESECT, _ENDOFCHAIN) and cur < len(table):
            if cur in seen or len(out) > limit:
                raise CFBError("loop in the sector chain")
            seen.add(cur)
            out.append(cur)
            cur = table[cur]
        return out
    dir_bytes = b"".join(sector(i) for i in chain(dir_start, fat, n_sec))
    entries = []
    for off in range(0, len(dir_bytes) - 127, 128):
        e = dir_bytes[off:off + 128]
        nlen = struct.unpack_from("<H", e, 64)[0]
        name = e[:max(0, nlen - 2)].decode("utf-16-le", "replace")
        typ = e[66]
        left, right, child = struct.unpack_from("<III", e, 68)
        start, size = struct.unpack_from("<II", e, 116)
        entries.append({"name": name, "type": typ, "left": left, "right": right, "child": child, "start": start, "size": size})
    if not entries:
        raise CFBError("no directory")
    root = entries[0]
    mini = b"".join(sector(i) for i in chain(root["start"], fat, n_sec))[:root["size"]] if root["start"] != _ENDOFCHAIN else b""
    mfat = []
    for i in chain(mfat_start, fat, n_sec) if n_mfat else []:
        mfat += struct.unpack("<%dI" % (ssz // 4), sector(i))

    def read(ent):
        size = ent["size"]
        if size < cutoff:
            parts = [mini[i * msz:(i + 1) * msz] for i in chain(ent["start"], mfat, len(mini) // msz + 1)]
        else:
            parts = [sector(i) for i in chain(ent["start"], fat, n_sec)]
        return b"".join(parts)[:size]
    out = {}

    def walk(idx, prefix, depth):
        stack = [idx]
        seen = set()
        while stack:
            i = stack.pop()
            if i >= len(entries) or i in seen or len(out) > max_streams or depth > 8:
                continue
            seen.add(i)
            e = entries[i]
            stack += [e["left"], e["right"]]
            path = f"{prefix}{e['name']}"
            if e["type"] == 2:
                out[path] = read(e)
            elif e["type"] == 1:
                walk(e["child"], path + "/", depth + 1)
    walk(root["child"], "", 0)
    return out


def _prop(streams, prefix, pid):
    for typ, enc in (("001F", "utf-16-le"), ("001E", "latin-1"), ("0102", None)):
        v = streams.get(f"{prefix}__substg1.0_{pid}{typ}")
        if v is not None:
            if enc is None:
                return v
            return v.decode(enc, "replace").rstrip("\x00")
    return None


def msg_to_mail(data):
    """Outlook .msg -> the normalised mail dict used by analyse()."""
    st = cfb_streams(data)
    hdr_text = _prop(st, "", "007D") or ""
    headers = _parse_header_block(hdr_text) if hdr_text else []
    if not headers:
        for name, pid in (("From", "0C1A"), ("Subject", "0037"), ("To", "0E04"), ("Cc", "0E03"), ("Message-ID", "1035")):
            v = _prop(st, "", pid)
            if v:
                headers.append((name, str(v)))
        addr = _prop(st, "", "5D01") or _prop(st, "", "0C1F")
        if addr and headers and headers[0][0] == "From":
            headers[0] = ("From", f'"{headers[0][1]}" <{addr}>')
    text = _prop(st, "", "1000") or ""
    html = _prop(st, "", "1013")
    if isinstance(html, bytes):
        html = html.decode("utf-8", "replace")
    atts = []
    for path in sorted({p.split("/")[0] for p in st if p.startswith("__attach_version1.0_#")}):
        pre = path + "/"
        name = _prop(st, pre, "3707") or _prop(st, pre, "3704") or path
        blob = st.get(f"{pre}__substg1.0_37010102")
        ctype = _prop(st, pre, "370E") or "application/octet-stream"
        if blob is None:
            embedded = any(p.startswith(pre + "__substg1.0_3701000D") for p in st)
            atts.append({"name": str(name), "ctype": "message/rfc822" if embedded else ctype, "data": b"",
                         "note": "embedded Outlook item (open it in Outlook and save it as .msg to examine)" if embedded else ""})
        else:
            atts.append({"name": str(name), "ctype": str(ctype), "data": blob})
    return {"format": "Outlook .msg", "headers": headers, "raw_headers": hdr_text, "raw_body": None,
            "text": text, "html": html or "", "attachments": atts}


# ====================================================================== .eml / mbox / pasted headers

def _parse_header_block(text):
    msg = email.message_from_string(text.strip("\r\n") + "\n\n", policy=email.policy.compat32)
    return [(k, _clean(v)) for k, v in msg.items()]


def _clean(v):
    try:
        parts = email.header.decode_header(str(v))
        s = "".join(p.decode(c or "utf-8", "replace") if isinstance(p, bytes) else p for p, c in parts)
    except Exception:  # noqa: BLE001
        s = str(v)
    return re.sub(r"\s*\r?\n\s+", " ", s).strip()


def eml_to_mail(data):
    raw = data.replace(b"\r\n", b"\n")
    split = raw.find(b"\n\n")
    head = raw[:split if split >= 0 else len(raw)].decode("utf-8", "replace")
    raw_body = data[data.find(b"\r\n\r\n") + 4:] if b"\r\n\r\n" in data[:split + 4 + 200] else (raw[split + 2:] if split >= 0 else b"")
    msg = email.message_from_bytes(data, policy=email.policy.default)
    texts, htmls, atts = [], [], []
    for part in msg.walk():
        if part.is_multipart():
            continue
        fn = part.get_filename()
        ctype = part.get_content_type()
        disp = (part.get("Content-Disposition") or "").lower()
        if fn or "attachment" in disp or ctype == "message/rfc822" or (
                not ctype.startswith("text/") and not ctype.startswith("multipart/")):
            try:
                payload = part.get_payload(decode=True)
                if payload is None and ctype == "message/rfc822":
                    payload = part.get_payload()[0].as_bytes() if part.get_payload() else b""
            except Exception:  # noqa: BLE001
                payload = b""
            atts.append({"name": _clean(fn or f"unnamed.{ctype.split('/')[-1]}"), "ctype": ctype, "data": payload or b""})
            continue
        try:
            t = part.get_content()
        except Exception:  # noqa: BLE001
            t = (part.get_payload(decode=True) or b"").decode("utf-8", "replace")
        (htmls if ctype == "text/html" else texts).append(str(t))
    return {"format": "RFC 822 .eml", "headers": _parse_header_block(head), "raw_headers": head, "raw_body": raw_body,
            "text": "\n".join(texts), "html": "\n".join(htmls), "attachments": atts}


def looks_like_headers(text):
    head = text[:20000]
    return bool(re.search(r"^Received:\s", head, re.M | re.I)) and bool(re.search(r"^(From|Subject|Message-ID):", head, re.M | re.I))


def load(data, name):
    """All messages in one evidence file: [mail dict]. Raises ValueError if it holds none."""
    low = name.lower()
    if data[:8] == CFB_MAGIC:
        m = msg_to_mail(data)
        m["label"] = name
        return [m]
    if low.endswith(".mbox") or data[:5] == b"From " and re.search(rb"\nFrom [^\n]+\n[A-Za-z-]+: ", data[:2_000_000]):
        chunks = re.split(rb"(?m)^From [^\n]*\n", data)
        out = []
        for i, c in enumerate(x for x in chunks if x.strip()):
            m = eml_to_mail(c)
            m["label"], m["format"] = f"{name} #{i + 1}", "mbox"
            out.append(m)
            if len(out) >= 500:
                break
        if out:
            return out
    text = data[:4_000_000].decode("utf-8", "replace")
    if low.endswith((".eml", ".msg")) or looks_like_headers(text):
        m = eml_to_mail(data)
        if not m["headers"]:
            raise ValueError("no e-mail headers found")
        m["label"] = name
        if not low.endswith(".eml") and not m["text"].strip() and not m["html"].strip():
            m["format"] = "header text"
        return [m]
    raise ValueError("not an e-mail message")


# ====================================================================== helpers

FREE_MAIL = {"gmail.com", "googlemail.com", "yahoo.com", "yahoo.co.in", "ymail.com", "outlook.com", "hotmail.com",
             "live.com", "msn.com", "aol.com", "rediffmail.com", "protonmail.com", "proton.me", "icloud.com", "me.com",
             "zoho.com", "zohomail.in", "gmx.com", "gmx.net", "mail.com", "yandex.com", "yandex.ru", "tutanota.com",
             "mail.ru", "qq.com", "163.com", "126.com", "inbox.com", "hushmail.com"}
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "cutt.ly", "rb.gy", "shorturl.at",
              "tiny.cc", "rebrand.ly", "t.ly", "s.id", "v.gd", "bl.ink", "lnkd.in", "shorte.st", "adf.ly", "qrco.de"}
FILE_HOSTS = ("drive.google.com", "docs.google.com", "forms.gle", "sites.google.com", "storage.googleapis.com",
              "firebasestorage.googleapis.com", "dropbox.com", "dropboxusercontent.com", "1drv.ms", "onedrive.live.com",
              "sharepoint.com", "box.com", "mediafire.com", "wetransfer.com", "we.tl", "mega.nz", "anonfiles.com",
              "transfer.sh", "web.app", "firebaseapp.com", "pages.dev", "workers.dev", "netlify.app", "vercel.app",
              "github.io", "glitch.me", "ngrok.io", "ngrok-free.app", "trycloudflare.com", "000webhostapp.com",
              "weebly.com", "wixsite.com", "blogspot.com", "herokuapp.com", "repl.co", "ipfs.io", "r2.dev", "notion.site",
              "typeform.com", "jotform.com", "canva.site", "telegra.ph")
RISKY_TLDS = {"zip", "mov", "xyz", "top", "click", "country", "gq", "tk", "ml", "cf", "ga", "work", "rest", "icu",
              "cyou", "buzz", "monster", "sbs", "bond", "cfd", "lol", "quest", "beauty", "hair", "support", "live",
              "online", "site", "shop", "store", "fun", "space", "website", "link", "help", "info", "biz", "ru", "su"}
BRANDS = {"microsoft": "microsoft.com", "office365": "office.com", "outlook": "outlook.com", "onedrive": "live.com",
          "sharepoint": "sharepoint.com", "google": "google.com", "gmail": "gmail.com", "paypal": "paypal.com",
          "amazon": "amazon.in", "apple": "apple.com", "icloud": "icloud.com", "netflix": "netflix.com",
          "facebook": "facebook.com", "instagram": "instagram.com", "whatsapp": "whatsapp.com", "linkedin": "linkedin.com",
          "dhl": "dhl.com", "fedex": "fedex.com", "bluedart": "bluedart.com", "indiapost": "indiapost.gov.in",
          "sbi": "sbi.co.in", "onlinesbi": "onlinesbi.sbi", "hdfcbank": "hdfcbank.com", "icicibank": "icicibank.com",
          "axisbank": "axisbank.com", "kotak": "kotak.com", "pnb": "pnbindia.in", "bankofbaroda": "bankofbaroda.in",
          "paytm": "paytm.com", "phonepe": "phonepe.com", "npci": "npci.org.in", "incometax": "incometax.gov.in",
          "gst": "gst.gov.in", "uidai": "uidai.gov.in", "aadhaar": "uidai.gov.in", "epfo": "epfindia.gov.in",
          "cert-in": "cert-in.org.in", "certin": "cert-in.org.in", "nic": "nic.in", "docusign": "docusign.net",
          "adobe": "adobe.com", "dropbox": "dropbox.com", "zoom": "zoom.us", "binance": "binance.com"}
# Government of India e-mail (NIC): mailboxes on gov.in / nic.in, served by NIC (Zimbra webmail at mail.gov.in /
# email.gov.in, and the newer mgovcloud.in service). Mail that claims a gov.in / nic.in sender must have passed
# through NIC servers; a look-alike of these domains is a classic lure against government users.
GOV_SUFFIXES = ("gov.in", "nic.in")
NIC_INFRA_RX = re.compile(r"(^|\.)(nic\.in|gov\.in|mgovcloud\.in)\.?$", re.I)
GOV_IMITATION_RX = re.compile(r"(gov[.-]?in|nic[.-]?in|mail[.-]?gov|email[.-]?gov|e-?mail[.-]?nic|kavach|"
                              r"govt?[.-]?india|india[.-]?gov|mgov)", re.I)
GOV_BODY_RX = re.compile(r"\b(ministry|government of india|govt\.? of india|nic\b|national informatics|cert-?in|mha|mod\b|"
                         r"drdo|indian army|indian navy|indian air force|iaf\b|crpf|bsf|itbp|police|cbi|niti aayog|"
                         r"pmo|prime minister|secretariat|directorate|department of)", re.I)
SECOND_LEVEL = {"co", "com", "gov", "net", "org", "ac", "edu", "nic", "res", "gen", "firm", "ind", "mil", "ltd", "plc", "nhs"}
RISKY_EXT = {".exe": "Windows program", ".scr": "screen saver (program)", ".com": "DOS program", ".pif": "program shortcut",
             ".js": "JScript", ".jse": "encoded JScript", ".vbs": "VBScript", ".vbe": "encoded VBScript", ".wsf": "Windows Script",
             ".hta": "HTML application", ".lnk": "shortcut", ".bat": "batch file", ".cmd": "batch file", ".ps1": "PowerShell",
             ".msi": "installer", ".dll": "library", ".cpl": "control-panel program", ".jar": "Java program",
             ".iso": "disk image", ".img": "disk image", ".vhd": "virtual disk", ".vhdx": "virtual disk", ".one": "OneNote",
             ".chm": "compiled help", ".reg": "registry file", ".xll": "Excel add-in", ".iqy": "Excel web query",
             ".url": "internet shortcut", ".appx": "app package", ".msix": "app package", ".svg": "SVG (can carry script)",
             ".docm": "macro document", ".xlsm": "macro workbook", ".pptm": "macro presentation", ".dotm": "macro template",
             ".xlam": "macro add-in", ".html": "HTML page", ".htm": "HTML page", ".shtml": "HTML page"}
ARCHIVE_EXT = (".zip", ".rar", ".7z", ".gz", ".tgz", ".tar", ".cab", ".arj", ".ace", ".z", ".bz2", ".xz", ".uue")
CUES = [
    ("Urgency / deadline", r"\burgent(ly)?\b|immediate(ly)?|within (24|48) hours|act now|final (notice|reminder|warning)|"
                           r"expires? (today|soon)|last chance|action required|asap|time[- ]sensitive|तुरंत"),
    ("Credentials requested", r"verify your (account|identity|email|mailbox)|confirm your (password|account|details)|"
                              r"(log ?in|sign ?in) (to|here|now)|update your (details|account|kyc|password)|re-?activate|"
                              r"password (will )?expire|mailbox (is )?(full|quota)|\bkyc\b|\botp\b|one[- ]time password"),
    ("Payment / money transfer", r"wire transfer|bank (details|account) (has |have )?(changed|updated)|new (bank )?account|"
                                 r"\binvoice\b|payment (pending|due|overdue|advice)|remittance|gift ?cards?|refund|"
                                 r"\bswift\b|\bneft\b|\brtgs\b|\bimps\b|\bupi\b|salary (revision|slip|hike)|tax refund"),
    ("Authority / impersonation", r"\b(ceo|cfo|md|managing director|director|chairman|secretary)\b|income tax department|"
                                  r"\bpolice\b|\bcourt\b|\bcbi\b|enforcement directorate|cert-?in|ministry of|government of india|"
                                  r"\bit department\b|help ?desk|system administrator"),
    ("Threat / penalty", r"legal action|arrest|penalt(y|ies)|suspend(ed)?|block(ed)?|terminat(e|ed|ion)|"
                         r"account (will be )?(closed|deactivated|locked)|fine of"),
    ("Secrecy", r"keep (this )?(confidential|between us)|do not (tell|share|discuss)|strictly confidential|"
                r"i('m| am) in a meeting|can'?t talk"),
    ("Open the attachment", r"see (the )?attached|open the attach|enable (content|editing|macros)|password (is|:)|"
                            r"download (the )?(file|document)|view (the )?document|scan the qr"),
]
TECH = {"T1566.001": "Spearphishing Attachment", "T1566.002": "Spearphishing Link", "T1566": "Phishing",
        "T1656": "Impersonation", "T1534": "Internal Spearphishing", "T1204.001": "User Execution: Malicious Link",
        "T1204.002": "User Execution: Malicious File", "T1027.006": "HTML Smuggling", "T1221": "Template Injection",
        "T1059.005": "Visual Basic", "T1583.001": "Acquire Infrastructure: Domains", "T1598.003": "Spearphishing for Information",
        "T1036.007": "Double File Extension", "T1036.002": "Right-to-Left Override", "T1553.005": "Mark-of-the-Web Bypass",
        "T1114.003": "Email Forwarding Rule", "T1586.002": "Compromise Accounts: Email Accounts", "T1608.005": "Link Target",
        "T1027.002": "Software Packing"}


def is_gov(domain):
    d = (domain or "").lower().strip(".")
    return any(d == x or d.endswith("." + x) for x in GOV_SUFFIXES)


def addr_of(v):
    name, addr = email.utils.parseaddr(v or "")
    return (name or "").strip().strip('"'), (addr or "").strip().lower()


def dom_of(addr):
    return addr.rsplit("@", 1)[-1].lower().strip(".>") if "@" in (addr or "") else ""


def org_domain(d):
    labels = [x for x in (d or "").lower().strip(".").split(".") if x]
    if len(labels) >= 3 and labels[-2] in SECOND_LEVEL and len(labels[-1]) == 2:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


def defang(v):
    v = str(v)
    v = re.sub(r"^http", "hxxp", v, flags=re.I)
    return re.sub(r"\.(?=[^.]*$)", "[.]", v) if "://" not in v else re.sub(r"\.(?=[a-z0-9-]+(/|$|:))", "[.]", v, count=1, flags=re.I)


def _ipkind(ip, inv):
    try:
        import case_intel
        kind, cat = case_intel._ip_info(ip, inv)
        return kind or "skip", cat
    except Exception:  # noqa: BLE001
        try:
            return ("asset", "private") if ipaddress.ip_address(ip).is_private else ("public", "")
        except ValueError:
            return "skip", ""


def _lev(a, b):
    if abs(len(a) - len(b)) > 2:
        return 3
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _skeleton(s):
    s = s.lower()
    for a, b in (("rn", "m"), ("vv", "w"), ("cl", "d"), ("0", "o"), ("1", "l"), ("i", "l"), ("3", "e"), ("5", "s"),
                 ("@", "a"), ("$", "s"), ("-", ""), ("_", "")):
        s = s.replace(a, b)
    return s


def lookalike(domain, protected):
    """Why `domain` looks like one of the protected / brand domains ('' if it does not)."""
    d = (domain or "").lower()
    if not d:
        return ""
    od = org_domain(d)
    label = od.split(".")[0]
    if is_gov(d):
        return ""
    if GOV_IMITATION_RX.search(d):
        return "imitates a Government of India domain (gov.in / nic.in)"
    if d.startswith("xn--") or ".xn--" in d:
        return "punycode (internationalised) domain: letters may imitate another domain"
    for p in protected:
        pod = org_domain(p)
        if not pod or od == pod:
            continue
        pl = pod.split(".")[0]
        if len(pl) >= 4 and (_lev(label, pl) <= (1 if len(pl) < 7 else 2) or _skeleton(label) == _skeleton(pl)):
            return f"look-alike of {pod}"
    for brand, real in BRANDS.items():
        if od == org_domain(real) or od.endswith("." + org_domain(real)):
            continue
        if len(brand) >= 3 and re.search(rf"(^|[.-]){re.escape(brand)}([.-]|$)", d) and not d.endswith(org_domain(real)):
            return f"uses the brand '{brand}' in a domain that does not belong to it ({org_domain(real)})"
        if len(brand) >= 5 and _lev(label, brand) == 1:
            return f"look-alike of the brand '{brand}'"
    return ""


def _header(headers, name, all_=False):
    vals = [v for k, v in headers if k.lower() == name.lower()]
    return vals if all_ else (vals[0] if vals else "")


def _date(v):
    try:
        d = email.utils.parsedate_to_datetime(v)
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return d
    except Exception:  # noqa: BLE001
        return None


def _fmt(d):
    return d.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC") if d else ""


# ====================================================================== delivery path

RX_IP = re.compile(r"\[(?:IPv6:)?([0-9a-fA-F:.]{3,45})\]|\((?:[^()]*?\s)?\[?((?:\d{1,3}\.){3}\d{1,3})\]?\)|"
                   r"\b((?:\d{1,3}\.){3}\d{1,3})\b")


def parse_received(v):
    v = re.sub(r"\s+", " ", v or "").strip()
    date_part = v.rsplit(";", 1)[1].strip() if ";" in v else ""
    body = v.rsplit(";", 1)[0] if ";" in v else v
    m_from = re.search(r"\bfrom\s+(.+?)(?=\s+by\s|\s+via\s|\s+with\s|\s+id\s|\s+for\s|$)", body, re.I)
    m_by = re.search(r"\bby\s+(\S+)", body, re.I)
    m_with = re.search(r"\bwith\s+(\S+)", body, re.I)
    m_for = re.search(r"\bfor\s+<?([^\s;>]+@[^\s;>]+)>?", body, re.I)
    frm = m_from.group(1) if m_from else ""
    ip = ""
    for m in RX_IP.finditer(frm):
        cand = next(g for g in m.groups() if g)
        try:
            ipaddress.ip_address(cand)
            ip = cand
            break
        except ValueError:
            continue
    helo = frm.split()[0] if frm else ""
    rdns = ""
    m_r = re.search(r"\(([a-z0-9.-]+\.[a-z]{2,})[\s\[]", frm, re.I)
    if m_r:
        rdns = m_r.group(1)
    return {"from": helo, "rdns": rdns, "ip": ip, "by": (m_by.group(1) if m_by else "").rstrip(";"),
            "with": m_with.group(1) if m_with else "", "for": m_for.group(1) if m_for else "",
            "date": _date(date_part), "raw": v[:400]}


def delivery_path(headers, inv):
    hops = [parse_received(v) for v in _header(headers, "Received", True)][::-1]   # oldest first
    issues = []
    prev = None
    for i, h in enumerate(hops, 1):
        h["n"] = i
        h["kind"], h["cat"] = _ipkind(h["ip"], inv) if h["ip"] else ("", "")
        h["delay"] = None
        h["note"] = []
        if any(x and NIC_INFRA_RX.search(x.strip("[]()")) for x in (h["from"], h["rdns"])):
            h["note"].append("NIC mail server")
        if h["kind"] == "asset":
            h["note"].append("trusted / private network" if h["cat"] not in ("private", "") else "private address")
        if prev and prev["date"] and h["date"]:
            dt = (h["date"] - prev["date"]).total_seconds()
            h["delay"] = dt
            if dt < -300:
                h["note"].append(f"time goes back {_secs(-dt)}: forged hop or clock error")
                issues.append(f"Hop {i} is timestamped {_secs(-dt)} before hop {i - 1}: a forged Received header or a wrong clock.")
            elif dt > 3600:
                h["note"].append(f"delayed {_secs(dt)}")
        if h["with"] and re.match(r"^(smtp|esmtp)$", h["with"], re.I) and i > 1:
            h["note"].append("no TLS")
        prev = h if h["date"] else prev
    origin = next((h for h in hops if h["kind"] == "public" and "NIC mail server" not in h["note"]), None)
    xoip = _header(headers, "X-Originating-IP").strip("[] ") or _header(headers, "X-Sender-IP").strip("[] ")
    total = None
    dated = [h for h in hops if h["date"]]
    if len(dated) >= 2:
        total = (dated[-1]["date"] - dated[0]["date"]).total_seconds()
    return {"hops": hops, "origin": origin, "x_originating_ip": xoip, "issues": issues, "total_seconds": total}


def _secs(s):
    s = abs(int(s or 0))
    if s < 90:
        return f"{s} s"
    if s < 5400:
        return f"{s // 60} min"
    if s < 172800:
        return f"{s / 3600:.1f} h"
    return f"{s / 86400:.1f} days"


# ====================================================================== authentication

def auth_results(headers):
    ar = _header(headers, "Authentication-Results", True) + _header(headers, "ARC-Authentication-Results", True)
    top = ar[0] if ar else ""
    out = {"spf": "", "dkim": "", "dmarc": "", "compauth": "", "server": "", "dkim_domain": "", "spf_domain": "",
           "dmarc_policy": "", "raw": top[:600]}
    if top:
        out["server"] = top.split(";", 1)[0].strip()[:80]
        for k in ("spf", "dkim", "dmarc", "compauth"):
            m = re.search(rf"\b{k}=(\w+)", top, re.I)
            if m:
                out[k] = m.group(1).lower()
        m = re.search(r"header\.d=([\w.-]+)|header\.i=@?([\w.-]+)", top, re.I)
        if m:
            out["dkim_domain"] = (m.group(1) or m.group(2) or "").lower()
        m = re.search(r"smtp\.mailfrom=([^\s;]+)", top, re.I)
        if m:
            out["spf_domain"] = dom_of(m.group(1)) or m.group(1).lower()
        m = re.search(r"dmarc=\w+\s*\(([^)]*)\)", top, re.I)
        if m:
            pm = re.search(r"\bp=(\w+)", m.group(1), re.I)
            out["dmarc_policy"] = pm.group(1).lower() if pm else ""
    if not out["spf"]:
        rs = _header(headers, "Received-SPF")
        if rs:
            out["spf"] = rs.split()[0].lower().strip(":")
    return out


def dkim_signatures(headers):
    sigs = []
    for v in _header(headers, "DKIM-Signature", True):
        tags = {}
        for part in re.sub(r"\s+", "", v).split(";"):
            if "=" in part:
                k, _, val = part.partition("=")
                tags[k.lower()] = val
        sigs.append(tags)
    return sigs


def _canon_body(body, how):
    body = body.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    lines = body.split(b"\n")
    if how == "relaxed":
        lines = [re.sub(rb"[ \t]+", b" ", ln).rstrip(b" \t") for ln in lines]
    while lines and lines[-1] == b"":
        lines.pop()
    if not lines:
        return b"" if how == "relaxed" else b"\r\n"
    return b"\r\n".join(lines) + b"\r\n"


def dkim_body_check(sig, raw_body):
    """Offline check of the DKIM body hash (bh=). True / False, or None if it cannot be checked."""
    if raw_body is None or not sig.get("bh"):
        return None
    canon = (sig.get("c") or "simple/simple").split("/")
    how = canon[1] if len(canon) > 1 else "simple"
    body = _canon_body(raw_body, how)
    if sig.get("l", "").isdigit():
        body = body[:int(sig["l"])]
    alg = hashlib.sha1 if (sig.get("a") or "").endswith("sha1") else hashlib.sha256
    return base64.b64encode(alg(body).digest()).decode() == sig["bh"]


# ====================================================================== content

RX_URL = re.compile(r"\b(?:https?|hxxps?|ftp)://[^\s<>\"'()\]]+|\bwww\.[a-z0-9-]+\.[a-z]{2,}[^\s<>\"'()]*", re.I)
RX_HREF = re.compile(r"<a\b[^>]*?href\s*=\s*([\"'])(.*?)\1[^>]*>(.*?)</a>", re.I | re.S)
RX_TAG = re.compile(r"<[^>]+>")


def _host(url):
    m = re.match(r"^[a-z][a-z0-9+.-]*://(?:[^@/]*@)?([^/:?#]+)", url.strip(), re.I)
    if not m and url.lower().startswith("www."):
        return url.split("/")[0].lower()
    return (m.group(1) if m else "").lower().strip(".")


def html_text(html):
    try:
        import case_intel
        return case_intel.html_to_text(html)[0]
    except Exception:  # noqa: BLE001
        return htmlmod.unescape(RX_TAG.sub(" ", html))


def links(mail, protected):
    out, seen = [], set()
    for _, href, inner in RX_HREF.findall(mail["html"] or ""):
        href = htmlmod.unescape(href.strip())
        shown = re.sub(r"\s+", " ", htmlmod.unescape(RX_TAG.sub(" ", inner))).strip()
        out.append({"url": href, "shown": shown[:160]})
    shown_texts = {x["shown"].lower().rstrip("/") for x in out if x["shown"]}
    text = (mail["text"] or "") + "\n" + html_text(mail["html"] or "")
    for u in RX_URL.findall(text):
        u = u.rstrip(".,;:!")
        if u.lower().rstrip("/") in shown_texts:
            continue          # the visible text of a link, not a link of its own
        out.append({"url": u, "shown": ""})
    res = []
    for x in out:
        u = x["url"]
        if not u or u.lower().startswith(("mailto:", "tel:", "#", "cid:")):
            continue
        key = u.lower()
        if key in seen:
            continue
        seen.add(key)
        host = _host(u)
        issues = []
        low = u.lower()
        if low.startswith(("javascript:", "data:", "vbscript:")):
            issues.append(("critical", "script or data URI in a link"))
        if host:
            try:
                ipaddress.ip_address(host)
                issues.append(("high", "link points to a bare IP address"))
            except ValueError:
                pass
            if org_domain(host) in SHORTENERS or host in SHORTENERS:
                issues.append(("medium", "URL shortener hides the real destination"))
            la = lookalike(host, protected)
            if la:
                issues.append(("high", la))
            tld = host.rsplit(".", 1)[-1]
            if tld in RISKY_TLDS:
                issues.append(("low", f"top-level domain .{tld} is often abused"))
            if any(host == h or host.endswith("." + h) for h in FILE_HOSTS):
                issues.append(("medium", "file-sharing / free-hosting service (often abused for phishing)"))
            if x["shown"]:
                sh = _host(x["shown"]) or (x["shown"].lower() if re.match(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$", x["shown"].lower()) else "")
                if sh and org_domain(sh) != org_domain(host):
                    issues.append(("high", f"shown text '{x['shown'][:60]}' hides the real target {host}"))
        if "@" in re.sub(r"^[a-z]+://", "", low).split("/")[0]:
            issues.append(("high", "user-info trick: the part before @ is not the real host"))
        if re.search(r"\.(exe|scr|js|vbs|hta|iso|img|zip|rar|7z|lnk|msi|docm|xlsm|html?|one|apk)(\?|$)", low.split("#")[0]):
            issues.append(("high", "link downloads a file"))
        if low.startswith("http://") and re.search(r"log ?in|sign ?in|verify|account|password|secure|update|bank", low):
            issues.append(("medium", "login-style page without HTTPS"))
        res.append({"url": u[:500], "host": host, "shown": x["shown"], "issues": issues,
                    "risk": _worst([s for s, _ in issues]) if issues else "none"})
        if len(res) >= 200:
            break
    return res


def _worst(sevs):
    for s in ("critical", "high", "medium", "low", "info"):
        if s in sevs:
            return s
    return "none"


def content_cues(mail):
    text = ((mail["text"] or "") + "\n" + html_text(mail["html"] or ""))[:300000]
    subj = _header(mail["headers"], "Subject")
    blob = f"{subj}\n{text}"
    cues = []
    for name, rx in CUES:
        for where, src in (("subject", subj), ("body", text)):
            m = re.search(rx, src or "", re.I)
            if m:
                st = max(0, m.start() - 60)
                cues.append({"cue": name, "where": where,
                             "quote": re.sub(r"\s+", " ", src[st:m.end() + 60]).strip()[:180]})
                break
    html = mail["html"] or ""
    forms = re.findall(r"<form\b[^>]*>", html, re.I)
    pw = bool(re.search(r"<input\b[^>]*type\s*=\s*[\"']?password", html, re.I))
    pixel = len(re.findall(r"<img\b[^>]*(?:width\s*=\s*[\"']?[01][\"'\s>]|height\s*=\s*[\"']?[01][\"'\s>])[^>]*>", html, re.I))
    hidden = bool(re.search(r"display\s*:\s*none|font-size\s*:\s*0|visibility\s*:\s*hidden", html, re.I))
    qr = bool(re.search(r"\bqr ?code\b|scan (the|this) (qr|code)", blob, re.I))
    return {"cues": cues, "forms": len(forms), "password_field": pw, "tracking_pixels": pixel, "hidden_text": hidden,
            "qr": qr, "words": len(text.split())}


# ====================================================================== attachments

def file_type(data, name=""):
    d = data[:4096]
    if d[:2] == b"MZ":
        return "Windows executable (PE)"
    if d[:4] == b"\x7fELF":
        return "Linux executable (ELF)"
    if d[:4] == b"%PDF":
        return "PDF document"
    if d[:8] == CFB_MAGIC:
        return "OLE compound file (Office 97-2003 / .msg)"
    if d[:4] == b"PK\x03\x04":
        try:
            z = zipfile.ZipFile(io.BytesIO(data))
            names = z.namelist()
            if "[Content_Types].xml" in names:
                if any(n.startswith("word/") for n in names):
                    return "Word document (OOXML)"
                if any(n.startswith("xl/") for n in names):
                    return "Excel workbook (OOXML)"
                if any(n.startswith("ppt/") for n in names):
                    return "PowerPoint (OOXML)"
                return "Office Open XML"
            if "META-INF/MANIFEST.MF" in names:
                return "Java archive (JAR)"
            if "AndroidManifest.xml" in names:
                return "Android app (APK)"
        except zipfile.BadZipFile:
            pass
        return "ZIP archive"
    if d[:6] == b"7z\xbc\xaf\x27\x1c":
        return "7-Zip archive"
    if d[:4] == b"Rar!":
        return "RAR archive"
    if d[:2] == b"\x1f\x8b":
        return "gzip archive"
    if d[:4] == b"MSCF":
        return "Cabinet archive"
    if d[:4] == b"L\x00\x00\x00" and d[4:8] == b"\x01\x14\x02\x00":
        return "Windows shortcut (LNK)"
    if len(data) > 0x8006 and data[0x8001:0x8006] == b"CD001":
        return "ISO disk image"
    if d[:16] == bytes.fromhex("E4525C7B8CD8A74DAEB15378D02996D3"):
        return "OneNote document"
    if d[:5] == b"{\\rtf":
        return "RTF document"
    if d[:4] in (b"\x89PNG",) or d[:3] == b"\xff\xd8\xff" or d[:4] in (b"GIF8",):
        return "image"
    low = d.lower()
    if b"<svg" in low[:600]:
        return "SVG image"
    if b"<html" in low or b"<!doctype html" in low or b"<script" in low or b"<body" in low:
        return "HTML page"
    if re.search(rb"(?i)wscript|createobject\(|activexobject", d):
        return "script (VBScript / JScript)"
    if re.search(rb"(?i)^\s*(\$|param\(|function |invoke-|iex)", d):
        return "PowerShell script"
    if not data:
        return "empty"
    if sum(32 <= c < 127 or c in (9, 10, 13) for c in d) > 0.95 * len(d):
        return "text"
    return "binary data"


EXT_FAMILY = {"Windows executable (PE)": (".exe", ".dll", ".scr", ".com", ".sys", ".cpl", ".ocx", ".msi"),
              "PDF document": (".pdf",), "Word document (OOXML)": (".docx", ".docm", ".dotx", ".dotm"),
              "Excel workbook (OOXML)": (".xlsx", ".xlsm", ".xltx", ".xltm", ".xlam"),
              "PowerPoint (OOXML)": (".pptx", ".pptm", ".ppsx", ".potx"),
              "OLE compound file (Office 97-2003 / .msg)": (".doc", ".xls", ".ppt", ".msg", ".dot", ".xlt", ".pub", ".msi"),
              "ZIP archive": (".zip",), "RAR archive": (".rar",), "7-Zip archive": (".7z",),
              "Windows shortcut (LNK)": (".lnk",), "ISO disk image": (".iso", ".img"), "RTF document": (".rtf", ".doc"),
              "HTML page": (".html", ".htm", ".shtml", ".xhtml", ".svg"), "image": (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp")}


def examine_attachment(a):
    data = a.get("data") or b""
    name = a.get("name") or "unnamed"
    low = name.lower()
    real = file_type(data, name) if data else ("embedded item" if a.get("note") else "empty")
    ext = "." + low.rsplit(".", 1)[-1] if "." in low else ""
    findings = []

    def add(sev, text, tech=""):
        findings.append({"severity": sev, "text": text, "technique": tech})
    if "\u202e" in name:
        add("critical", "right-to-left override character hides the real extension", "T1036.002")
    parts = low.split(".")
    if len(parts) >= 3 and "." + parts[-1] in RISKY_EXT and len(parts[-2]) <= 4 and parts[-2] in (
            "pdf", "doc", "docx", "xls", "xlsx", "jpg", "jpeg", "png", "txt", "rtf", "ppt", "pptx", "mp4", "zip"):
        add("critical", f"double extension: looks like .{parts[-2]} but is {RISKY_EXT['.' + parts[-1]]}", "T1036.007")
    if re.search(r"\s{5,}\.\w+$", name):
        add("high", "many spaces before the extension hide it")
    if ext in RISKY_EXT and ext not in (".html", ".htm", ".shtml", ".svg"):
        add("critical" if ext in (".exe", ".scr", ".js", ".jse", ".vbs", ".vbe", ".hta", ".lnk", ".wsf", ".bat", ".cmd",
                                  ".ps1", ".cpl", ".jar", ".com", ".pif", ".xll", ".iqy") else "high",
            f"{RISKY_EXT[ext]} attachment", "T1204.002")
    if real.startswith("Windows executable") and ext not in EXT_FAMILY[real]:
        add("critical", f"the file is a Windows program although it is named {ext or 'without extension'}", "T1036.007")
    fam = EXT_FAMILY.get(real)
    if fam and ext and ext not in fam and real not in ("image",) and not findings:
        add("medium", f"extension {ext} does not match the content ({real})")
    if real in ("ISO disk image",) or ext in (".iso", ".img", ".vhd", ".vhdx"):
        add("high", "disk image: files inside lose the Mark-of-the-Web", "T1553.005")
    if real == "OneNote document":
        add("high", "OneNote attachment (used to embed scripts behind buttons)", "T1204.002")
    members = []
    if data[:4] == b"PK\x03\x04":
        try:
            z = zipfile.ZipFile(io.BytesIO(data))
            infos = z.infolist()
            names = [i.filename for i in infos]
            enc = any(i.flag_bits & 0x1 for i in infos)
            if real.endswith("(OOXML)") or real == "Office Open XML":
                if any(n.lower().endswith("vbaproject.bin") for n in names):
                    add("critical", "Office document with VBA macros", "T1059.005")
                for n in names:
                    if n.endswith(".rels") and len(names) < 2000:
                        try:
                            rel = z.read(n)[:200000].decode("utf-8", "replace")
                        except Exception:  # noqa: BLE001
                            continue
                        for m in re.finditer(r'Target="([^"]+)"[^>]*TargetMode="External"', rel):
                            t = m.group(1)
                            if re.search(r"attachedTemplate|oleObject|frame", rel[max(0, m.start() - 300):m.end()], re.I) \
                                    or re.match(r"https?://|\\\\", t, re.I) and not re.search(r"schemas\.openxmlformats|purl\.org|w3\.org", t):
                                add("critical" if re.search(r"attachedTemplate|oleObject", rel, re.I) else "medium",
                                    f"remote template / external object: {t[:160]}", "T1221")
                                break
                if any(n.lower().startswith(("word/embeddings/", "xl/embeddings/", "ppt/embeddings/")) for n in names):
                    add("medium", "embedded objects inside the document")
            else:
                for i in infos[:500]:
                    me = "." + i.filename.lower().rsplit(".", 1)[-1] if "." in i.filename else ""
                    members.append({"name": i.filename[:200], "bytes": i.file_size, "encrypted": bool(i.flag_bits & 0x1),
                                    "risky": me in RISKY_EXT or me in ARCHIVE_EXT})
                risky = [m["name"] for m in members if m["risky"]]
                if enc:
                    add("high", "password-protected archive (hides its content from mail scanners)", "T1027.002")
                if risky:
                    add("critical" if any(r.lower().endswith(tuple(k for k in RISKY_EXT if k not in (".html", ".htm")))
                                          for r in risky) else "high",
                        "archive contains " + ", ".join(risky[:5]), "T1204.002")
        except (zipfile.BadZipFile, RuntimeError, OSError):
            add("low", "archive could not be opened")
    if data[:8] == CFB_MAGIC:
        try:
            names = [p.lower() for p in cfb_streams(data, 2000)]
            if any(("vba" in p.split("/")) or p.endswith(("_vba_project", "/dir")) or p.startswith("macros/") for p in names):
                add("critical", "legacy Office file with VBA macros", "T1059.005")
            if any("objectpool" in p or p.endswith("\x01ole10native") for p in names):
                add("medium", "embedded OLE objects")
        except Exception:  # noqa: BLE001
            pass
    if real == "PDF document":
        body = data[:20_000_000]
        for rx, sev, txt in ((rb"/JavaScript|/JS\b", "high", "PDF with JavaScript"),
                             (rb"/Launch", "critical", "PDF Launch action (runs a program)"),
                             (rb"/OpenAction|/AA\b", "medium", "PDF runs an action when opened"),
                             (rb"/EmbeddedFile", "high", "PDF with an embedded file"),
                             (rb"/AcroForm", "low", "PDF form"),
                             (rb"/URI\s*\(", "low", "PDF with links")):
            if re.search(rx, body):
                add(sev, txt, "T1204.002" if sev in ("high", "critical") else "")
        if re.search(rb"/Encrypt", body):
            add("medium", "encrypted PDF")
    if real == "RTF document":
        if re.search(rb"\\objdata|\\objupdate|\\objocx", data[:20_000_000], re.I):
            add("high", "RTF with embedded objects (exploit carrier, e.g. CVE-2017-11882)", "T1204.002")
        if re.search(rb"equation\.3|0002CE02", data[:20_000_000], re.I):
            add("critical", "RTF with Equation Editor object (CVE-2017-11882 / CVE-2018-0802)", "T1203")
    if real in ("HTML page", "SVG image"):
        h = data[:5_000_000].decode("utf-8", "replace")
        smug = re.search(r"atob\s*\(|new\s+Blob\s*\(|msSaveOrOpenBlob|createObjectURL|\.download\s*=|"
                         r"data:application/(?:octet-stream|x-msdownload|zip)", h, re.I)
        if smug:
            add("critical", "HTML smuggling: the page builds and downloads a file in the browser", "T1027.006")
        if re.search(r"<form\b", h, re.I) or re.search(r"type\s*=\s*[\"']?password", h, re.I):
            add("high", "HTML attachment with a log-in form (credential phishing page)", "T1566.002")
        if re.search(r"<script\b", h, re.I) and not smug:
            add("medium", "HTML attachment runs script")
        if re.search(r"window\.location|location\.(href|replace)|http-equiv\s*=\s*[\"']?refresh", h, re.I):
            add("medium", "HTML attachment redirects to a web site")
    if ext in ARCHIVE_EXT and not members and data[:4] != b"PK\x03\x04" and data:
        add("medium", f"{real}: contents not listed (not a ZIP)")
    sev = _worst([f["severity"] for f in findings]) if findings else "none"
    return {"name": name, "ctype": a.get("ctype") or "", "bytes": len(data), "real_type": real, "ext": ext,
            "md5": hashlib.md5(data).hexdigest() if data else "", "sha1": hashlib.sha1(data).hexdigest() if data else "",
            "sha256": hashlib.sha256(data).hexdigest() if data else "", "findings": findings, "risk": sev,
            "members": members[:60], "note": a.get("note", "")}


# ====================================================================== one message

WEIGHT = {"critical": 45, "high": 20, "medium": 8, "low": 3, "info": 0}


def analyse(mail, inv=None, protected=()):
    h = mail["headers"]
    reasons = []

    def why(sev, text, tech="", area="headers"):
        reasons.append({"severity": sev, "text": text, "technique": tech, "area": area})
    from_name, from_addr = addr_of(_header(h, "From"))
    _, rp_addr = addr_of(_header(h, "Return-Path"))
    rt_name, rt_addr = addr_of(_header(h, "Reply-To"))
    _, sender_addr = addr_of(_header(h, "Sender"))
    to = [a.lower() for _, a in email.utils.getaddresses(_header(h, "To", True) + _header(h, "Cc", True)) if a]
    fd, rpd, rtd = dom_of(from_addr), dom_of(rp_addr), dom_of(rt_addr)
    mid = _header(h, "Message-ID").strip()
    mid_dom = dom_of(mid.strip("<>")) if "@" in mid else ""
    subject = _header(h, "Subject")
    date_h = _header(h, "Date")
    date = _date(date_h)
    mailer = _header(h, "X-Mailer") or _header(h, "User-Agent")
    protected = sorted({org_domain(x) for x in protected if x} | {org_domain(dom_of(x)) for x in to if dom_of(x)} - set(FREE_MAIL))
    # ---- identity
    checks = []

    def chk(name, ok, detail, sev="medium", tech=""):
        checks.append({"check": name, "result": "Pass" if ok is True else ("Fail" if ok is False else "n/a"), "detail": detail})
        if ok is False:
            why(sev, f"{name}: {detail}", tech)
    if not from_addr:
        chk("From address", False, "no valid From address", "medium")
    if rp_addr:
        same = org_domain(rpd) == org_domain(fd)
        chk("Return-Path matches From", same, f"Return-Path {rp_addr}, From {from_addr}" if not same else f"{rpd}", "low")
    if rt_addr:
        same = org_domain(rtd) == org_domain(fd)
        chk("Reply-To matches From", same,
            f"replies go to {rt_addr}, not to {from_addr} (BEC pattern: the attacker reads the answers)" if not same else rtd,
            "high" if rtd in FREE_MAIL or not same else "medium", "T1656")
    if sender_addr and org_domain(dom_of(sender_addr)) != org_domain(fd):
        chk("Sender matches From", False, f"sent on behalf: Sender {sender_addr}", "low")
    m_dn = re.search(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", from_name or "")
    if m_dn and dom_of(m_dn.group(0).lower()) != fd:
        chk("Display name", False, f"display name shows {m_dn.group(0)} but the message is from {from_addr}", "high", "T1656")
    elif from_name:
        brand = next((b for b in BRANDS if re.search(rf"\b{re.escape(b)}\b", from_name.lower())), None)
        if brand and not fd.endswith(org_domain(BRANDS[brand])):
            chk("Display name", False, f"display name '{from_name}' names {brand} but the domain is {fd}", "high", "T1656")
        else:
            checks.append({"check": "Display name", "result": "Pass", "detail": from_name})
    la = lookalike(fd, protected)
    if la:
        chk("Sender domain", False, f"{fd}: {la}", "high", "T1583.001")
    elif fd:
        checks.append({"check": "Sender domain", "result": "Pass", "detail": fd})
    if fd in FREE_MAIL:
        checks.append({"check": "Free-mail sender", "result": "Note", "detail": f"{fd} is a free e-mail service"})
        if re.search(r"\b(ceo|cfo|director|manager|accounts|finance|hr|admin|support|bank|police|officer|govt|government)\b",
                     (from_name or "").lower()):
            why("medium", f"official-sounding name '{from_name}' on a free e-mail account ({fd})", "T1656")
    if mid_dom and fd and org_domain(mid_dom) != org_domain(fd) and not re.search(
            r"outlook|google|gmail|amazonses|sendgrid|mailgun|mailchimp|mandrillapp|sparkpost|zoho|yahoo|protonmail|"
            r"mimecast|proofpoint|messagelabs|pphosted|rediff", mid_dom):
        checks.append({"check": "Message-ID domain", "result": "Note",
                       "detail": f"Message-ID created by {mid_dom}, not {fd} (another mail system sent it)"})
    if mailer and re.search(r"phpmailer|sendmail\.php|python|swiftmailer|massmail|atomic mail|gammadyne|leaf ?php|"
                            r"bulk|emkei|anonymous", mailer, re.I):
        why("medium", f"bulk / script mailer: {mailer[:80]}", "")
    # ---- path
    path = delivery_path(h, inv)
    for x in path["issues"]:
        why("medium", x, "", "path")
    origin = path["origin"]
    if date and path["hops"]:
        first = next((x["date"] for x in path["hops"] if x["date"]), None)
        if first and (date - first).total_seconds() > 3600 * 6:
            why("low", f"Date header is {_secs((date - first).total_seconds())} after the first server received it", "", "path")
        if first and (first - date).total_seconds() > 86400 * 2:
            why("low", f"Date header is {_secs((first - date).total_seconds())} before delivery started (old or forged date)",
                "", "path")
    xo = path["x_originating_ip"]
    xo_kind = _ipkind(xo, inv)[0] if xo else ""
    # ---- authentication
    au = auth_results(h)
    sigs = dkim_signatures(h)
    bh = []
    for s in sigs:
        ok = dkim_body_check(s, mail.get("raw_body"))
        bh.append({"domain": s.get("d", ""), "selector": s.get("s", ""), "algorithm": s.get("a", ""),
                   "canon": s.get("c", "simple/simple"), "headers": s.get("h", ""), "body_hash_ok": ok})
        if ok is False:
            why("high", f"DKIM body hash for {s.get('d', '?')} does not match: the body was changed after it was signed "
                        f"(or the file was re-saved)", "", "auth")
    aligned_dkim = any(org_domain(s.get("d", "")) == org_domain(fd) for s in sigs) if fd else False
    if au["spf"] in ("fail", "softfail"):
        why("high" if au["spf"] == "fail" else "medium", f"SPF {au['spf']}: the sending server is not allowed to send for "
                                                         f"{au['spf_domain'] or rpd or fd}", "T1656", "auth")
    if au["dkim"] == "fail":
        why("medium", "DKIM fail: the signature does not verify", "", "auth")
    if au["dmarc"] == "fail":
        why("high", f"DMARC fail for {fd}: the visible From domain is not authenticated (spoofed or unauthorised sender)",
            "T1656", "auth")
    if au["compauth"] == "fail":
        why("high", "Microsoft composite authentication failed (spoofing)", "T1656", "auth")
    if not au["spf"] and not au["dkim"] and not au["dmarc"] and not sigs:
        why("info", "no authentication results in the headers (internal mail, or headers were stripped)", "", "auth")
    if sigs and not aligned_dkim and fd and au["dmarc"] != "pass":
        why("low", f"DKIM signed by {', '.join(sorted({s.get('d', '') for s in sigs}))}, not by the From domain {fd}", "", "auth")
    # ---- NIC / Government of India mail
    nic = nic_checks(fd, from_name, subject, path, au, mailer, xo, xo_kind, why)
    # ---- content
    lk = links(mail, protected)
    for x in lk:
        for sev, txt in x["issues"]:
            why(sev, f"link {defang(x['host'] or x['url'][:60])}: {txt}", "T1566.002", "links")
    cc = content_cues(mail)
    if cc["forms"] or cc["password_field"]:
        why("high", "the message body contains a form" + (" with a password field" if cc["password_field"] else ""),
            "T1598.003", "content")
    if cc["hidden_text"]:
        why("low", "hidden text in the HTML body (used to fool spam filters)", "", "content")
    if cc["qr"]:
        why("medium", "asks the reader to scan a QR code (quishing: the link bypasses mail scanners)", "T1566.002", "content")
    n_cue = len(cc["cues"])
    if n_cue >= 3:
        why("medium", f"{n_cue} social-engineering cues: " + ", ".join(c["cue"].lower() for c in cc["cues"]), "T1566", "content")
    elif n_cue:
        why("low", "social-engineering cue: " + ", ".join(c["cue"].lower() for c in cc["cues"]), "", "content")
    # ---- attachments
    atts = [examine_attachment(a) for a in mail["attachments"][:100]]
    for a in atts:
        for f in a["findings"]:
            why(f["severity"], f"attachment {a['name']}: {f['text']}", f["technique"] or "T1566.001", "attachments")
    if nic["claims_gov"] and nic["origin_nic"] and not nic["spoofed"] and (
            any(a["risk"] in ("critical", "high") for a in atts) or any(x["risk"] in ("critical", "high") for x in lk)):
        nic["account_compromise_suspected"] = True
        why("high", f"sent through NIC servers from the genuine mailbox {from_addr} with a malicious "
                    f"{'attachment' if any(a['risk'] in ('critical', 'high') for a in atts) else 'link'}: the account is "
                    f"probably compromised; ask NIC for its login history (client IPs)", "T1586.002", "nic")
    # BEC: money + reply-to/free-mail and no payload
    money = any(c["cue"] in ("Payment / money transfer",) for c in cc["cues"])
    if money and (rt_addr and org_domain(rtd) != org_domain(fd) or fd in FREE_MAIL or la) and not atts:
        why("high", "payment request from an unverified or redirected sender (business e-mail compromise pattern)",
            "T1656", "content")
    # ---- score / verdict
    score = min(100, sum(WEIGHT.get(r["severity"], 0) for r in reasons))
    worst = _worst([r["severity"] for r in reasons])
    if worst == "critical" or score >= 60:
        verdict = "Malicious"
    elif score >= 25 or worst == "high":
        verdict = "Suspicious"
    else:
        verdict = "No malicious indicator found"
    kind = "Phishing"
    if any(a["risk"] in ("critical", "high") for a in atts):
        kind = "Malicious attachment (malware delivery)"
    elif any(x["risk"] in ("critical", "high") for x in lk) or cc["forms"] or cc["password_field"]:
        kind = "Credential phishing (malicious link)"
    elif money and verdict != "No malicious indicator found":
        kind = "Business e-mail compromise (payment fraud)"
    elif verdict == "No malicious indicator found":
        kind = "No attack identified"
    techs = sorted({r["technique"] for r in reasons if r["technique"] and r["severity"] in ("critical", "high", "medium")})
    if verdict != "No malicious indicator found":
        techs = sorted(set(techs) | {"T1566"})
    reasons.sort(key=lambda r: ["critical", "high", "medium", "low", "info"].index(r["severity"]))
    return {"label": mail.get("label", ""), "format": mail.get("format", ""), "subject": subject, "from": from_addr,
            "from_name": from_name, "from_domain": fd, "return_path": rp_addr, "reply_to": rt_addr, "sender": sender_addr,
            "to": to[:50], "date": _fmt(date), "date_raw": date_h, "message_id": mid, "mailer": mailer,
            "x_originating_ip": xo, "x_originating_kind": xo_kind,
            "headers": [[k, v[:600]] for k, v in h][:120], "raw_headers": (mail.get("raw_headers") or "")[:60000],
            "checks": checks, "auth": au, "dkim": bh, "dkim_aligned": aligned_dkim, "path": {
                "hops": [{k: (_fmt(v) if k == "date" else v) for k, v in x.items()} for x in path["hops"]],
                "origin": {k: (_fmt(v) if k == "date" else v) for k, v in origin.items()} if origin else None,
                "issues": path["issues"], "total_seconds": path["total_seconds"]},
            "nic": nic, "links": lk, "content": cc, "attachments": atts, "reasons": reasons, "score": score, "verdict": verdict,
            "kind": kind, "techniques": [{"id": t, "name": TECH.get(t, "")} for t in techs],
            "body_preview": re.sub(r"\s+", " ", ((mail["text"] or "") or html_text(mail["html"] or "")))[:1200]}


def nic_checks(fd, from_name, subject, path, au, mailer, xo, xo_kind, why):
    """Checks for Government of India (NIC) mail: spoofed gov.in senders, gov.in look-alikes, NIC webmail details."""
    hops = path["hops"]
    nic_hops = []
    for h in hops:
        for host in (h.get("from"), h.get("rdns"), h.get("by")):
            if host and NIC_INFRA_RX.search(host.strip("[]()")):
                nic_hops.append(f"hop {h['n']}: {host}")
                break
    first = hops[0] if hops else None
    origin_nic = bool(first and any(x and NIC_INFRA_RX.search(x.strip("[]()")) for x in (first.get("from"), first.get("rdns"))))
    claims = is_gov(fd)
    out = {"claims_gov": claims, "nic_hops": nic_hops, "origin_nic": origin_nic, "webmail": "", "client_ip": "", "spoofed": False,
           "imitation": "", "account_compromise_suspected": False, "notes": []}
    if mailer and re.search(r"zimbra", mailer, re.I):
        out["webmail"] = mailer[:160]
        out["notes"].append(f"Sent with Zimbra ({mailer[:80]}), the NIC webmail client")
    if xo:
        out["client_ip"] = xo
        out["notes"].append(f"Sender's client IP (X-Originating-IP): {xo}" + (" (public)" if xo_kind == "public" else
                                                                             " (private / trusted)"))
    if claims:
        if hops and not origin_nic:
            out["spoofed"] = True
            out["notes"].append(f"The message claims {fd} but entered the mail system from "
                                f"{first.get('from') or '?'}" + (f" [{first['ip']}]" if first.get("ip") else "") +
                                ", which is not a NIC mail server.")
            why("critical", f"claims a Government (NIC) sender {fd} but never passed through NIC mail servers: spoofed",
                "T1656", "nic")
        elif au.get("spf") in ("fail", "softfail") or au.get("dmarc") == "fail":
            out["spoofed"] = True
            why("high", f"claims {fd} but fails SPF / DMARC: spoofed Government sender", "T1656", "nic")
        else:
            out["notes"].append("Sent from NIC mail servers: " + "; ".join(nic_hops[:4]))
    elif fd and GOV_IMITATION_RX.search(fd):
        out["imitation"] = fd
        why("critical", f"{fd} imitates a Government of India mail domain (gov.in / nic.in / email.gov.in)",
            "T1583.001", "nic")
    elif fd and (GOV_BODY_RX.search(from_name or "")):
        out["imitation"] = fd
        why("high", f"display name '{from_name}' presents a Government body, but the address is on {fd}, "
                    f"not gov.in / nic.in", "T1656", "nic")
    return out


def indicators(r, inv=None):
    """Indicators of one analysed message (never private / trusted addresses or the victim's own domains)."""
    out = []
    bad = r["verdict"] != "No malicious indicator found"

    def add(t, v, ctx, hunt=True):
        if v:
            out.append({"type": t, "value": v, "context": ctx, "hunt": int(bool(hunt and bad))})
    nic = r.get("nic") or {}
    spoofed = nic.get("spoofed") or r["auth"].get("dmarc") == "fail" or r["auth"].get("spf") == "fail"
    if r["from"]:
        if is_gov(r["from_domain"]) and spoofed:
            add("email", r["from"], "impersonated Government address (spoofed): search mailboxes, do not block", False)
        else:
            add("email", r["from"], f"sender of '{r['subject'][:80]}'" +
                (" (genuine NIC mailbox, probably compromised)" if nic.get("account_compromise_suspected") else ""))
    if r["reply_to"] and r["reply_to"] != r["from"]:
        add("email", r["reply_to"], "Reply-To address")
    if r["from_domain"] and r["from_domain"] not in FREE_MAIL and not is_gov(r["from_domain"]):
        add("domain", r["from_domain"], "sender domain")
    o = r["path"]["origin"]
    if o and o.get("ip"):
        add("ip", o["ip"], f"origin server {o.get('from') or ''}".strip())
    if r["x_originating_ip"] and r["x_originating_kind"] == "public":
        add("ip", r["x_originating_ip"], "X-Originating-IP (sender's client)")
    for x in r["links"]:
        if is_gov(x["host"]) and x["risk"] == "none":
            continue
        if x["risk"] != "none" or bad:
            add("url", x["url"], "link in the message" + (f": {x['issues'][0][1]}" if x["issues"] else ""), x["risk"] != "none" or bad)
            if x["host"] and not re.match(r"^\d+\.\d+\.\d+\.\d+$", x["host"]):
                add("domain", x["host"], "link domain", x["risk"] != "none")
            elif x["host"]:
                add("ip", x["host"], "link host")
    for a in r["attachments"]:
        if a["sha256"]:
            add("hash", a["sha256"], f"attachment {a['name']} ({a['real_type']})", a["risk"] != "none" or bad)
            add("file", a["name"], "attachment name", a["risk"] in ("critical", "high"))
    seen, uniq = set(), []
    for x in out:
        k = (x["type"], x["value"].lower())
        if k not in seen:
            seen.add(k)
            uniq.append(x)
    return uniq


# ====================================================================== correlation with logs

RX_EMAIL = re.compile(r"[\w.+'-]+@[\w-]+(?:\.[\w-]+)+")
RX_TS = re.compile(r"(\d{4}-\d\d-\d\d[T ]\d\d:\d\d(?::\d\d)?)|([A-Z][a-z]{2}\s+\d{1,2}\s+\d\d:\d\d:\d\d)")
STATUS = [("delivered", r"\bdeliver(ed|y)\b|status=sent|\bsent\b|\bdelivered\b|250 2\.\d\.\d|RECEIVE\b"),
          ("blocked / quarantined", r"quarantin|\bblock(ed)?\b|reject|spam|junk|\bdrop(ped)?\b|\bdenied\b"),
          ("failed / bounced", r"\bbounce|\bfail(ed)?\b|deferred|\bdsn\b"),
          ("clicked / visited", r"\bclick|\bGET\b|\bPOST\b|\bCONNECT\b|TCP_|allowed|accept|query")]


def correlate_logs(results, log_files, max_bytes=512 << 20, check=None):
    """Search the uploaded logs for each message's Message-ID, sender, link domains, origin IP and attachment hash.
    log_files: [(path, name)]. Returns {needle: {...}} and per-message delivery scope."""
    needles = {}
    for i, r in enumerate(results):
        def put(v, kind, i=i):
            v = (v or "").strip().strip("<>").lower()
            if len(v) >= 6:
                needles.setdefault(v, {"kind": kind, "msgs": set()})["msgs"].add(i)
        put(r["message_id"], "message_id")
        put(r["from"], "sender")
        if r["reply_to"]:
            put(r["reply_to"], "reply_to")
        o = r["path"]["origin"]
        if o and o.get("ip"):
            put(o["ip"], "origin_ip")
        for x in r["links"]:
            if x["host"] and org_domain(x["host"]) not in {"microsoft.com", "google.com", "office.com", "w3.org"}:
                put(x["host"], "link_domain")
        for a in r["attachments"]:
            if a["sha256"]:
                put(a["sha256"], "attachment_hash")
            if a["risk"] in ("critical", "high") and len(a["name"]) >= 6:
                put(a["name"], "attachment_name")
    hits = {}
    if not needles or not log_files:
        return hits, [{} for _ in results]
    big = re.compile("|".join(re.escape(v) for v in sorted(needles, key=len, reverse=True)), re.I)
    budget = max_bytes
    for path, name in log_files:
        try:
            fh = open(path, "rb")
        except OSError:
            continue
        with fh:
            for n, raw in enumerate(fh):
                budget -= len(raw)
                if budget < 0:
                    break
                if check and n % 50000 == 0:
                    check()
                line = raw.decode("utf-8", "replace")
                for m in big.finditer(line):
                    v = m.group(0).lower()
                    hh = hits.setdefault(v, {"kind": needles[v]["kind"], "count": 0, "files": set(), "first": "", "last": "",
                                             "samples": [], "addresses": set(), "ips": set(), "status": {}})
                    hh["count"] += 1
                    hh["files"].add(name)
                    ts = RX_TS.search(line)
                    if ts:
                        t = (ts.group(1) or ts.group(2)).replace("T", " ")
                        hh["first"] = min(hh["first"] or t, t)
                        hh["last"] = max(hh["last"], t)
                    if len(hh["samples"]) < 4:
                        hh["samples"].append(f"{name}:{n + 1}: {line.strip()[:260]}")
                    for a in RX_EMAIL.findall(line)[:20]:
                        hh["addresses"].add(a.lower())
                    for ip in re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", line)[:10]:
                        hh["ips"].add(ip)
                    if re.search(r"cmd=auth|authenticat|login|logon|signin", line, re.I):
                        oip = re.search(r"\boip=([0-9a-f.:]+)", line, re.I) or re.search(r"\bip=([0-9a-f.:]+)", line, re.I) \
                            or re.search(r"\b(?:client[_ ]?ip|src(?:_ip)?|ipaddress)[=: \"]+([0-9a-f.:]{7,})", line, re.I)
                        ua = re.search(r"\bua=([^;]+)", line)
                        if oip:
                            lg = hh.setdefault("logins", {})
                            k = oip.group(1)
                            lg.setdefault(k, {"count": 0, "ua": (ua.group(1).strip()[:80] if ua else ""), "first": "", "last": ""})
                            lg[k]["count"] += 1
                            if ts:
                                t = (ts.group(1) or ts.group(2)).replace("T", " ")
                                lg[k]["first"] = min(lg[k]["first"] or t, t)
                                lg[k]["last"] = max(lg[k]["last"], t)
                    for st, rx in STATUS:
                        if re.search(rx, line, re.I):
                            hh["status"][st] = hh["status"].get(st, 0) + 1
                            break
    scope = []
    for i, r in enumerate(results):
        own = {r["from"].lower(), (r["reply_to"] or "").lower()}
        recips, clicked_ips, status, matched, logins = set(), set(), {}, [], {}
        for v, hh in hits.items():
            if i not in needles[v]["msgs"]:
                continue
            matched.append(v)
            if hh["kind"] in ("message_id", "sender", "reply_to", "attachment_hash", "attachment_name"):
                recips |= {a for a in hh["addresses"] if a not in own and "@" in a and not a.endswith(dom_of(r["from"]) or "~")}
                for k, c in hh["status"].items():
                    status[k] = status.get(k, 0) + c
            if hh["kind"] in ("sender", "reply_to") and hh.get("logins"):
                logins.update(hh["logins"])
            if hh["kind"] in ("link_domain", "origin_ip"):
                clicked_ips |= {ip for ip in hh["ips"] if ip != v}
        scope.append({"recipients": sorted(recips)[:200], "status": status, "link_clients": sorted(clicked_ips)[:100],
                      "matched": matched, "sender_logins": [{"ip": k, **v} for k, v in sorted(
                          logins.items(), key=lambda kv: -kv[1]["count"])][:50]})
    for hh in hits.values():
        hh["files"] = sorted(hh["files"])
        hh["addresses"] = sorted(hh["addresses"])[:50]
        hh["ips"] = sorted(hh["ips"])[:50]
    return hits, scope


# ====================================================================== summary over many messages

def overall(results):
    if not results:
        return {"verdict": "No e-mail analysed", "kind": "", "counts": {}, "score": 0}
    order = ["Malicious", "Suspicious", "No malicious indicator found"]
    worst = min(results, key=lambda r: (order.index(r["verdict"]), -r["score"]))
    counts = {k: sum(1 for r in results if r["verdict"] == k) for k in order}
    return {"verdict": worst["verdict"], "kind": worst["kind"], "counts": counts, "score": worst["score"],
            "primary": results.index(worst)}


def crime_type(results):
    k = overall(results)["kind"]
    if k.startswith("Business"):
        return "Business e-mail compromise"
    if k.startswith(("Credential", "Malicious attachment", "Phishing")):
        return "Phishing / spear-phishing"
    return ""
