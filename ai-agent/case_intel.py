"""Case Library: import cyber-crime / incident case reports (PDF, HTML, TXT) and extract their intelligence.

From each report it extracts, offline and without AI:
  * metadata      - title, reference numbers (CERT-In, CIVN, FIR, case no.), report date, legal sections quoted
  * classification - type(s) of crime with a score and the words that decided it, severity
  * who / what    - threat actors, malware and tools, CVEs
  * how           - ATT&CK techniques (IDs written in the report, plus techniques implied by the attack patterns)
                    and attack patterns / security weaknesses found in the text
  * indicators    - IPs, domains, URLs, hashes, e-mails, malicious files, paths, registry keys, scheduled tasks
                    (each tagged "indicator" or "mentioned"; private / trusted addresses become "asset", never IoC)
  * assets        - hosts, accounts, internal addresses
  * timeline      - dated sentences, sorted
  * recommendations / lessons
Everything is stored in data/cases/cases.db. Duplicate reports (same file content) are skipped. Indicators can be
sent to the hunting IoC feed (config/ioc/case-library.csv) so every log import is checked against all past cases,
and "Hunt for this case" searches the imported logs for the case's indicators, hosts, accounts and techniques.
"""
import base64
import hashlib
import html as htmlmod
import io
import ipaddress
import json
import re
import shutil
import sqlite3
import subprocess
import threading
import zlib
from collections import Counter, defaultdict
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

import config_store

MAX_BYTES = 60 * 1024 * 1024
MAX_TEXT = 3_000_000
_lock = threading.Lock()
SEV_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def _dir():
    d = config_store.DATA_DIR / "cases"
    d.mkdir(parents=True, exist_ok=True)
    try:
        d.chmod(0o700)
    except OSError:
        pass
    return d


def db_path():
    return _dir() / "cases.db"


def feed_path():
    return config_store.CONFIG_DIR / "ioc" / "case-library.csv"


def connect():
    p = db_path()
    new = not p.exists()
    conn = sqlite3.connect(p, timeout=30)
    conn.row_factory = sqlite3.Row
    if new:
        try:
            p.chmod(0o600)
        except OSError:
            pass
    conn.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS cases(id INTEGER PRIMARY KEY, title TEXT, file_name TEXT, sha256 TEXT UNIQUE,
            kind TEXT, bytes INTEGER, imported TEXT, actor TEXT, crime_type TEXT, severity TEXT, ref TEXT,
            report_date TEXT, first_date TEXT, last_date TEXT, summary TEXT, data TEXT, notes TEXT DEFAULT '',
            hunt_enabled INTEGER DEFAULT 1, last_hunt TEXT);
        CREATE TABLE IF NOT EXISTS entities(id INTEGER PRIMARY KEY, case_id INTEGER, type TEXT, value TEXT COLLATE NOCASE,
            role TEXT, context TEXT, hunt INTEGER DEFAULT 0);
        CREATE INDEX IF NOT EXISTS ix_ent_val ON entities(value);
        CREATE INDEX IF NOT EXISTS ix_ent_case ON entities(case_id);
    """)
    return conn


# ====================================================================== text extraction

class _HTMLText(HTMLParser):
    """HTML -> text with one line per block element and table cells separated by ' | '."""
    BLOCK = {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "br", "section", "header", "footer",
             "article", "table", "ul", "ol", "pre", "blockquote", "dt", "dd", "title", "main", "nav", "aside"}
    INLINE = {"span", "b", "strong", "i", "em", "small", "label", "mark", "a", "code", "sup", "sub", "time"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.title = [], 0, ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg", "template", "nav"):
            self.skip += 1
        elif tag in ("td", "th"):
            self.out.append(" | ")
        elif tag in self.BLOCK:
            self.out.append("\n")
        elif tag in self.INLINE:
            self.out.append(" ")
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg", "template", "nav"):
            self.skip = max(0, self.skip - 1)
        elif tag in self.BLOCK:
            self.out.append("\n")
        elif tag in self.INLINE:
            self.out.append(" ")
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self.skip:
            return
        if self._in_title:
            self.title += data
        self.out.append(data)


def html_to_text(raw):
    p = _HTMLText()
    p.feed(raw)
    p.close()
    lines = [re.sub(r"[ \t\u00a0]+", " ", ln).strip(" |") for ln in "".join(p.out).split("\n")]
    return "\n".join(ln for ln in lines if ln.strip()), p.title.strip()


def _pdf_fallback(data):
    """Minimal pure-Python PDF text reader (FlateDecode content streams, Tj / TJ strings). Used only when neither
    pypdf nor pdftotext is available; it reads simple PDFs, not every font encoding."""
    out = []
    for m in re.finditer(rb"stream\r?\n(.*?)\s*endstream", data, re.S):
        blob = m.group(1)
        if blob.rstrip().endswith(b"~>"):                    # ASCII85 layer (reportlab and others)
            try:
                blob = base64.a85decode(blob.strip().removeprefix(b"<~"), adobe=False, ignorechars=b" \t\n\r\v")
            except ValueError:
                blob = blob.rstrip()[:-2]
                try:
                    blob = base64.a85decode(blob, ignorechars=b" \t\n\r\v")
                except ValueError:
                    pass
        try:
            blob = zlib.decompress(blob)
        except zlib.error:
            pass
        if b"Tj" not in blob and b"TJ" not in blob:
            continue
        for t in re.finditer(rb"\[(.*?)\]\s*TJ|\((.*?)(?<!\\)\)\s*Tj|(T\*|ET|Td|TD)", blob, re.S):
            if t.group(3):
                out.append("\n" if t.group(3) in (b"T*", b"ET") else " ")
                continue
            seg = t.group(1) if t.group(1) is not None else b"(" + t.group(2) + b")"
            for s in re.finditer(rb"\((.*?)(?<!\\)\)", seg, re.S):
                txt = s.group(1).replace(rb"\(", b"(").replace(rb"\)", b")").replace(rb"\\", b"\\")
                out.append(txt.decode("latin-1", "replace"))
    return re.sub(r"[ \t]+", " ", "".join(out))


def _pdf_text_layer(data):
    """-> (text, title, method) from the PDF's own text layer ('' when it has none)."""
    title = ""
    try:
        import pypdf
        r = pypdf.PdfReader(io.BytesIO(data))
        if r.is_encrypted:
            try:
                r.decrypt("")
            except Exception:  # noqa: BLE001
                raise ValueError("the PDF is password-protected")
        try:
            title = str((r.metadata or {}).get("/Title") or "")
        except Exception:  # noqa: BLE001
            title = ""
        pages = []
        for pg in r.pages[:600]:
            try:
                pages.append(pg.extract_text() or "")
            except Exception:  # noqa: BLE001
                pages.append("")
        text = "\n".join(pages)
        if len(text.strip()) > 50:
            return text, title, "pypdf"
    except ImportError:
        pass
    except ValueError:
        raise
    except Exception:  # noqa: BLE001 - damaged PDF: try the other readers
        pass
    if shutil.which("pdftotext"):
        try:
            r = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", "-", "-"], input=data, capture_output=True,
                               timeout=120)
            text = r.stdout.decode("utf-8", "replace")
            if len(text.strip()) > 50:
                return text, title, "pdftotext"
        except (OSError, subprocess.TimeoutExpired):
            pass
    return _pdf_fallback(data), title, "builtin"


def pdf_to_text(data, cfg=None, progress=None):
    """-> (text, title, method). A scanned PDF (little or no text layer) is read with OCR when Tesseract is
    installed; progress(done_pages, total_pages) reports OCR progress."""
    import ocr
    text, title, method = _pdf_text_layer(data)
    pages = ocr.pdf_page_count(data)
    if ocr.looks_scanned(text, pages) and (cfg or {}).get("ocr_enabled", True):
        if ocr.tesseract_path():
            try:
                scanned = ocr.pdf_to_text(data, cfg, progress)
            except ocr.OCRUnavailable as e:
                if len(text.strip()) < 30:
                    raise ValueError(f"this PDF is a scanned image and {e}") from e
                scanned = ""
            except ocr.OCRError as e:
                if len(text.strip()) < 30:
                    raise ValueError(f"no text could be read from this PDF: {e}") from e
                scanned = ""
            if len(scanned.strip()) > len(text.strip()):
                return scanned, title, "ocr (tesseract)" if not text.strip() else f"ocr (tesseract) + {method}"
        elif len(text.strip()) < 30:
            raise ValueError("no text could be read from this PDF: it is a scanned image. Install Tesseract OCR "
                             "('apt install tesseract-ocr poppler-utils', or the UB Mannheim build on Windows) and "
                             "import it again")
    if len(text.strip()) < 30:
        raise ValueError("no text could be read from this PDF")
    return text, title, method


def to_text(data, name, cfg=None, progress=None):
    """Bytes of an uploaded report -> (text, title, kind, method). Scanned PDFs and images are OCR'd."""
    import ocr
    low = name.lower()
    head = data[:1024].lstrip().lower()
    if data[:5] == b"%PDF-" or low.endswith(".pdf"):
        text, title, method = pdf_to_text(data, cfg, progress)
        return text, title, "pdf", method
    if low.endswith(ocr.IMAGE_EXT) or data[:8] == b"\x89PNG\r\n\x1a\n" or data[:3] == b"\xff\xd8\xff":
        try:
            text = ocr.image_to_text(data, name, cfg)
        except ocr.OCRUnavailable as e:
            raise ValueError(str(e)) from e
        if len(text.strip()) < 20:
            raise ValueError("no readable text was found in this image")
        return text, "", "image", "ocr (tesseract)"
    if low.endswith(".docx") and data[:2] == b"PK":
        return docx_to_text(data), "", "docx", "docx"
    raw = data.decode("utf-8", "replace")
    if low.endswith((".html", ".htm", ".xhtml", ".mht")) or head.startswith((b"<!doctype", b"<html")) or b"<body" in head:
        text, title = html_to_text(raw)
        return text, title, "html", "html"
    if low.endswith((".txt", ".md", ".log", ".csv", ".json")) or "\x00" not in raw[:2000]:
        return raw, "", "text", "text"
    raise ValueError("unsupported file: upload a PDF, HTML or text report")


def docx_to_text(data):
    """Word .docx -> text (paragraphs and table cells), stdlib only."""
    import zipfile
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            info = z.getinfo("word/document.xml")
            if info.file_size > 200 * 1024 * 1024:
                raise ValueError("the document is too large")
            xml = z.read(info).decode("utf-8", "replace")
    except (zipfile.BadZipFile, KeyError) as e:
        raise ValueError("not a readable .docx file") from e
    xml = re.sub(r"</w:p>", "\n", xml)
    xml = re.sub(r"</w:tc>", " | ", xml)
    xml = re.sub(r"<w:tab/>", "\t", xml)
    text = htmlmod.unescape(re.sub(r"<[^>]+>", "", xml))
    return re.sub(r"[ \t]+\n", "\n", text)


# ====================================================================== knowledge for extraction

ACTORS = {
    "APT36 (Transparent Tribe)": r"apt[- ]?36|transparent tribe|mythic leopard|earth karkaddan|projectm\b",
    "SideCopy": r"sidecopy", "SideWinder": r"sidewinder|rattlesnake", "Patchwork (Dropping Elephant)": r"patchwork|dropping elephant",
    "Bitter (APT-C-08)": r"\bbitter apt|apt-c-08|t-apt-17", "DoNot Team (APT-C-35)": r"donot team|apt-c-35",
    "Lazarus Group": r"lazarus|hidden cobra", "APT28 (Fancy Bear)": r"apt[- ]?28|fancy bear|sofacy|forest blizzard",
    "APT29 (Cozy Bear)": r"apt[- ]?29|cozy bear|nobelium|midnight blizzard", "APT41": r"apt[- ]?41|winnti|double dragon",
    "APT40": r"apt[- ]?40\b", "APT10": r"apt[- ]?10\b|menupass", "Mustang Panda": r"mustang panda|bronze president",
    "Volt Typhoon": r"volt typhoon", "Salt Typhoon": r"salt typhoon", "RedEcho": r"redecho|red echo",
    "Kimsuky": r"kimsuky", "MuddyWater": r"muddywater", "OilRig (APT34)": r"oilrig|apt[- ]?34",
    "FIN7": r"\bfin7\b|carbanak", "TA505": r"\bta505\b", "Scattered Spider": r"scattered spider|octo tempest",
    "LockBit": r"lockbit", "BlackCat / ALPHV": r"blackcat|alphv", "Akira": r"\bakira\b", "Conti": r"\bconti\b",
    "Royal / BlackSuit": r"\broyal ransomware|blacksuit", "Medusa": r"medusa ransomware|medusalocker",
    "Cl0p": r"\bcl0p\b|\bclop\b", "Play": r"\bplay ransomware", "Rhysida": r"rhysida", "Phobos": r"\bphobos\b",
    "Anonymous Sudan": r"anonymous sudan", "Team Insane PK": r"team insane",
}
MALWARE = [
    "ChromeKatz", "CrimsonRAT", "Crimson RAT", "ObliqueRAT", "CapraRAT", "Poseidon", "ElizaRAT", "AllaKore", "ReverseRAT",
    "Action RAT", "DRat", "Mimikatz", "Cobalt Strike", "Metasploit", "Meterpreter", "Sliver", "Brute Ratel", "Havoc",
    "AsyncRAT", "njRAT", "Remcos", "QuasarRAT", "Quasar RAT", "DarkComet", "NanoCore", "AgentTesla", "Agent Tesla",
    "FormBook", "LokiBot", "RedLine", "Raccoon Stealer", "Vidar", "Lumma", "LummaC2", "StealC", "Emotet", "TrickBot",
    "QakBot", "Qbot", "IcedID", "BumbleBee", "Dridex", "Ursnif", "GootLoader", "SocGholish", "PlugX", "ShadowPad",
    "Gh0st RAT", "Gh0stRAT", "XWorm", "DCRat", "WarzoneRAT", "Ave Maria", "SpyNote", "Pegasus", "Hermit", "BlackEnergy",
    "WannaCry", "NotPetya", "Ryuk", "LockBit", "BlackCat", "Akira", "Phobos", "Babuk", "STOP/Djvu", "Djvu",
    "Mirai", "XMRig", "Impacket", "BloodHound", "SharpHound", "Rubeus", "LaZagne", "AdFind", "PsExec", "Rclone",
    "AnyDesk", "TeamViewer", "ngrok", "Chisel", "Plink", "ProcDump", "Ligolo", "Responder", "CrackMapExec", "NetExec",
]
MALWARE_RX = re.compile(r"(?<![\w-])(" + "|".join(re.escape(m) for m in sorted(MALWARE, key=len, reverse=True)) + r")(?![\w-])", re.I)
MALWARE_SHAPE = re.compile(r"\b([A-Z][A-Za-z0-9]{2,30}(?:RAT|Katz|Stealer|Loader|Bot|Locker|Wiper|Dropper|Backdoor|Miner))\b")

# crime type -> (weight per hit, regex). The top score is the primary crime type.
CRIME = {
    "APT / cyber espionage": (3, r"\bapt[- ]?\d{1,3}\b|transparent tribe|sidecopy|sidewinder|espionage|state[- ]sponsored|"
                                 r"nation[- ]state|threat actor|advanced persistent|cert-?in|targeted attack|spy(ing|ware)"),
    "Ransomware": (4, r"ransom(ware)?|files? (have been|were|are) encrypted|decryptor|double extortion|lockbit|akira|phobos"),
    "Phishing / spear-phishing": (2, r"phish|spear|lure|decoy|malicious (attachment|link)|e-?mail attachment|credential harvest"),
    "Malware infection / RAT": (2, r"\brat\b|remote access trojan|trojan|implant|backdoor|malware|payload|dropper|stealer|loader"),
    "Credential theft / account takeover": (2, r"credential|password (theft|stolen|dump)|cookie|session hijack|account takeover|"
                                              r"mimikatz|chromekatz|keylog|infostealer"),
    "Financial fraud (UPI / banking / card)": (3, r"\bupi\b|\botp\b|net ?banking|bank account|debit card|credit card|"
                                                   r"money (was )?(transferred|debited|siphoned)|kyc|vishing|mule account|"
                                                   r"fraudulent transaction|wallet"),
    "Investment / job / loan-app fraud": (3, r"investment fraud|trading app|task[- ]based|part[- ]time job|job offer fraud|"
                                              r"loan app|instant loan|ponzi|crypto investment|pig butchering"),
    "Business e-mail compromise": (3, r"business e-?mail compromise|\bbec\b|invoice fraud|ceo fraud|change (of|in) bank details|"
                                       r"inbox rule|mail forwarding"),
    "Data breach / data leak": (3, r"data (breach|leak)|exfiltrat|leaked (data|database)|dark ?web|dumped (data|database)|"
                                    r"personal data (of|exposed)|pii"),
    "Website defacement / web attack": (3, r"defac|web ?shell|sql injection|sqli\b|cross[- ]site|xss|website (was )?hacked|"
                                            r"cms|wordpress|vulnerab(le|ility) (in|on) (the )?(web|portal|site)"),
    "DDoS / service disruption": (4, r"\bddos\b|denial[- ]of[- ]service|flood(ing)? attack|botnet|service (outage|disruption)"),
    "Sextortion / online extortion": (4, r"sextortion|extort|blackmail|morphed (photo|image|video)|intimate (image|video)"),
    "Social-media impersonation / fake profile": (3, r"fake (profile|account|id)|impersonat|cloned (account|profile)|"
                                                       r"(instagram|facebook|whatsapp|telegram) (account|profile) (was )?(hacked|created)"),
    "Cyber stalking / harassment": (3, r"stalk|harass|threatening messages|obscene|trolling|bully"),
    "Identity theft": (3, r"identity theft|aadhaar|pan card|sim swap|sim card (was )?(cloned|swapped)|identity (was )?stolen"),
    "Insider threat / unauthorised access": (3, r"insider|disgruntled|former employee|unauthori[sz]ed access|privilege misuse|"
                                                 r"misuse of (credentials|access)"),
    "Cryptojacking": (4, r"cryptojack|crypto ?miner|xmrig|coin ?miner|monero mining"),
    "Supply-chain compromise": (4, r"supply[- ]chain|third[- ]party (software|vendor) (was )?compromised|trojani[sz]ed update"),
}
CRIME_RX = {k: (w, re.compile(p, re.I)) for k, (w, p) in CRIME.items()}
CRIME_SEVERITY = {"Ransomware": "critical", "APT / cyber espionage": "critical", "Data breach / data leak": "high",
                  "Supply-chain compromise": "critical", "Credential theft / account takeover": "high",
                  "Malware infection / RAT": "high", "Business e-mail compromise": "high",
                  "Financial fraud (UPI / banking / card)": "high", "DDoS / service disruption": "high",
                  "Website defacement / web attack": "medium", "Phishing / spear-phishing": "medium",
                  "Sextortion / online extortion": "high", "Insider threat / unauthorised access": "high",
                  "Investment / job / loan-app fraud": "medium", "Identity theft": "medium",
                  "Social-media impersonation / fake profile": "medium", "Cyber stalking / harassment": "medium",
                  "Cryptojacking": "medium"}
# indicative legal sections (India) per crime type - shown as "commonly applied, verify with legal"
LEGAL = {
    "APT / cyber espionage": ["IT Act s.66F (cyber terrorism)", "IT Act s.43 / s.66", "IT Act s.70 (protected system)"],
    "Ransomware": ["IT Act s.43 / s.66", "IT Act s.66F (if critical infrastructure)", "BNS s.308 (extortion)"],
    "Phishing / spear-phishing": ["IT Act s.66C (identity theft)", "IT Act s.66D (cheating by personation)"],
    "Malware infection / RAT": ["IT Act s.43 / s.66"],
    "Credential theft / account takeover": ["IT Act s.66C", "IT Act s.43 / s.66"],
    "Financial fraud (UPI / banking / card)": ["IT Act s.66D", "BNS s.318 (cheating)", "BNS s.319 (cheating by personation)"],
    "Investment / job / loan-app fraud": ["IT Act s.66D", "BNS s.318 (cheating)"],
    "Business e-mail compromise": ["IT Act s.66C / s.66D", "BNS s.318 (cheating)"],
    "Data breach / data leak": ["IT Act s.43 / s.66", "IT Act s.72A", "DPDP Act 2023"],
    "Website defacement / web attack": ["IT Act s.43 / s.66"],
    "DDoS / service disruption": ["IT Act s.43(f) / s.66", "IT Act s.66F (if critical infrastructure)"],
    "Sextortion / online extortion": ["IT Act s.66E / s.67 / s.67A", "BNS s.308 (extortion)"],
    "Social-media impersonation / fake profile": ["IT Act s.66C / s.66D", "BNS s.319"],
    "Cyber stalking / harassment": ["BNS s.78 (stalking)", "IT Act s.67"],
    "Identity theft": ["IT Act s.66C"],
    "Insider threat / unauthorised access": ["IT Act s.43 / s.66", "IT Act s.72"],
    "Cryptojacking": ["IT Act s.43 / s.66"],
    "Supply-chain compromise": ["IT Act s.43 / s.66", "IT Act s.66F (if critical infrastructure)"],
}

# attack pattern / weakness -> (kind, ATT&CK technique or "", regex)
PATTERNS = {
    "Phishing lure / malicious attachment": ("attack", "T1566", r"phish|lure|malicious attachment|spear"),
    "Decoy document shown to the victim": ("attack", "T1036", r"decoy (pdf|document|file)"),
    "Executable disguised as document / archive": ("attack", "T1036.008", r"(executable|exe) disguised|double extension|"
                                                                          r"disguised as (an? )?(archive|pdf|document)"),
    "User opened a malicious file": ("attack", "T1204.002", r"user (opened|executed|ran|clicked)|opens it|malicious file"),
    "Masquerading as legitimate software": ("attack", "T1036.005", r"masquerad|named like|fake (onedrive|updater|chrome|"
                                                                    r"windows)|impersonat(es|ing) (a )?legitimate"),
    "Scheduled task persistence": ("attack", "T1053.005", r"scheduled task|schtasks"),
    "Registry Run key / startup persistence": ("attack", "T1547.001", r"run key|currentversion\\run|startup folder"),
    "Malicious service installed": ("attack", "T1543.003", r"new service|service (was )?installed|sc create"),
    "C2 over legitimate web services": ("attack", "T1102", r"github|firebase|google drive|dropbox|telegram bot|discord|"
                                                             r"pastebin|web[- ]service c2|onedrive api"),
    "C2 over HTTP(S)": ("attack", "T1071.001", r"c2|command[- ]and[- ]control|beacon"),
    "Tools downloaded to the host": ("attack", "T1105", r"ingress tool|downloaded (tools|payload)|staged|pulled .{0,20}\.zip|"
                                                          r"second[- ]stage"),
    "Browser cookie / credential theft": ("attack", "T1555.003", r"cookie|browser credential|saved logins|chromekatz|stealer"),
    "Credential dumping (LSASS / SAM / NTDS)": ("attack", "T1003", r"lsass|mimikatz|ntds\.dit|sam hive|credential dump"),
    "PowerShell / script execution": ("attack", "T1059.001", r"powershell|encodedcommand"),
    "Macro / Office document abuse": ("attack", "T1566.001", r"macro|vba|maldoc"),
    "LNK / HTA / ISO delivery": ("attack", "T1204.002", r"\.lnk\b|\.hta\b|\.iso\b|shortcut file"),
    "DLL side-loading": ("attack", "T1574.002", r"side[- ]?load"),
    "Exploitation of a vulnerability": ("attack", "T1190", r"cve-\d{4}-\d+|exploit(ed|ation)|zero[- ]day|unpatched"),
    "Web shell": ("attack", "T1505.003", r"web ?shell"),
    "Brute force / password spraying": ("attack", "T1110", r"brute[- ]force|password spray|credential stuffing"),
    "Lateral movement": ("attack", "T1021", r"lateral movement|psexec|wmi exec|pass[- ]the[- ]hash|moved laterally"),
    "Remote Desktop used / exposed": ("attack", "T1021.001", r"remote desktop|\brdp\b|3389"),
    "Remote-access software": ("attack", "T1219", r"anydesk|teamviewer|screenconnect|remote access (tool|software|app)"),
    "Data exfiltration": ("attack", "T1041", r"exfiltrat|data (was )?(stolen|leaked|sent out)"),
    "Exfiltration to cloud storage": ("attack", "T1567.002", r"rclone|mega\.nz|uploaded to (cloud|drive)"),
    "Data encrypted (ransomware)": ("attack", "T1486", r"encrypt(ed|ion) (the )?(files|data|servers)|ransom note"),
    "Backups / shadow copies destroyed": ("attack", "T1490", r"shadow cop(y|ies)|backups? (deleted|destroyed|encrypted)"),
    "Indicator removal / log deletion": ("attack", "T1070", r"logs? (were )?(cleared|deleted|wiped)|anti-?forensic"),
    "Account manipulation / new accounts": ("attack", "T1136", r"(new|rogue) (admin )?account (was )?created|added to (the )?"
                                                                  r"(domain )?admins"),
    "Social engineering by phone / chat": ("attack", "T1566.004", r"vishing|phone call|whatsapp call|posed as (a )?(bank|"
                                                                    r"police|official|customer care)"),
    "SIM swap / OTP interception": ("attack", "T1111", r"sim swap|otp (was )?(shared|intercepted|forwarded)"),
    "Malicious mobile app (APK)": ("attack", "T1476", r"\.apk\b|malicious app|screen[- ]sharing app"),
    "Valid / stolen accounts used": ("attack", "T1078", r"valid account|stolen credentials|compromised account|cached credentials"),
    "Delayed detection (external notification)": ("weakness", "", r"undetected|reported by cert-?in|external(ly)? (detected|"
                                                                     r"notified|reported)|months? (before|until) detect"),
    "Short log retention / missing logs": ("weakness", "", r"log(s)? (had )?rolled over|retention|logs? (start|begin) on|"
                                                            r"no (logs?|records?) (cover|for)"),
    "Host firewall disabled": ("weakness", "", r"firewall (is |was )?(disabled|off)|firewall enabled: no"),
    "No account lockout": ("weakness", "", r"no (account )?lockout|lockout threshold 0"),
    "Out-of-support software": ("weakness", "", r"out[- ]of[- ]support|end[- ]of[- ]life|unsupported (os|software|version)|"
                                                 r"windows 7|office (professional plus )?2010|office (professional plus )?2013"),
    "Shared / built-in admin account in daily use": ("weakness", "", r"built[- ]in admin|renamed built-in|shared admin|"
                                                                      r"local admin(istrator)? .{0,30}daily"),
    "Screen lock not enforced": ("weakness", "", r"screen (lock|saver).{0,40}(not enforced|timeout 0|no password)"),
    "Permissive browser / macro settings": ("weakness", "", r"allows scripts|activex|macros enabled|permissive"),
    "Endpoint protection failed to detect": ("weakness", "", r"(antivirus|edr|apex one|defender|endpoint protection).{0,80}"
                                                              r"(did not|failed to|yet the|missed|not detect)"),
    "Compromised account still enabled": ("weakness", "", r"still enabled|not (yet )?disabled|password not (yet )?reset"),
}
PATTERN_RX = {k: (kind, t, re.compile(p, re.I)) for k, (kind, t, p) in PATTERNS.items()}

TECH_NAMES = {
    "T1566": ("Phishing", "Initial Access"), "T1566.001": ("Spearphishing Attachment", "Initial Access"),
    "T1566.002": ("Spearphishing Link", "Initial Access"), "T1566.004": ("Spearphishing Voice", "Initial Access"),
    "T1190": ("Exploit Public-Facing Application", "Initial Access"), "T1078": ("Valid Accounts", "Initial Access"),
    "T1204": ("User Execution", "Execution"), "T1204.002": ("Malicious File", "Execution"),
    "T1059": ("Command and Scripting Interpreter", "Execution"), "T1059.001": ("PowerShell", "Execution"),
    "T1053.005": ("Scheduled Task", "Persistence"), "T1547.001": ("Registry Run Keys / Startup Folder", "Persistence"),
    "T1543.003": ("Windows Service", "Persistence"), "T1505.003": ("Web Shell", "Persistence"),
    "T1136": ("Create Account", "Persistence"), "T1036": ("Masquerading", "Defense Evasion"),
    "T1036.004": ("Masquerade Task or Service", "Defense Evasion"), "T1036.005": ("Match Legitimate Name or Location", "Defense Evasion"),
    "T1036.008": ("Masquerade File Type", "Defense Evasion"), "T1574.002": ("DLL Side-Loading", "Defense Evasion"),
    "T1070": ("Indicator Removal", "Defense Evasion"), "T1003": ("OS Credential Dumping", "Credential Access"),
    "T1110": ("Brute Force", "Credential Access"), "T1111": ("Multi-Factor Authentication Interception", "Credential Access"),
    "T1539": ("Steal Web Session Cookie", "Credential Access"), "T1555.003": ("Credentials from Web Browsers", "Credential Access"),
    "T1021": ("Remote Services", "Lateral Movement"), "T1021.001": ("Remote Desktop Protocol", "Lateral Movement"),
    "T1219": ("Remote Access Software", "Command and Control"), "T1102": ("Web Service", "Command and Control"),
    "T1071.001": ("Web Protocols", "Command and Control"), "T1105": ("Ingress Tool Transfer", "Command and Control"),
    "T1041": ("Exfiltration Over C2 Channel", "Exfiltration"), "T1567": ("Exfiltration Over Web Service", "Exfiltration"),
    "T1567.002": ("Exfiltration to Cloud Storage", "Exfiltration"), "T1486": ("Data Encrypted for Impact", "Impact"),
    "T1490": ("Inhibit System Recovery", "Impact"), "T1476": ("Deliver Malicious App (mobile)", "Initial Access"),
}

# ---------------------------------------------------------------------- indicator regexes
FILE_EXT = ("exe|dll|zip|rar|7z|iso|img|lnk|hta|js|jse|vbs|vbe|ps1|bat|cmd|scr|docm|xlsm|pptm|apk|msi|jar|py|sh|elf|bin|"
            "sys|cab|chm|one|doc|docx|xls|xlsx|pdf|txt|log|csv|json|xml|html|htm|png|jpg|jpeg|gif|mp4|tmp|dat|ini|cfg|"
            "evtx|pcap|reg|ko|so|dmp")
NOT_TLD = set(FILE_EXT.split("|")) | {"local", "lan", "internal", "corp", "home", "localdomain", "arpa", "invalid",
                                      "test", "example", "md", "py", "rs", "go", "sh"}
RX_IP = re.compile(r"(?<![\d.])((?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\[?\.\]?(?:25[0-5]|2[0-4]\d|1?\d?\d)){3})(?::(\d{1,5}))?(?![\d.]|/\d)")
RX_DOMAIN = re.compile(r"(?<![\w@.-])((?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\[\.\]|\(\.\)|\.)){1,8}([a-z]{2,24}))(?![\w-])",
                       re.I)
RX_URL = re.compile(r"\b(?:hxxps?|https?|ftp|fxp)(?:\[:\]|:)//[^\s\"'<>|)\]]+", re.I)
RX_EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]{1,64}(?:@|\[@\]|\[at\])[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,24}\b")
RX_HASH = re.compile(r"(?<![A-Fa-f0-9])([A-Fa-f0-9]{64}|[A-Fa-f0-9]{40}|[A-Fa-f0-9]{32})(?![A-Fa-f0-9])")
RX_CVE = re.compile(r"\bCVE-\d{4}-\d{4,7}\b", re.I)
RX_TECH = re.compile(r"\b(T1\d{3}(?:\.\d{3})?)\b(?:\s*(?:/|,)\s*\.?(\d{3})\b)?(?:\s*[-–:]?\s*([A-Z][A-Za-z/&' -]{3,60}))?")
RX_FILE = re.compile(r"(?<![\w$.-])([\w][\w$~-]{0,80}(?:\.[\w$~-]{1,40}){0,3}?\.(?:" + FILE_EXT + r"))(?![\w-])", re.I)
RX_WINPATH = re.compile(r"(?:[A-Za-z]:|%\w+%|…|\.\.\.)\\(?:[^\\\s\"'<>|*?\n]+\\)*[^\\\s\"'<>|*?\n]*")
RX_REG = re.compile(r"\b(?:HKLM|HKCU|HKU|HKCR|HKEY_[A-Z_]+)\\[^\s\"'<>|]+", re.I)
RX_TASK = re.compile(r"(?:scheduled task|task(?: name)?)\s*(?:named|called|:)?\s*[\"“']([^\"”'\n]{4,120})[\"”']", re.I)
RX_HOST = re.compile(r"(?<![\w.\\-])([A-Z][A-Z0-9]{1,14}(?:-[A-Z0-9]{1,15}){1,5})(?![\w-])")
RX_ACCOUNT = re.compile(r"(?<![\w\\])([A-Z][A-Z0-9_-]{1,15})\\([A-Za-z0-9._$-]{2,40})(?![\w\\])")
RX_USER = re.compile(r"\b(?:user(?:name)?|account|login id|user id)\s+(?:id\s+)?[\"'“]?([A-Za-z0-9._$@-]{3,40})", re.I)
RX_REF = re.compile(r"\b(CERT-?In[-\s/]?(?:ref\.?\s*)?[A-Za-z]*-?\d{5,}|CIVN-\d{4}-\d{2,6}|CERTIn-\d{4,}|"
                    r"FIR\s*(?:No\.?|Number)\s*[:#]?\s*[\w/-]{2,30}|(?:Case|Complaint|Acknowledgement)\s*(?:No\.?|Number|ID)\s*"
                    r"[:#]?\s*[\w/-]{3,30}|NCRP[\s:#-]*\d{6,})", re.I)
RX_LAW = re.compile(r"\b(?:section|sec\.?|s\.|u/s)\s*(\d{1,3}[A-Z]{0,2}(?:\(\w\))?)\s*(?:of\s+(?:the\s+)?)?(IT Act|"
                    r"Information Technology Act|BNS|Bharatiya Nyaya Sanhita|IPC|DPDP)", re.I)
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
RX_DATE = re.compile(r"\b(?:(\d{1,2})(?:st|nd|rd|th)?[ -](jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?,?"
                     r"(?:[ -](\d{4}))?|(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.? (\d{1,2})(?:st|nd|rd|th)?,? "
                     r"(\d{4})|(\d{4})-(\d{2})-(\d{2})|(\d{1,2})[/.](\d{1,2})[/.](\d{4}))\b", re.I)
RX_YEAR = re.compile(r"\b(19[89]\d|20\d\d)\b")
COMMON_DOMAINS = {"github.com", "google.com", "microsoft.com", "windows.com", "office.com", "live.com", "outlook.com",
                  "firebaseio.com", "googleapis.com", "gstatic.com", "amazonaws.com", "cloudflare.com", "apple.com",
                  "mitre.org", "attack.mitre.org", "cert-in.org.in", "nvd.nist.gov", "virustotal.com", "w3.org",
                  "youtube.com", "facebook.com", "whatsapp.com", "instagram.com", "telegram.org", "twitter.com", "x.com",
                  "linkedin.com", "wikipedia.org", "gov.in", "nic.in", "schemas.microsoft.com", "adobe.com",
                  "fonts.googleapis.com", "claude.ai", "anthropic.com", "example.com", "example.org"}
HOST_STOP = re.compile(r"^(?:CVE|T\d|ATT|MITRE|CERT|CIVN|FIR|NCRP|IT|IP|TCP|UDP|DNS|HTTP|HTTPS|SHA|MD5|UTF|ISO|IEEE|"
                       r"COVID|ID|AD|DC|OS|PC|USB|S-1|UTC|IST|GMT|PDF|API|URL|NIST|SOC|EDR|XDR|NDR|SIEM|SOAR)$|^S-\d")
IOC_SECTION = re.compile(r"indicator|\bioc|infrastructure|\bc2\b|command and control|malicious (domain|ip|url|host)|"
                         r"\bblock(list| list)?\b", re.I)
HOSTILE_CTX = re.compile(r"\bc2\b|malicious|attacker|threat actor|brute[- ]?force|password spray|payload|dropper|"
                         r"\bdropped\b|downloaded (?:from|via)|download(?:ed)? .{0,30}from|beacon|exfiltrat|phishing (?:link|url|"
                         r"site|page|domain)|attack(?:ed|s)? from|originat|scann(?:ed|ing) from|staging|lure|callback|"
                         r"reverse shell|\bimplant\b|hostile|contacted|connect", re.I)
USER_STOP = {"domain", "enterprise", "schema", "users", "administrators", "system", "authority", "builtin", "windows",
             "program", "nt", "everyone", "network"}
HOST_CTX = re.compile(r"host|computer|\bpc\b|system|server|workstation|machine|endpoint|laptop|desktop|\bdc\b", re.I)
REC_SECTION = re.compile(r"lesson|recommend|mitigat|remediat|action|way forward|suggest|advis|prevent|countermeasure", re.I)
REC_VERB = re.compile(r"^(?:block|enable|disable|patch|update|upgrade|reset|revoke|rotate|review|restrict|enforce|apply|"
                      r"isolate|monitor|forward|deploy|implement|remove|replace|use|ensure|conduct|train|educate|limit|"
                      r"configure|audit|collect|image|preserve|report|install|segment|harden|set|add|adopt|avoid|"
                      r"verify|confirm|identify|pull|parse|find|decide|check)\b", re.I)


def _refang(s):
    return (s.replace("[.]", ".").replace("(.)", ".").replace("[:]", ":").replace("hxxp", "http").replace("hXXp", "http")
            .replace("fxp", "ftp").replace("[@]", "@").replace("[at]", "@"))


def _date(m, year_hint):
    try:
        if m.group(1):
            y = int(m.group(3) or year_hint or 0)
            return datetime(y, MONTHS[m.group(2)[:3].lower()], int(m.group(1))) if y else None
        if m.group(4):
            return datetime(int(m.group(6)), MONTHS[m.group(4)[:3].lower()], int(m.group(5)))
        if m.group(7):
            return datetime(int(m.group(7)), int(m.group(8)), int(m.group(9)))
        if m.group(10):
            return datetime(int(m.group(12)), int(m.group(11)), int(m.group(10)))   # Indian format dd/mm/yyyy
    except (ValueError, KeyError):
        return None
    return None


def _sentences(text):
    """Lines, split further at sentence ends; keeps table rows ('a | b | c') together."""
    out = []
    for ln in text.split("\n"):
        ln = ln.strip()
        if not ln:
            continue
        if " | " in ln or len(ln) < 220:
            out.append(ln)
        else:
            out.extend(s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“])", ln) if s.strip())
    return out


def _sections(lines):
    """Assign each line the most recent heading-looking line (short, few full stops)."""
    def is_head(ln):
        words = ln.split()
        return 1 <= len(words) <= 12 and not ln.endswith((".", ",", ";")) and " | " not in ln and len(ln) <= 90 and \
            bool(re.match(r"^(?:\d{1,2}[.)]?\s+)?[A-Z]", ln))
    heads = [is_head(ln) for ln in lines]
    total = Counter(ln for ln, h in zip(lines, heads) if h)
    seen = Counter()
    cur, out = "", []
    for i, ln in enumerate(lines):
        if heads[i]:
            seen[ln] += 1
            run, j = 1, i - 1
            while j >= 0 and heads[j]:
                run, j = run + 1, j - 1
            k = i + 1
            while k < len(lines) and heads[k]:
                run, k = run + 1, k + 1
            # a heading repeated later is a table-of-contents entry; long runs of short lines are lists
            cur = "" if seen[ln] < total[ln] or run >= 5 else ln
        out.append((cur, ln))
    return out


def _ip_info(ip, inv):
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return None, ""
    if a.is_loopback or a.is_unspecified or a.is_multicast or a.is_link_local or a.is_reserved:
        return "skip", ""
    try:
        import trust
        private = trust.is_private_ip(ip)
    except Exception:  # noqa: BLE001
        private = a.is_private
    cat = ""
    if inv is not None:
        try:
            cat = inv.classify(ip)["category"]
        except Exception:  # noqa: BLE001
            cat = ""
    trusted = cat in ("configured_internal", "approved_asset", "configured_isp", "known_external_service")
    if trusted or private:
        return "asset", cat or "private"
    return "public", cat


def _inventory():
    try:
        import hunt
        return hunt._inventory()
    except Exception:  # noqa: BLE001
        return None


# ====================================================================== extraction

def extract(text, title_hint="", name=""):
    text = text[:MAX_TEXT].replace("\r", "")
    text = re.sub(r"[\u200b\ufeff]", "", text).replace("\u2011", "-").replace("\u2013", "-")
    lines = _sentences(text)
    rep = Counter(ln for ln in lines if len(ln) < 120)
    lines = [ln for ln in lines if rep.get(ln, 0) < 3]          # running page headers / footers / classification bands
    sec_lines = _sections(lines)
    headings = {sec for sec, _ in sec_lines}
    low = text.lower()
    inv = _inventory()

    # ---- title / references / dates
    title = (title_hint or "").strip()
    if not title or len(title) < 4:
        title = next((ln for ln in lines[:40] if 8 <= len(ln) <= 140 and not RX_REF.search(ln) and
                      not re.fullmatch(r"[\W\d]+|restricted|confidential|secret|top secret", ln, re.I)), name or "Case report")
    refs = []
    for m in RX_REF.finditer(text):
        v = re.sub(r"\s+", " ", m.group(1)).strip(" :#")
        v = re.sub(r"^CERT-?In[-\s/]?ref\.?\s*", "", v, flags=re.I) if re.search(r"CERTIn-\d", v) else v
        core = re.sub(r"\D", "", v) or v.lower()
        if core not in {re.sub(r"\D", "", r) or r.lower() for r in refs}:
            refs.append(v)
    years = Counter(int(y) for y in RX_YEAR.findall(text))
    year_hint = years.most_common(1)[0][0] if years else None
    timeline, dates = [], []
    for ln in lines:
        lh = RX_YEAR.search(ln)
        yh = int(lh.group(1)) if lh else year_hint
        ds = []
        for m in RX_DATE.finditer(ln):
            d = _date(m, yh)
            if d and 1990 <= d.year <= 2100:
                ds.append(d)
        if ds:
            dates.extend(ds)
            if 25 <= len(ln) <= 600 and " | " not in ln[:3]:
                timeline.append({"date": ds[0].strftime("%Y-%m-%d"), "text": ln[:400]})
    seen_tl, tl = set(), []
    for t in sorted(timeline, key=lambda x: x["date"]):
        k = (t["date"], t["text"][:80])
        if k not in seen_tl:
            seen_tl.add(k)
            tl.append(t)
    timeline = tl[:150]

    # ---- crime classification
    scores, why = Counter(), defaultdict(Counter)
    for k, (w, rx) in CRIME_RX.items():
        for m in rx.finditer(low):
            scores[k] += w
            why[k][m.group(0)] += 1
    total = sum(scores.values()) or 1
    crimes = [{"type": k, "score": v, "share": round(100 * v / total), "evidence": [x for x, _ in why[k].most_common(6)]}
              for k, v in scores.most_common() if v >= 4 or v == scores.most_common(1)[0][1]]
    primary = crimes[0]["type"] if crimes else "Unclassified"

    # ---- actors, malware, CVEs
    actors = []
    for k, p in ACTORS.items():
        n = len(re.findall(p, low))
        if n:
            actors.append({"name": k, "mentions": n})
    actors.sort(key=lambda a: -a["mentions"])
    mal = Counter()
    canon = {m.lower(): m for m in MALWARE}
    for m in MALWARE_RX.finditer(text):
        mal[canon.get(m.group(1).lower(), m.group(1))] += 1
    for m in MALWARE_SHAPE.finditer(text):
        if m.group(1).lower() not in canon:
            mal[m.group(1)] += 1
    malware = [{"name": k, "mentions": v} for k, v in mal.most_common(40)]
    cves = sorted({c.upper() for c in RX_CVE.findall(text)})

    # ---- techniques (explicit IDs + implied by patterns)
    techs = {}
    for m in RX_TECH.finditer(text):
        tid = m.group(1)
        ids = [tid] + ([tid.split(".")[0] + "." + m.group(2)] if m.group(2) else [])
        for t in ids:
            name = TECH_NAMES.get(t, ("", ""))[0]
            if not name and m.group(3) and t == tid:
                name = re.split(r"\s{2,}| \| |,", m.group(3).strip())[0][:60]
            e = techs.setdefault(t, {"id": t, "name": name, "tactic": TECH_NAMES.get(t, ("", ""))[1], "source": "report",
                                     "mentions": 0})
            e["mentions"] += 1
            if not e["name"] and name:
                e["name"] = name
    patterns, weaknesses = [], []
    for k, (kind, tid, rx) in PATTERN_RX.items():
        hits = [ln for ln in lines if rx.search(ln)]
        if not hits:
            continue
        item = {"name": k, "technique": tid, "mentions": len(hits), "evidence": hits[0][:300]}
        (patterns if kind == "attack" else weaknesses).append(item)
        if tid and tid not in techs:
            techs[tid] = {"id": tid, "name": TECH_NAMES.get(tid, ("", ""))[0], "tactic": TECH_NAMES.get(tid, ("", ""))[1],
                          "source": "inferred", "mentions": len(hits)}
    try:
        import rules as rulebook
        for t in techs.values():
            if not t["tactic"] or not t["name"]:
                info = rulebook.technique(t["id"])
                t["name"] = t["name"] or info.get("name", "")
                t["tactic"] = t["tactic"] or info.get("tactic", "")
    except Exception:  # noqa: BLE001
        pass
    patterns.sort(key=lambda x: -x["mentions"])
    weaknesses.sort(key=lambda x: -x["mentions"])
    techniques = sorted(techs.values(), key=lambda t: (t["source"] != "report", t["id"]))

    # ---- indicators and assets
    ents = {}

    def add(typ, value, role, ctx, line=""):
        value = value.strip().strip(".,;:")
        if not value or len(value) > 300:
            return
        k = (typ, value.lower())
        e = ents.get(k)
        if e is None:
            ents[k] = {"type": typ, "value": value, "role": role, "context": (ctx or line)[:240]}
        elif role == "indicator" and e["role"] == "mentioned":
            e["role"], e["context"] = role, (ctx or line)[:240]

    host_names = set()
    for sec, ln in sec_lines:
        ioc_ctx = bool(IOC_SECTION.search(sec)) or bool(IOC_SECTION.search(ln))
        ln_r = _refang(ln)
        for m in RX_URL.finditer(ln_r):
            add("url", m.group(0).rstrip(".,;"), "indicator" if ioc_ctx or HOSTILE_CTX.search(ln) else "mentioned", ln)
        for m in RX_EMAIL.finditer(ln_r):
            add("email", m.group(0), "indicator" if ioc_ctx else "mentioned", ln)
        for m in RX_HASH.finditer(ln):
            v = m.group(1)
            if not re.fullmatch(r"\d+", v):
                add("hash", v.lower(), "indicator", ln)
        for m in RX_IP.finditer(ln_r):
            ip = m.group(1).replace("[", "").replace("]", "")
            kind, cat = _ip_info(ip, inv)
            if kind in (None, "skip"):
                continue
            if kind == "asset":
                add("internal_ip", ip, "asset", f"{cat}: {ln}")
            else:
                add("ip", ip, "indicator" if ioc_ctx or HOSTILE_CTX.search(ln) else "mentioned", ln)
        for m in RX_ACCOUNT.finditer(ln):
            dom, user = m.group(1), m.group(2)
            if len(dom) >= 2 and not re.fullmatch(r"[A-Z]:?", dom) and user.lower() not in USER_STOP:
                add("account", f"{dom}\\{user}", "asset", ln)
        for m in RX_USER.finditer(ln):
            u = m.group(1)
            if re.search(r"\d", u) or "." in u or "_" in u:
                add("account", u, "asset", ln)
        for m in RX_HOST.finditer(ln):
            h = m.group(1)
            if HOST_STOP.search(h.split("-")[0]) or RX_CVE.fullmatch(h) or not re.search(r"\d", h) or \
                    sum(c.isalpha() for c in h) < 3 or re.fullmatch(r"[A-Z]{1,6}-\d+", h) or \
                    (len(h) < 9 and not HOST_CTX.search(ln)):
                continue
            host_names.add(h.lower())
            add("host", h, "asset", ln)
        for m in RX_TASK.finditer(ln):
            add("scheduled_task", m.group(1).strip(), "indicator" if ioc_ctx or re.search(r"malicious|malware|implant|attacker|"
                                                                               r"persist|backdoor", ln, re.I)
                else "mentioned", ln)
        for m in RX_REG.finditer(ln):
            add("registry", m.group(0).rstrip(".,;"), "mentioned", ln)
        for m in RX_WINPATH.finditer(ln):
            p = m.group(0).rstrip(".,;)")
            if len(p) > 6 and "\\" in p.strip("\\") and not p.lower().startswith(("c:\\windows\\system32\\drivers\\etc",)):
                add("path", p, "indicator" if ioc_ctx or re.search(r"malicious|implant|malware|payload|persist", ln, re.I)
                    else "mentioned", ln)
        for m in RX_FILE.finditer(ln):
            f = m.group(1).strip()
            f = re.split(r"[\\/]", f)[-1].strip()
            ext = f.rsplit(".", 1)[-1].lower()
            if len(f) < 4 or " " in f and ext not in ("exe", "zip", "rar", "lnk", "hta", "dll", "apk", "iso"):
                continue
            risky = ext in ("exe", "dll", "zip", "rar", "7z", "iso", "img", "lnk", "hta", "js", "jse", "vbs", "vbe", "ps1",
                            "bat", "cmd", "scr", "docm", "xlsm", "pptm", "apk", "msi", "jar", "chm", "one", "sys")
            if risky:
                add("file", f, "indicator" if ioc_ctx or re.search(r"malicious|implant|malware|payload|lure|stealer|"
                                                                  r"persist|dropped|staged", ln, re.I) else "mentioned", ln)
        for m in RX_DOMAIN.finditer(ln_r):
            d = m.group(1).lower().replace("[.]", ".").replace("(.)", ".").rstrip(".")
            tld = m.group(2).lower()
            if tld in NOT_TLD or d.count(".") < 1 or re.fullmatch(r"[\d.]+", d) or len(tld) < 2:
                continue
            if d in COMMON_DOMAINS and not ioc_ctx:
                continue
            first = d.split(".")[0]
            if first in host_names:
                add("internal_domain", d, "asset", ln)       # FQDN of a victim host: its parent is the victim domain
                if d.count(".") >= 2:
                    add("internal_domain", d.split(".", 1)[1], "asset", ln)
                continue
            if re.search(r"\b(?:member of|joined (?:to )?|domain name:?|in the domain|ad domain|domain)\s+" + re.escape(d),
                         ln, re.I) and not (ioc_ctx and re.search(r"infrastructure|malicious|\bc2\b|indicator", ln, re.I)):
                add("internal_domain", d, "asset", ln)
                continue
            role = "indicator" if (ioc_ctx or HOSTILE_CTX.search(ln)) and d not in COMMON_DOMAINS else "mentioned"
            add("domain", d, role, ln)
    # domains that are only victims' FQDN suffixes
    victim = {e["value"].lower() for e in ents.values() if e["type"] == "internal_domain"}
    for k, e in list(ents.items()):
        if e["type"] == "domain" and any(e["value"].lower() == v or e["value"].lower().endswith("." + v) for v in victim):
            if ("internal_domain", k[1]) in ents:
                del ents[k]
                continue
            e["type"], e["role"] = "internal_domain", "asset"
        if e["type"] == "domain" and e["value"].lower() in COMMON_DOMAINS:
            e["role"] = "mentioned"
    for e in ents.values():
        e["hunt"] = int(e["role"] == "indicator" and e["type"] in ("ip", "domain", "url", "hash"))
    entities = sorted(ents.values(), key=lambda e: (e["role"] != "indicator", e["type"], e["value"].lower()))

    # ---- recommendations
    recs = []
    for sec, ln in sec_lines:
        clean = ln.split(" | ")
        cand = []
        if REC_SECTION.search(sec):
            cand = [c for c in clean if len(c) >= 20]
        elif REC_VERB.match(ln) and len(ln) >= 25:
            cand = [ln]
        for c in cand:
            c = c.strip()
            if c and c not in recs and c not in headings and not REC_SECTION.fullmatch(c) and len(c.split()) >= 4:
                recs.append(c[:400])
    recs = recs[:40]

    # ---- legal sections quoted
    laws = sorted({f"{m.group(2).strip()} s.{m.group(1)}" for m in RX_LAW.finditer(text)})

    # ---- summary and severity
    cand = [ln for ln in lines[:200] if 80 <= len(ln) <= 700 and " | " not in ln and len(re.findall(r"\d [A-Z]", ln)) < 4 and
            re.search(r"compromis|attack|phish|malware|fraud|breach|ransom|victim|hack|incident|stole|leak|intrusion", ln, re.I)]
    summary = " ".join(cand[:2])[:900] or " ".join(ln for ln in lines[:6])[:600]
    sev = CRIME_SEVERITY.get(primary, "medium")
    if actors and SEV_RANK[sev] > 1:
        sev = "high"
    if any(c["type"] in ("Ransomware", "APT / cyber espionage", "Supply-chain compromise") for c in crimes[:2]):
        sev = "critical"
    report_date = max(dates).strftime("%Y-%m-%d") if dates else ""
    tl_dates = [t["date"] for t in timeline]
    return {
        "title": re.sub(r"\s+", " ", title)[:200], "refs": refs[:10], "report_date": report_date,
        "first_date": min(tl_dates) if tl_dates else "", "last_date": max(tl_dates) if tl_dates else "",
        "crime_type": primary, "crimes": crimes[:6], "severity": sev, "actors": actors, "malware": malware, "cves": cves,
        "techniques": techniques, "tactics": sorted({t["tactic"] for t in techniques if t["tactic"]}),
        "patterns": patterns, "weaknesses": weaknesses, "entities": entities, "timeline": timeline,
        "recommendations": recs, "legal_quoted": laws, "legal_suggested": LEGAL.get(primary, []),
        "summary": summary, "stats": {"characters": len(text), "lines": len(lines),
                                      "indicators": sum(1 for e in entities if e["role"] == "indicator"),
                                      "assets": sum(1 for e in entities if e["role"] == "asset")},
    }


# ====================================================================== store

def _now():
    return config_store.now_iso()


def import_report(data, name, actor="", cfg=None, progress=None, origin=None):
    """-> {"id", "duplicate": bool, "case": {...}}"""
    if not data:
        raise ValueError("empty file")
    if len(data) > MAX_BYTES:
        raise ValueError(f"file is larger than {MAX_BYTES // 1048576} MB")
    sha = hashlib.sha256(data).hexdigest()
    with _lock:
        conn = connect()
        try:
            row = conn.execute("SELECT id, title FROM cases WHERE sha256=?", (sha,)).fetchone()
        finally:
            conn.close()
    text, title, kind, method = to_text(data, name, cfg, progress)
    info = extract(text, title, name)
    info["extraction"] = {"method": method, "kind": kind}
    if origin:
        info["origin"] = origin
    store = _dir() / "files"
    store.mkdir(exist_ok=True)
    ext = {"pdf": ".pdf", "html": ".html", "docx": ".docx"}.get(kind) or \
        (Path(name).suffix.lower() if kind == "image" and re.fullmatch(r"\.[a-z]{2,5}", Path(name).suffix.lower()) else ".txt")
    fp = store / (sha + ext)
    fp.write_bytes(data)
    try:
        fp.chmod(0o600)
    except OSError:
        pass
    (store / (sha + ".txt.extracted")).write_text(text[:MAX_TEXT], encoding="utf-8")
    if row:      # the same report again: overwrite the stored case, keep its number and the analyst's notes
        with _lock:
            conn = connect()
            try:
                old = conn.execute("SELECT data FROM cases WHERE id=?", (row["id"],)).fetchone()
                if not origin:
                    prev = json.loads((old["data"] if old else None) or "{}").get("origin")
                    if prev:
                        info["origin"] = prev
                conn.execute(
                    "UPDATE cases SET title=?, file_name=?, kind=?, bytes=?, imported=?, actor=?, crime_type=?, severity=?, "
                    "ref=?, report_date=?, first_date=?, last_date=?, summary=?, data=? WHERE id=?",
                    (info["title"], name[:200], kind, len(data), _now(), actor, info["crime_type"], info["severity"],
                     ", ".join(info["refs"][:3]), info["report_date"], info["first_date"], info["last_date"], info["summary"],
                     json.dumps({k: v for k, v in info.items() if k != "entities"}), row["id"]))
                _write_entities(conn, row["id"], info)
                conn.commit()
            finally:
                conn.close()
        sync_feed(cfg)
        config_store.audit(actor, "cases", "reimport", name, detail=f"case {row['id']} overwritten")
        return {"id": row["id"], "duplicate": True, "replaced": True, "title": info["title"], "case": get(row["id"])}
    with _lock:
        conn = connect()
        try:
            cur = conn.execute(
                "INSERT INTO cases(title, file_name, sha256, kind, bytes, imported, actor, crime_type, severity, ref, "
                "report_date, first_date, last_date, summary, data) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (info["title"], name[:200], sha, kind, len(data), _now(), actor, info["crime_type"], info["severity"],
                 ", ".join(info["refs"][:3]), info["report_date"], info["first_date"], info["last_date"], info["summary"],
                 json.dumps({k: v for k, v in info.items() if k != "entities"})))
            cid = cur.lastrowid
            _write_entities(conn, cid, info)
            conn.commit()
        finally:
            conn.close()
    sync_feed(cfg)
    config_store.audit(actor, "cases", "import", name, detail=f"case {cid}: {info['crime_type']}")
    return {"id": cid, "duplicate": False, "case": get(cid)}


def _write_entities(conn, cid, info):
    conn.execute("DELETE FROM entities WHERE case_id=?", (cid,))
    rows = [(cid, e["type"], e["value"], e["role"], e["context"], e["hunt"]) for e in info["entities"]]
    rows += [(cid, "actor", a["name"], "intel", "", 0) for a in info["actors"]]
    rows += [(cid, "malware", m["name"], "intel", "", 0) for m in info["malware"]]
    rows += [(cid, "technique", t["id"], "intel", t["name"], 0) for t in info["techniques"]]
    rows += [(cid, "cve", c, "intel", "", 0) for c in info["cves"]]
    rows += [(cid, "pattern", p["name"], "intel", p["technique"], 0) for p in info["patterns"]]
    conn.executemany("INSERT INTO entities(case_id, type, value, role, context, hunt) VALUES (?,?,?,?,?,?)", rows)


def reanalyse(cid, actor="", cfg=None):
    conn = connect()
    try:
        r = conn.execute("SELECT * FROM cases WHERE id=?", (int(cid),)).fetchone()
    finally:
        conn.close()
    if not r:
        return None
    store = _dir() / "files"
    tp = store / (r["sha256"] + ".txt.extracted")
    text = tp.read_text(encoding="utf-8") if tp.exists() else ""
    old = json.loads(r["data"] or "{}")
    info = extract(text, old.get("title") or r["title"], r["file_name"])
    info["extraction"] = old.get("extraction", {})
    with _lock:
        conn = connect()
        try:
            conn.execute("UPDATE cases SET crime_type=?, severity=?, ref=?, report_date=?, first_date=?, last_date=?, "
                         "summary=?, data=? WHERE id=?",
                         (info["crime_type"], info["severity"], ", ".join(info["refs"][:3]), info["report_date"],
                          info["first_date"], info["last_date"], info["summary"],
                          json.dumps({k: v for k, v in info.items() if k != "entities"}), int(cid)))
            _write_entities(conn, int(cid), info)
            conn.commit()
        finally:
            conn.close()
    sync_feed(cfg)
    return get(cid)


def list_cases(q=None, crime=None):
    if not db_path().exists():
        return []
    conn = connect()
    try:
        sql, params = "SELECT id, title, file_name, kind, imported, crime_type, severity, ref, report_date, first_date, " \
                      "last_date, summary, hunt_enabled, last_hunt, data FROM cases WHERE 1=1", []
        if crime:
            sql += " AND crime_type=?"
            params.append(crime)
        if q:
            like = f"%{q}%"
            sql += (" AND (title LIKE ? OR summary LIKE ? OR ref LIKE ? OR crime_type LIKE ? OR id IN "
                    "(SELECT case_id FROM entities WHERE value LIKE ?))")
            params += [like] * 5
        out = []
        for r in conn.execute(sql + " ORDER BY COALESCE(NULLIF(report_date,''), imported) DESC, id DESC LIMIT 1000", params):
            d = dict(r)
            data = json.loads(d.pop("data") or "{}")
            d["actors"] = [a["name"] for a in data.get("actors", [])][:3]
            d["malware"] = [m["name"] for m in data.get("malware", [])][:4]
            d["techniques"] = len(data.get("techniques", []))
            d["indicators"] = (data.get("stats") or {}).get("indicators", 0)
            out.append(d)
        return out
    finally:
        conn.close()


def get(cid):
    conn = connect()
    try:
        r = conn.execute("SELECT * FROM cases WHERE id=?", (int(cid),)).fetchone()
        if not r:
            return None
        row = dict(r)
        d = json.loads(row.pop("data") or "{}")
        d.update(row)                     # stored columns (edited by analysts) win over the extracted values
        d["entities"] = [dict(x) for x in conn.execute(
            "SELECT id, type, value, role, context, hunt FROM entities WHERE case_id=? AND role!='intel' "
            "ORDER BY role!='indicator', type, value", (int(cid),))]
        # the same intel in other cases (correlation)
        related = defaultdict(lambda: {"shared": []})
        for x in conn.execute(
                "SELECT e2.case_id, c.title, c.crime_type, e1.type, e1.value FROM entities e1 JOIN entities e2 "
                "ON e2.value=e1.value AND e2.type=e1.type AND e2.case_id!=e1.case_id JOIN cases c ON c.id=e2.case_id "
                "WHERE e1.case_id=? AND (e1.role IN ('indicator','asset','intel')) AND e1.type NOT IN ('pattern') "
                "LIMIT 2000", (int(cid),)):
            rel = related[x["case_id"]]
            rel.update(id=x["case_id"], title=x["title"], crime_type=x["crime_type"])
            if len(rel["shared"]) < 15 and f"{x['type']}: {x['value']}" not in rel["shared"]:
                rel["shared"].append(f"{x['type']}: {x['value']}")
        d["related"] = sorted(related.values(), key=lambda r: -len(r["shared"]))[:20]
        d.pop("sha256", None)
        return d
    finally:
        conn.close()


def update(cid, actor="", crime_type=None, severity=None, notes=None, title=None, hunt_enabled=None, entity_hunt=None,
           cfg=None):
    sets, params = [], []
    if crime_type is not None:
        if crime_type not in CRIME and crime_type != "Unclassified":
            raise ValueError("unknown crime type")
        sets.append("crime_type=?")
        params.append(crime_type)
    if severity is not None:
        if severity not in SEV_RANK:
            raise ValueError("severity must be critical, high, medium, low or info")
        sets.append("severity=?")
        params.append(severity)
    if notes is not None:
        sets.append("notes=?")
        params.append(str(notes)[:20000])
    if title is not None and str(title).strip():
        sets.append("title=?")
        params.append(str(title).strip()[:200])
    if hunt_enabled is not None:
        sets.append("hunt_enabled=?")
        params.append(int(bool(hunt_enabled)))
    with _lock:
        conn = connect()
        try:
            if not conn.execute("SELECT 1 FROM cases WHERE id=?", (int(cid),)).fetchone():
                return False
            if sets:
                conn.execute(f"UPDATE cases SET {', '.join(sets)} WHERE id=?", params + [int(cid)])
            for eid, on in (entity_hunt or {}).items():
                conn.execute("UPDATE entities SET hunt=? WHERE id=? AND case_id=? AND type IN ('ip','domain','url','hash')",
                             (int(bool(on)), int(eid), int(cid)))
            conn.commit()
        finally:
            conn.close()
    sync_feed(cfg)
    config_store.audit(actor, "cases", "update", str(cid))
    return True


def delete(cid, actor="", cfg=None):
    with _lock:
        conn = connect()
        try:
            r = conn.execute("SELECT sha256 FROM cases WHERE id=?", (int(cid),)).fetchone()
            if not r:
                return False
            conn.execute("DELETE FROM entities WHERE case_id=?", (int(cid),))
            conn.execute("DELETE FROM cases WHERE id=?", (int(cid),))
            conn.commit()
        finally:
            conn.close()
    for f in (_dir() / "files").glob(r["sha256"] + "*"):
        try:
            f.unlink()
        except OSError:
            pass
    sync_feed(cfg)
    config_store.audit(actor, "cases", "delete", str(cid))
    return True


def original(cid):
    conn = connect()
    try:
        r = conn.execute("SELECT sha256, kind, file_name FROM cases WHERE id=?", (int(cid),)).fetchone()
    finally:
        conn.close()
    if not r:
        return None
    found = [p for p in (_dir() / "files").glob(r["sha256"] + ".*") if not p.name.endswith(".extracted")]
    return (found[0].read_bytes(), r["kind"], r["file_name"]) if found else None


def stats():
    if not db_path().exists():
        return {"cases": 0, "by_crime": [], "by_severity": {}, "techniques": [], "technique_count": 0, "actors": [], "malware": [],
                "patterns": [], "recurring": [], "indicators": 0, "tactics": []}
    conn = connect()
    try:
        n = conn.execute("SELECT COUNT(*) FROM cases").fetchone()[0]
        by_crime = [dict(r) for r in conn.execute("SELECT crime_type AS type, COUNT(*) AS cases FROM cases GROUP BY 1 "
                                                  "ORDER BY 2 DESC")]
        by_sev = dict(conn.execute("SELECT severity, COUNT(*) FROM cases GROUP BY 1").fetchall())

        def top(t, k=12):
            return [dict(r) for r in conn.execute(
                "SELECT value, MAX(context) AS label, COUNT(DISTINCT case_id) AS cases FROM entities WHERE type=? "
                "GROUP BY value ORDER BY cases DESC, value LIMIT ?", (t, k))]
        recurring = [dict(r) for r in conn.execute(
            "SELECT type, value, COUNT(DISTINCT case_id) AS cases FROM entities WHERE role IN ('indicator','asset') "
            "AND type IN ('ip','domain','url','hash','file','host','account','email','scheduled_task') GROUP BY type, value "
            "HAVING cases > 1 ORDER BY cases DESC LIMIT 30")]
        nind = conn.execute("SELECT COUNT(DISTINCT value) FROM entities WHERE role='indicator'").fetchone()[0]
        ntech = conn.execute("SELECT COUNT(DISTINCT value) FROM entities WHERE type='technique'").fetchone()[0]
        tactics = Counter()
        for r in conn.execute("SELECT data FROM cases"):
            for t in json.loads(r["data"] or "{}").get("tactics", []):
                tactics[t] += 1
        return {"cases": n, "by_crime": by_crime, "by_severity": by_sev, "techniques": top("technique"),
                "actors": top("actor"), "malware": top("malware"), "patterns": top("pattern"), "recurring": recurring,
                "indicators": nind, "technique_count": ntech, "tactics": [{"tactic": k, "cases": v} for k, v in tactics.most_common()]}
    finally:
        conn.close()


# ====================================================================== hunting integration

def feed_rows():
    if not db_path().exists():
        return []
    conn = connect()
    try:
        return [dict(r) for r in conn.execute(
            "SELECT e.type, e.value, c.id AS case_id, c.title, c.crime_type FROM entities e JOIN cases c ON c.id=e.case_id "
            "WHERE e.hunt=1 AND c.hunt_enabled=1 AND e.type IN ('ip','domain','url','hash') ORDER BY c.id, e.type")]
    finally:
        conn.close()


def sync_feed(cfg=None):
    """Write config/ioc/case-library.csv (read by the hunting store and Log Analysis like any other feed).
    Trusted / private addresses never reach it."""
    if cfg is not None and not cfg.get("cases_feed_enabled", True):
        rows = []
    else:
        rows = feed_rows()
    inv = _inventory()
    p = feed_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    import csv
    seen = set()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["type", "value", "source", "description"])
    for r in rows:
        if r["type"] == "ip" and _ip_info(r["value"], inv)[0] != "public":
            continue
        k = (r["type"], r["value"].lower())
        if k in seen:
            continue
        seen.add(k)
        w.writerow([r["type"], r["value"], f"CASE-{r['case_id']}", f"{r['title']} ({r['crime_type']})"[:200]])
    tmp = p.with_suffix(".tmp")
    tmp.write_text(buf.getvalue(), encoding="utf-8")
    tmp.replace(p)
    return len(seen)


def hunt_case(cid, cfg=None, actor=""):
    """Search the imported logs for this case: its indicators (raises alerts), hosts / accounts, and the hunt packs of
    its ATT&CK techniques."""
    import hunt
    import soc
    c = get(cid)
    if not c:
        return None
    sync_feed(cfg)
    out = {"case": int(cid), "indicators": [], "assets": [], "packs": [], "alerts_new": 0, "errors": []}
    if not hunt.db_path().exists():
        out["errors"].append("the hunting store is empty - import logs on the Threat Hunting page first")
        return out
    try:
        hunt.retro_hunt(0, cfg)
    except Exception as e:  # noqa: BLE001
        out["errors"].append(f"indicator search: {str(e)[:150]}")
    hconn = hunt.connect()
    try:
        hits = [dict(r) for r in hconn.execute(
            "SELECT h.ioc_type, h.ioc_value, COUNT(*) AS events, MIN(e.ts) AS first, MAX(e.ts) AS last, MAX(e.host) AS host, "
            "MAX(e.user) AS user, MAX(e.src_ip) AS src_ip FROM ioc_hits h JOIN events e ON e.id=h.event "
            "WHERE h.source=? GROUP BY h.ioc_type, h.ioc_value ORDER BY events DESC LIMIT 200", (f"CASE-{int(cid)}",))]
    finally:
        hconn.close()
    for x in hits:
        ent = {"users": [x["user"]] if x["user"] else [], "hosts": [x["host"]] if x["host"] else [],
               "ips": [x["ioc_value"]] if x["ioc_type"] == "ip" else ([x["src_ip"]] if x["src_ip"] else []),
               "domains": [x["ioc_value"]] if x["ioc_type"] in ("domain", "url") else []}
        _, created = soc.raise_alert("ioc", f"case:{cid}:{x['ioc_type']}:{x['ioc_value']}",
                                     f"Indicator from case #{cid} seen in logs: {x['ioc_value']}",
                                     "critical" if c["severity"] == "critical" else "high", "", "", ent,
                                     [f"Case #{cid} {c['title']} ({c['crime_type']}); {x['events']} events {x['first']} .. "
                                      f"{x['last']}"[:300]], count=x["events"], source_ref=f"case-{cid}",
                                     first_seen=x["first"], last_seen=x["last"], key_extra=x["ioc_value"])
        out["alerts_new"] += created
    out["indicators"] = hits
    for e in c["entities"]:
        if e["type"] not in ("host", "account", "internal_ip") or len(out["assets"]) >= 40:
            continue
        v = e["value"].split("\\")[-1]
        field = {"host": "any_host", "account": "any_user", "internal_ip": "ip"}[e["type"]]
        try:
            r = hunt.query(f'{field}="{v}"' if e["type"] != "internal_ip" else f"ip={v}", limit=5)
            if r.get("total"):
                out["assets"].append({"type": e["type"], "value": e["value"], "events": r["total"],
                                      "query": f'{field}="{v}"' if e["type"] != "internal_ip" else f"ip={v}"})
        except Exception as ex:  # noqa: BLE001
            out["errors"].append(f"{e['value']}: {str(ex)[:100]}")
    want = {t["id"] for t in c.get("techniques", [])}
    want |= {t.split(".")[0] for t in want}
    for p in hunt.PACKS:
        pt = p.get("technique", "")
        if pt in want or pt.split(".")[0] in want:
            try:
                r = hunt.run_pack(p["id"])
                out["packs"].append({"id": p["id"], "name": p["name"], "technique": pt,
                                     "hits": r.get("total") or len(r.get("rows") or [])})
            except Exception as ex:  # noqa: BLE001
                out["errors"].append(f"{p['id']}: {str(ex)[:100]}")
    out["packs"].sort(key=lambda x: -x["hits"])
    with _lock:
        conn = connect()
        try:
            conn.execute("UPDATE cases SET last_hunt=? WHERE id=?", (_now(), int(cid)))
            conn.commit()
        finally:
            conn.close()
    config_store.audit(actor, "cases", "hunt", str(cid), detail=f"{len(hits)} indicators seen, {out['alerts_new']} new alerts")
    return out


# ====================================================================== export

def markdown(c):
    L = [f"# Case #{c['id']}: {c['title']}", "",
         f"- **Type of crime:** {c['crime_type']}  (severity {c['severity']})",
         f"- **References:** {', '.join(c.get('refs') or []) or '-'}",
         f"- **Period:** {c.get('first_date') or '?'} -> {c.get('last_date') or '?'}  · report file: {c['file_name']}", ""]
    if c.get("summary"):
        L += ["## Summary", "", c["summary"], ""]
    if c.get("crimes"):
        L += ["## Classification", "", "| Type | Score | Words that decided it |", "|---|---:|---|"] + \
             [f"| {x['type']} | {x['share']}% | {', '.join(x['evidence'])} |" for x in c["crimes"]] + [""]
    if c.get("actors") or c.get("malware"):
        L += ["## Threat actors and tools", "", f"- Actors: {', '.join(a['name'] for a in c['actors']) or '-'}",
              f"- Malware / tools: {', '.join(m['name'] for m in c['malware']) or '-'}",
              f"- CVEs: {', '.join(c.get('cves') or []) or '-'}", ""]
    if c.get("techniques"):
        L += ["## ATT&CK techniques", "", "| ID | Technique | Tactic | Source |", "|---|---|---|---|"] + \
             [f"| {t['id']} | {t['name']} | {t['tactic']} | {t['source']} |" for t in c["techniques"]] + [""]
    if c.get("patterns"):
        L += ["## Attack patterns", ""] + [f"- **{p['name']}** {('(' + p['technique'] + ')') if p['technique'] else ''}: "
                                           f"{p['evidence']}" for p in c["patterns"]] + [""]
    if c.get("weaknesses"):
        L += ["## Security weaknesses", ""] + [f"- **{p['name']}**: {p['evidence']}" for p in c["weaknesses"]] + [""]
    ind = [e for e in c["entities"] if e["role"] == "indicator"]
    if ind:
        L += ["## Indicators of compromise", "", "| Type | Value | Hunt | Context |", "|---|---|---|---|"] + \
             [f"| {e['type']} | `{e['value']}` | {'yes' if e['hunt'] else ''} | {e['context'][:120]} |" for e in ind] + [""]
    assets = [e for e in c["entities"] if e["role"] == "asset"]
    if assets:
        L += ["## Affected assets and accounts", ""] + [f"- {e['type']}: `{e['value']}`" for e in assets] + [""]
    if c.get("timeline"):
        L += ["## Timeline", ""] + [f"- **{t['date']}** {t['text']}" for t in c["timeline"]] + [""]
    if c.get("recommendations"):
        L += ["## Recommendations / lessons", ""] + [f"- {r}" for r in c["recommendations"]] + [""]
    if c.get("legal_quoted") or c.get("legal_suggested"):
        L += ["## Legal sections", "", f"- Quoted in the report: {', '.join(c.get('legal_quoted') or []) or '-'}",
              f"- Commonly applied for this crime type (verify with legal): {', '.join(c.get('legal_suggested') or [])}", ""]
    if c.get("notes"):
        L += ["## Analyst notes", "", c["notes"], ""]
    return "\n".join(L)
