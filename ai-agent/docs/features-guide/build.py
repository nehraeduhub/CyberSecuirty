"""AI Guardians SOC - Features & How It Works (A4 PDF)."""
import os
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, Image, KeepTogether, NextPageTemplate, CondPageBreak)

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
LOGO = "/home/user/CyberSecuirty/ai-agent/static/brand-shield.png"
OUT = os.path.join(HERE, "AI-Guardians-SOC-Features-and-Working.pdf")

F = "/usr/share/fonts/truetype/crosextra/"
pdfmetrics.registerFont(TTFont("Body", F + "Carlito-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Body-B", F + "Carlito-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Body-I", F + "Carlito-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Body-BI", F + "Carlito-BoldItalic.ttf"))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-B", italic="Body-I", boldItalic="Body-BI")

NAVY = colors.HexColor("#123E6B")
DEEP = colors.HexColor("#0B1F3A")
GREEN = colors.HexColor("#1E9E4F")
ORANGE = colors.HexColor("#F59E1E")
LIGHT = colors.HexColor("#EEF3F9")
INK = colors.HexColor("#16202E")
MUTED = colors.HexColor("#5A6678")
RULE = colors.HexColor("#D5DEEA")
RED = colors.HexColor("#C4122F")

CREDIT = "Designed & developed by RJ Nehra and the Tech Guardians team"
W, H = A4
LM = RM = 18 * mm

S = {
    "body": ParagraphStyle("body", fontName="Body", fontSize=10.5, leading=14.5, textColor=INK, spaceAfter=6),
    "lead": ParagraphStyle("lead", fontName="Body", fontSize=12, leading=16.5, textColor=INK, spaceAfter=8),
    "h1": ParagraphStyle("h1", fontName="Body-B", fontSize=22, leading=26, textColor=NAVY, spaceAfter=4),
    "kick": ParagraphStyle("kick", fontName="Body-B", fontSize=9, leading=11, textColor=ORANGE, spaceAfter=2),
    "h2": ParagraphStyle("h2", fontName="Body-B", fontSize=14, leading=18, textColor=NAVY, spaceBefore=8, spaceAfter=4),
    "h3": ParagraphStyle("h3", fontName="Body-B", fontSize=11.5, leading=14, textColor=GREEN, spaceBefore=6, spaceAfter=2),
    "cell": ParagraphStyle("cell", fontName="Body", fontSize=9.4, leading=12, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="Body-B", fontSize=9.6, leading=12, textColor=NAVY),
    "th": ParagraphStyle("th", fontName="Body-B", fontSize=9.4, leading=12, textColor=colors.white),
    "cap": ParagraphStyle("cap", fontName="Body-I", fontSize=9, leading=11.5, textColor=MUTED, spaceBefore=3, spaceAfter=8),
    "bul": ParagraphStyle("bul", fontName="Body", fontSize=10.5, leading=14, textColor=INK, leftIndent=12, bulletIndent=2, spaceAfter=3),
    "note": ParagraphStyle("note", fontName="Body", fontSize=10, leading=13.5, textColor=INK),
}


def P(t, st="body"):
    return Paragraph(t, S[st])


def bullets(items, st="bul"):
    return [Paragraph(i, S[st], bulletText="•") for i in items]


def table(rows, widths, head=True, zebra=True, first_bold=True):
    data = []
    for i, r in enumerate(rows):
        if head and i == 0:
            data.append([P(c, "th") for c in r])
        else:
            data.append([P(c, "cellb" if (j == 0 and first_bold) else "cell") for j, c in enumerate(r)])
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
          ("TOPPADDING", (0, 0), (-1, -1), 4.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
          ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE)]
    if head:
        st.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    if zebra:
        for i in range(1 if head else 0, len(data)):
            if i % 2 == 0:
                st.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(st))
    return t


def note(text, colour=GREEN):
    t = Table([[P(text, "note")]], colWidths=[W - LM - RM])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EAF6EE") if colour == GREEN else colors.HexColor("#FFF4E3")),
                           ("BOX", (0, 0), (-1, -1), 0.6, colour), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return t


def shot(name, caption, width=W - LM - RM):
    p = os.path.join(IMG, name + ".jpg")
    iw, ih = ImageReader(p).getSize()
    img = Image(p, width=width, height=width * ih / iw)
    frame = Table([[img]], colWidths=[width])
    frame.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, RULE), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return KeepTogether([frame, P(caption, "cap")])


def section(num, kicker, title, lead=None):
    out = [P(f"{num} · {kicker}".upper(), "kick"), P(title, "h1")]
    if lead:
        out.append(P(lead, "lead"))
    return out


def tiles(items, cols=3):
    """items: (value, label, colour)."""
    cw = (W - LM - RM) / cols
    cells = []
    for v, l, c in items:
        t = Table([[Paragraph(f'<font color="{c.hexval().replace("0x", "#")}">{v}</font>',
                              ParagraphStyle("tv", fontName="Body-B", fontSize=24, leading=27, textColor=c))],
                   [P(l, "cell")]], colWidths=[cw - 8])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), LIGHT), ("LINEABOVE", (0, 0), (-1, 0), 2.5, c),
                               ("LEFTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, 0), 7),
                               ("BOTTOMPADDING", (0, -1), (-1, -1), 8)]))
        cells.append(t)
    rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
    g = Table(rows, colWidths=[cw] * cols)
    g.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 8), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return g


# ------------------------------------------------------------------ diagrams
def box(d, x, y, w, h, title, sub="", fill=NAVY, fg=colors.white, subc=None, fs=10):
    d.add(Rect(x, y, w, h, rx=5, ry=5, fillColor=fill, strokeColor=None))
    d.add(String(x + w / 2, y + h - 15, title, fontName="Body-B", fontSize=fs, fillColor=fg, textAnchor="middle"))
    for i, line in enumerate(sub.split("\n") if sub else []):
        d.add(String(x + w / 2, y + h - 28 - i * 11, line, fontName="Body", fontSize=8.4, fillColor=subc or fg, textAnchor="middle"))


def arrow(d, x1, y1, x2, y2, c=MUTED):
    d.add(Line(x1, y1, x2, y2, strokeColor=c, strokeWidth=1.3))
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    s = 5
    d.add(Polygon([x2, y2, x2 - s * math.cos(a - 0.45), y2 - s * math.sin(a - 0.45),
                   x2 - s * math.cos(a + 0.45), y2 - s * math.sin(a + 0.45)], fillColor=c, strokeColor=None))


def architecture():
    w = W - LM - RM
    d = Drawing(w, 330)
    # layer 1: users
    box(d, 0, 286, w, 40, "Analysts, administrators and viewers in a web browser",
        "one page web app · light / dark theme · nothing loaded from the internet", fill=GREEN)
    arrow(d, w / 2, 286, w / 2, 268)
    # layer 2: web server
    box(d, 0, 222, w, 46, "Portal web server (pure Python standard library)",
        "sign-in & sessions · HTTPS optional · CSP · privilege check on every request · audit log · download policy")
    arrow(d, w / 2, 222, w / 2, 204)
    # layer 3: modules
    names = [("Log Analysis", "parsers · engine\npipeline"), ("Threat Hunting", "event store\nhunt packs · Sigma"),
             ("Forensics", "EVTX reader\nattack map"), ("Case Builder", "evidence · OCR\ne-mail forensics"),
             ("Libraries", "Case & Knowledge\nfull-text index"), ("Vuln. Assessment", "VA / VAPT\nconfig audit")]
    bw = (w - 5 * 6) / 6
    for i, (n, s) in enumerate(names):
        box(d, i * (bw + 6), 150, bw, 54, n, s, fill=colors.HexColor("#1F5C99"), fs=9.4)
    arrow(d, w / 2, 150, w / 2, 132)
    # layer 4: storage + AI
    sw = w * 0.58
    box(d, 0, 80, sw, 52, "Local storage on the server (data\\)",
        "SQLite event store · analyses with original logs (SHA-256) · cases · builds\ncollections · assessments · users · audit log", fill=LIGHT, fg=NAVY, subc=INK)
    box(d, sw + 10, 80, w - sw - 10, 52, "Local AI (optional)",
        "Ollama / LM Studio on this machine or LAN\nreceives a 1-2 KB case summary only", fill=ORANGE, fg=DEEP, subc=DEEP)
    # layer 5: outside
    box(d, 0, 10, w, 50, "Outside the server (only what you allow)",
        "Imported log exports and evidence (upload) · threat-intel reputation of public indicators (opt-in keys)\n"
        "the website you assess in Vulnerability Assessment · nothing else", fill=colors.white, fg=NAVY, subc=MUTED)
    d.add(Rect(0, 10, w, 50, rx=5, ry=5, fillColor=None, strokeColor=RULE, strokeWidth=1, strokeDashArray=[3, 3]))
    arrow(d, w / 2, 60, w / 2, 78)
    return d


def pipeline():
    w = W - LM - RM
    steps = [("1 Import", "upload / drop\nany log"), ("2 Detect format", "18 log families\nfield mapping"),
             ("3 Normalise", "time zone · fields\nfile:line evidence"), ("4 Detect", "91 rules · UEBA\nstats · intel"),
             ("5 Trust context", "your networks\nnever malicious"), ("6 Correlate", "incidents · kill\nchain · risk"),
             ("7 Respond", "alerts · cases\nSOAR · blocks"), ("8 Report", "GUI · PDF\noptional AI review")]
    d = Drawing(w, 150)
    per = 4
    bw = (w - (per - 1) * 14) / per
    for i, (t, s) in enumerate(steps):
        row, col = divmod(i, per)
        x = col * (bw + 14)
        y = 82 - row * 76
        box(d, x, y, bw, 58, t, s, fill=NAVY if i not in (4,) else GREEN, fs=10.5)
        if col < per - 1:
            arrow(d, x + bw + 1, y + 29, x + bw + 13, y + 29, ORANGE)
    arrow(d, w - bw / 2, 82, w - bw / 2, 82 - 16, ORANGE)
    d.add(Line(w - bw / 2, 66, bw / 2, 66, strokeColor=ORANGE, strokeWidth=1.3))
    arrow(d, bw / 2, 66, bw / 2, 60, ORANGE)
    return d


def loop_diagram():
    """Imported logs -> hunting store -> alerts -> cases -> reports, with learning."""
    w = W - LM - RM
    d = Drawing(w, 92)
    items = [("Imported logs", GREEN), ("Hunting store", NAVY), ("Auto-hunt & alerts", NAVY), ("Cases & playbook", NAVY),
             ("Reports", NAVY)]
    bw = (w - 4 * 16) / 5
    for i, (t, c) in enumerate(items):
        x = i * (bw + 16)
        box(d, x, 40, bw, 40, t, "", fill=c, fs=10)
        if i < 4:
            arrow(d, x + bw + 1, 60, x + bw + 15, 60, ORANGE)
    d.add(Line(w - bw / 2, 40, w - bw / 2, 16, strokeColor=GREEN, strokeWidth=1.2))
    d.add(Line(w - bw / 2, 16, bw / 2, 16, strokeColor=GREEN, strokeWidth=1.2))
    arrow(d, bw / 2, 16, bw / 2, 38, GREEN)
    d.add(String(w / 2, 4, "analyst verdicts, confirmed indicators and earlier sightings feed every new import (learning)",
                 fontName="Body-I", fontSize=8.6, fillColor=MUTED, textAnchor="middle"))
    return d


# ------------------------------------------------------------------ page decoration
def cover_page(c, doc):
    c.saveState()
    c.setFillColor(DEEP)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(NAVY)
    c.circle(W - 30 * mm, H - 40 * mm, 95 * mm, stroke=0, fill=1)
    c.setFillColor(colors.HexColor("#163F6D"))
    c.circle(25 * mm, 40 * mm, 60 * mm, stroke=0, fill=1)
    lw = 46 * mm
    c.drawImage(LOGO, LM, H - 70 * mm, width=lw * 0.78, height=lw, mask="auto", preserveAspectRatio=True)
    c.setFillColor(ORANGE)
    c.setFont("Body-B", 11)
    c.drawString(LM, H - 92 * mm, "TECH GUARDIANS · PRODUCT GUIDE")
    c.setFillColor(colors.white)
    c.setFont("Body-B", 40)
    c.drawString(LM, H - 110 * mm, "AI Guardians SOC")
    c.setFont("Body", 22)
    c.setFillColor(colors.HexColor("#CFE0FF"))
    c.drawString(LM, H - 124 * mm, "Features and how it works")
    c.setFont("Body", 12.5)
    c.setFillColor(colors.HexColor("#B9C7DB"))
    y = H - 142 * mm
    for line in ["An offline AI security-operations portal for imported logs:",
                 "log analysis, threat hunting, forensics, case studies and",
                 "vulnerability assessment on your own server, with a local AI."]:
        c.drawString(LM, y, line)
        y -= 6.5 * mm
    # numbers
    y = 78 * mm
    nums = [("91", "detection rules"), ("66", "ATT&CK hunt packs"), ("18", "log families"), ("19", "portal tabs")]
    bw = (W - LM - RM) / 4
    for i, (v, l) in enumerate(nums):
        x = LM + i * bw
        c.setFillColor(ORANGE if i == 0 else colors.white)
        c.setFont("Body-B", 30)
        c.drawString(x, y, v)
        c.setFillColor(colors.HexColor("#B9C7DB"))
        c.setFont("Body", 11)
        c.drawString(x, y - 6 * mm, l)
    c.setStrokeColor(colors.HexColor("#2B4E7A"))
    c.line(LM, 50 * mm, W - RM, 50 * mm)
    c.setFillColor(colors.white)
    c.setFont("Body-B", 12)
    c.drawString(LM, 40 * mm, CREDIT)
    c.setFillColor(colors.HexColor("#B9C7DB"))
    c.setFont("Body", 10.5)
    c.drawString(LM, 33 * mm, "techguardians.in  ·  Version December 2026")
    c.restoreState()


def normal_page(c, doc):
    c.saveState()
    c.setFillColor(NAVY)
    c.rect(0, H - 13 * mm, W, 13 * mm, stroke=0, fill=1)
    c.drawImage(LOGO, LM, H - 11.2 * mm, width=7 * mm, height=9.4 * mm, mask="auto", preserveAspectRatio=True)
    c.setFillColor(colors.white)
    c.setFont("Body-B", 10.5)
    c.drawString(LM + 10 * mm, H - 8.4 * mm, "AI Guardians SOC")
    c.setFont("Body", 9.5)
    c.setFillColor(colors.HexColor("#CFE0FF"))
    c.drawRightString(W - RM, H - 8.4 * mm, "Features and how it works")
    c.setStrokeColor(RULE)
    c.line(LM, 13 * mm, W - RM, 13 * mm)
    c.setFillColor(MUTED)
    c.setFont("Body", 8.6)
    c.drawString(LM, 8.5 * mm, CREDIT)
    c.drawRightString(W - RM, 8.5 * mm, f"Page {doc.page}")
    c.restoreState()


# ------------------------------------------------------------------ content
def story():
    s = [NextPageTemplate("normal"), PageBreak()]
    CW = W - LM - RM

    # contents
    s += [P("CONTENTS", "kick"), P("What is in this guide", "h1"), Spacer(1, 6)]
    toc = [("1", "AI Guardians SOC at a glance", "what it is, the design principles, the numbers"),
           ("2", "How it works, fundamentally", "architecture, the life of a log file, the SOC loop"),
           ("3", "The detection engine", "rules, behaviour, UEBA, correlation, trust, learning"),
           ("4", "Where the AI fits", "local model, grounded answers, works without it"),
           ("5", "Features, tab by tab", "all 19 tabs: what each does and how"),
           ("6", "Reports the portal produces", "PDF, case study, digest, evidence and VA reports"),
           ("7", "Security, privacy and control", "offline mode, users and privileges, downloads, audit"),
           ("8", "Deployment", "requirements, install, LAN use, updates")]
    s.append(table([["#", "Section", "Covers"]] + [list(r) for r in toc], [12 * mm, 70 * mm, CW - 82 * mm]))
    s += [Spacer(1, 14), note("<b>Golden rules of the portal.</b> Everything is analysed from <b>imported logs and evidence</b> "
                             "(no agents, no live tapping by default). Your <b>trusted networks are never shown as suspicious or "
                             "malicious</b>. The portal runs <b>offline</b>: the AI runs on your own machine, and only what you allow "
                             "(threat-intel look-ups, the site you assess) ever leaves the server.")]
    s.append(PageBreak())

    # 1 glance
    s += section("1", "Overview", "AI Guardians SOC at a glance",
                 "AI Guardians SOC is a complete security-operations portal that runs on one server in your own network. "
                 "You import log exports and evidence; it detects attacks, correlates them into incidents, hunts across your "
                 "whole history, reconstructs what happened on a compromised computer, writes the case study and the forensic "
                 "report, and assesses your websites and devices for vulnerabilities. A local AI model helps the analyst, "
                 "but every result is produced first by an explainable rules engine.")
    s.append(tiles([("91", "detection rules (49 signature + 42 behaviour), mapped to MITRE ATT&amp;CK", RED),
                    ("66", "ATT&amp;CK hunt packs, plus Sigma rules and your saved hunts", NAVY),
                    ("18", "log families read natively, including Windows .evtx", GREEN),
                    ("19", "portal tabs from the SOC dashboard to vulnerability assessment", ORANGE),
                    ("15", "sections in the branded A4 incident PDF report", NAVY),
                    ("0", "cloud services needed: Python standard library + optional reportlab", GREEN)]))
    s.append(P("Design principles", "h2"))
    s += bullets(["<b>Imported logs first.</b> Upload SIEM exports, .evtx files, firewall / VPN / proxy / DNS / EDR / cloud logs, "
                  "collector zips and case documents. Nothing has to be installed on the systems being investigated.",
                  "<b>Explainable before intelligent.</b> Every finding names its rule, its ATT&amp;CK technique, its evidence "
                  "(<i>file:line</i>) and its false-positive guidance. The AI adds narrative and answers, never hidden findings.",
                  "<b>Trusted is always green.</b> Your networks, ISP addresses and assets are context: their activity is still "
                  "reported, but they are never labelled malicious, never listed as IoCs and never suggested for blocking.",
                  "<b>Offline by default.</b> The user interface and reports load nothing from the internet; the AI must run on "
                  "this machine or your LAN. Online look-ups are explicit, opt-in exceptions.",
                  "<b>Evidence you can defend.</b> Original files are kept with SHA-256 hashes, case findings carry evidence tags "
                  "(Direct, Supporting, Inference, Not established) and every action is in the audit log.",
                  "<b>One portal, one brand.</b> Your organisation name, logo, colours and classification appear on every page and "
                  "every report."])
    s.append(PageBreak())

    # 2 how it works
    s += section("2", "Fundamentals", "How it works, fundamentally",
                 "The portal is a single Python program with a built-in web server. The browser shows the interface; the server "
                 "does all the work and keeps all the data. There is no database server, no container and no cloud account to set up.")
    s.append(architecture())
    s.append(P("Figure 1. Architecture: five layers, all on your server except what you explicitly allow.", "cap"))
    s.append(table([["Layer", "What it does"],
                    ["Browser", "A single-page web app. It never talks to the internet; it only calls the portal's own API."],
                    ["Web server", "Signs users in, checks the user's privilege on every request, applies the download policy, "
                                   "sets a strict Content-Security-Policy and writes the audit log."],
                    ["Modules", "One module per area (analysis, hunting, forensics, case builder, libraries, vulnerability "
                                "assessment, users, branding). Long jobs run in the background with live progress."],
                    ["Storage", "Plain files and SQLite under <i>data\\</i>: easy to back up, move by USB, or delete."],
                    ["Local AI", "Ollama, LM Studio or any OpenAI-compatible server on this machine or the LAN. Optional."]],
                   [30 * mm, CW - 30 * mm]))
    s.append(PageBreak())
    s.append(P("The life of a log file", "h2"))
    s.append(P("When you upload a file in Log Analysis (or import it into Threat Hunting), it passes through the same eight "
               "steps. Steps 1 to 7 need no AI and take seconds: the engine reads about 30,000 lines per second."))
    s.append(pipeline())
    s.append(P("Figure 2. The analysis pipeline.", "cap"))
    s.append(table([["Step", "What happens"],
                    ["1 Import", "Files are streamed to disk (many at once, .gz and .zip included); duplicates are skipped by hash, "
                                 "and duplicate events are skipped at event level."],
                    ["2 Detect format", "The source is recognised automatically: Windows events, syslog, CEF / LEEF, firewall, VPN, "
                                        "IDS (Suricata, Zeek), proxy, DNS, EDR, web / WAF, cloud (AWS, Azure / Entra, M365, GCP), "
                                        "Kubernetes, mail, DHCP, NetFlow and more. A field mapping can be adjusted."],
                    ["3 Normalise", "Timestamps are converted to one time zone, fields get common names (user, source IP, host, "
                                    "action) and each event keeps its evidence reference to the original file and line."],
                    ["4 Detect", "Signature rules, behaviour rules, UEBA baselines, statistics and the local IoC feed run over "
                                 "the events (section 3)."],
                    ["5 Trust context", "Trusted Networks and assets are applied: findings stay, but trusted addresses are shown green."],
                    ["6 Correlate", "Events are linked by actor across sources into incidents, ordered on the ATT&amp;CK kill chain, "
                                    "with an attack path, a step-by-step attack flow and the action each device took (allowed, "
                                    "blocked, served, executed). Each incident gets a risk score and confidence."],
                    ["7 Respond", "Alerts go to the Alert Queue; a SOAR checklist, firewall block commands, Sigma / Splunk / "
                                  "Sentinel queries and SOC tool recommendations are generated (recommendations only)."],
                    ["8 Report", "The result is shown in the GUI, stored in History with the original logs, and can be exported as "
                                 "a branded PDF. The AI review is a separate button."]],
                   [30 * mm, CW - 30 * mm]))
    s.append(Spacer(1, 8))
    s.append(P("The SOC loop", "h2"))
    s.append(P("Every import also feeds the hunting store. Hunt packs run automatically on new data, matches become alerts, "
               "alerts are grouped into cases with a checklist, and cases end in reports. What the analyst decides flows back in."))
    s.append(loop_diagram())
    s.append(P("Figure 3. Imported logs to reports, with learning.", "cap"))
    s.append(PageBreak())

    # 3 detection
    s += section("3", "Detection", "The detection engine",
                 "Detection is layered so that each layer catches what the one before cannot, and every result can be explained.")
    s.append(table([["Layer", "How it works", "Examples"],
                    ["Signature rules (49)", "Regular-expression rules on single log lines, each with severity and ATT&amp;CK technique.",
                     "SQL injection, Log4Shell, reverse shells, mimikatz, web shells, encoded PowerShell"],
                    ["Behaviour rules (42)", "Rules over many events: counts, sequences, time windows and combinations.",
                     "password spray, brute force then success, Kerberoasting, DCSync, log clearing, beaconing"],
                    ["UEBA", "Per-account baselines of hours, sources, hosts, privileges and peers; deviations are scored, "
                             "and thin history is flagged rather than guessed.", "first-time admin logon, new country, odd hour"],
                    ["Statistics", "Rare values, spikes and long tails across the import.", "rare process, rare destination"],
                    ["Threat intelligence", "The local IoC feed (your confirmed indicators and earlier sightings) is matched on "
                                            "every import; online reputation (OTX, AbuseIPDB, VirusTotal, abuse.ch, PhishTank) "
                                            "is opt-in and sends only public indicators.", "known C2 IP, phishing URL"],
                    ["Hunting (66 packs)", "ATT&amp;CK hunt packs, Sigma rules and saved hunts run over the whole history, "
                                           "on a schedule and on every import.", "T1102 web-service C2, T1053 masqueraded tasks"],
                    ["EVTX forensics", "A native .evtx reader rebuilds the Windows domain-compromise chain and maps it to a "
                                       "12-phase response playbook.", "spray, AS-REP, pass-the-hash, NTDS dump"]],
                   [34 * mm, 82 * mm, CW - 116 * mm]))
    s.append(P("Correlation and risk", "h2"))
    s += bullets(["Findings that share an actor (user, IP, host) are linked across sources into one incident.",
                  "Incidents are ordered on the ATT&amp;CK kill chain (Initial Access → Execution → Persistence → … → Impact) "
                  "and get a risk score from 0 to 100 with a confidence level.",
                  "The attack map shows every tactic as seen (red, numbered) or not seen (grey). Tactics with no record are "
                  "reported as <b>Not established</b>: absence of a record is not proof."])
    s.append(P("Learning from your data", "h2"))
    s += bullets(["Analyst verdicts (true / false positive) adjust later findings; nothing is ever hidden.",
                  "Confirmed and reputation-malicious indicators join a local IoC feed that is matched in every later import "
                  "and retro-hunt.", "Earlier sightings of the same indicator are shown with the new finding."])
    s.append(PageBreak())

    # 4 AI
    s += section("4", "Artificial intelligence", "Where the AI fits",
                 "The AI is an assistant to the analyst, not the detector. The portal works fully without it; with it, the "
                 "analyst gets narrative, answers and drafting in seconds, on the same machine.")
    s.append(table([["Question", "Answer"],
                    ["Which AI?", "Any open-source model through Ollama, LM Studio, llama.cpp, KoboldCpp, Jan or vLLM "
                                  "(Qwen, Llama, Dolphin, Mistral, Phi…). It runs on this machine or your LAN."],
                    ["What does it see?", "A compact case file of 1-2 KB built by the engine (findings, incidents, evidence IDs), "
                                          "plus passages from the Knowledge Library. Never your whole log set."],
                    ["How are answers kept honest?", "Answers must cite their source passages [1], [2]… Case answers carry the "
                                                     "evidence tag. The investigation agent checks its answers against the facts."],
                    ["Where is it used?", "AI review of an analysis, the AI Analyst chat, AI hunter, Case Builder narrative, "
                                          "Report Digest, Ask this case and the key questions in the Reports hub."],
                    ["Without the AI?", "Every one of those places falls back to the local engine: response plan, IoCs, block "
                                        "commands, best-matching passages and rule-based case studies."],
                    ["Speed", "The model stays loaded in RAM, repeated questions come from a cache, and the AI runs only when "
                              "you press its button. CPU-only machines work; an NVIDIA GPU is faster."]],
                   [40 * mm, CW - 40 * mm]))
    s.append(Spacer(1, 10))
    s.append(note("<b>Knowledge Library grounding.</b> Your department policy, CERT-In advisories, playbooks, every Case Library "
                  "report, case study, digest and stored analysis are indexed on the server. The AI Analyst answers from them, and "
                  "policy and CERT-In documents are always checked, so recommendations follow your own rules.", ORANGE))
    s.append(PageBreak())

    # 5 features
    s += section("5", "Features", "Features, tab by tab",
                 "The sidebar groups the 19 tabs by job. For each tab: what it does, and how it does it.")

    groups = [
        ("SOC: watch and triage", [
            ["SOC Dashboard", "Open alerts, critical / high, new today, MTTA, MTTR, open cases, events stored, systems up; "
                              "recommended actions now (SOAR, EDR, firewall, identity).",
             "Reads the alert queue, cases, hunting store and systems monitor; refreshes every 30 s."],
            ["Alert Queue &amp; Cases", "Alerts from analyses, hunt packs, Sigma, saved hunts, IoC matches and EVTX cases. "
                                        "Triage (new, in progress, true / false positive, closed), bulk actions, cases with owner and checklist.",
             "Every import is auto-hunted; matches are de-duplicated into alerts; cases carry the SOAR playbook."],
            ["Systems Monitor", "Up / down status of your servers, firewalls, switches and workstations by category; "
                                "discover machines in Trusted Networks; open RDP (mstsc) or SSH in the browser.",
             "Periodic reachability checks from the server; remote access needs the remote privilege."]]),
        ("Investigate: analyse and explain", [
            ["Log Analysis", "Upload or paste any log. Findings, correlated incidents, attack flow with the action each device "
                             "took, UEBA, IoCs, response plan, block commands, reputation card, hunt advisor and PDF report.",
             "The eight-step pipeline (section 2) runs in the background with live progress; AI review is a separate button."],
            ["AI Analyst", "Chat with the analyst AI: incidents, hardening, Sigma / Splunk rules, attacker intent; modes such "
                           "as SOC triage and VAPT / red team.", "Local model, grounded in the Knowledge Library with citations."],
            ["Reports", "Reports hub of everything the portal holds, compromised systems inventory, one-click key questions, "
                        "AI answers to all questions, Report Digest, PDF export.",
             "Collects case studies, Case Library reports, EVTX cases, collections, digests and analyses into one list."],
            ["Live analysis", "Separate window for logs your SIEM forwards (HTTP webhook with token, or syslog). Off by default.",
             "Rolling window analysed continuously, live alerts and snapshots to History."],
            ["Threat Hunting", "Hunt query language over your whole history, 66 ATT&amp;CK hunt packs, saved and scheduled hunts, "
                               "retro-hunt of new IoCs against old logs, Sigma, ATT&amp;CK coverage, AI hunter, EVTX forensics, hunting report.",
             "Events from every import are indexed in the SQLite hunting store; the AI hunter is read-only."],
            ["Forensics", "One tab per attack type with device actions, recommendations, ordered forensic steps and read-only "
                          "collection commands; the attack diagram and the ATT&amp;CK attack map picture.",
             "Built from any investigation: log analysis, EVTX case, Case Builder case or endpoint collection."],
            ["Endpoint Activity", "Import TG-Collect collections: installed, downloaded, uninstalled, programs run, USB, network, "
                                  "browser history, traffic route, domain contact; the Collected Evidence Report.",
             "The read-only collector (PowerShell, EXE or MSI) runs on the suspected PC; its zip is imported, hashed and indexed."],
            ["Case Library", "Import CERT-In, incident and cyber-crime reports (PDF, HTML, DOCX, scanned PDF, images).",
             "Extracts crime type, threat actor, malware, ATT&amp;CK techniques, weaknesses, indicators and timeline; OCR for scans."],
            ["Knowledge Library", "Your policies, CERT-In advisories, playbooks and knowledge packs.",
             "Full-text index of documents, cases, digests, analyses and imported events; the AI answers from it."],
            ["Case Builder", "Upload the evidence of a compromised system or an e-mail incident (phishing, spoofing, BEC; .eml, "
                             ".msg, .mbox) and get the case study and forensic report.",
             "Background build: parses every file, OCR, e-mail header and authentication analysis, reputation, evidence "
                             "tags, handbook-format case study; recorded in the case register."]]),
        ("Assess: find weaknesses before attackers", [
            ["Vulnerability Assessment", "Web / network scan in VA (safe) or VAPT mode, live progress, report with risk, score, "
                                         "A-F grade, OWASP Top 10 coverage and findings, branded PDF / JSON; offline device Config "
                                         "Audit; Kit Readiness; list of assessments.",
             "Built-in checks (headers, TLS, CORS, content, exposure, WAF, DNS / e-mail, ports) plus installed Kali tools; "
             "VAPT adds a crawler and safe injection probes. Needs authorisation and the vapt privilege."]]),
        ("Records and configuration", [
            ["History", "Every analysis with its original logs: open, re-analyse with current rules, download, delete.",
             "Stored with SHA-256; retention by age or size."],
            ["Trusted Networks", "Your LAN ranges, ISP addresses, servers and DCs, with import / export and change history.",
             "Applied to every analysis as context; trusted is never malicious."],
            ["Users &amp; access", "Users, roles (administrator, analyst, viewer), extra privileges and the download policy.",
             "Checked by the server on every request; changes sign the user out at once."],
            ["Branding", "Application and organisation name, logo, colours, report title, classification, footer.",
             "Applied to the UI and to every PDF, case study, digest and VA report."],
            ["Settings", "AI provider and model, offline mode, reputation keys, history retention, VA public targets.",
             "Saved in config.json on the server; administrators only."]]),
    ]
    for gname, rows in groups:
        s.append(CondPageBreak(60 * mm))
        s.append(P(gname, "h2"))
        s.append(table([["Tab", "What it does", "How it works"]] + rows, [33 * mm, 77 * mm, CW - 110 * mm]))
    s.append(PageBreak())

    # screenshots
    s += [P("5 · FEATURES", "kick"), P("The portal in pictures", "h1"),
          P("Screenshots from a demonstration installation with sample data.", "lead")]
    s.append(shot("dashboard", "SOC Dashboard: open alerts, response times, cases, stored events and recommended actions."))
    s.append(shot("analyze", "Log Analysis: correlated incident with ATT&amp;CK stages, attack path and the action each device took."))
    s.append(PageBreak())
    s.append(shot("hunt", "Threat Hunting: hunt query over the stored history, with packs, saved hunts, retro-hunt, Sigma and the AI hunter."))
    s.append(shot("attackmap", "Attack map: the ATT&amp;CK kill chain of an investigation; grey tactics are Not established."))
    s.append(PageBreak())
    s.append(shot("builder", "Case Builder: evidence of a compromised system or an e-mail incident becomes a case study and forensic report."))
    s.append(shot("activity", "Endpoint Activity: an imported TG-Collect collection and its Collected Evidence Report."))
    s.append(PageBreak())
    s.append(shot("va_scan", "Vulnerability Assessment: new VA / VAPT assessment with authorisation and the detected tools.", 150 * mm))
    s.append(shot("va_report", "Vulnerability Assessment: report with risk rating, grade, severity counts, OWASP coverage and findings.", 150 * mm))
    s.append(PageBreak())

    # 6 reports
    s += section("6", "Outputs", "Reports the portal produces",
                 "Every report carries your branding and classification. Administrators may always download generated reports; "
                 "other users view them in the portal unless downloads are allowed.")
    s.append(table([["Report", "From", "Contents"],
                    ["Incident analysis report (PDF / Markdown)", "Log Analysis", "15 sections: summary, finding cards, timeline, "
                     "UEBA, trust context, ATT&amp;CK, threat intel, risk, false positives, remediation, evidence appendix, limitations"],
                    ["Hunting report (HTML / MD / PDF)", "Threat Hunting", "hunts run, matches, coverage, indicators and next steps"],
                    ["Forensic report and case study", "Case Builder", "handbook format: case at a glance, key questions, timeline, "
                     "attack flow, ATT&amp;CK with Not established rows, domain proof, indicators, lessons; evidence tags"],
                    ["E-mail forensic report", "Case Builder", "headers, hops, SPF / DKIM / DMARC, links, attachments, verdict"],
                    ["Collected Evidence Report", "Endpoint Activity", "findings in priority order (P1 act now, P2 investigate, "
                     "P3 record), key questions, evidence and chain of custody"],
                    ["EVTX case report", "Threat Hunting / Forensics", "domain-compromise chain and the 12-phase playbook"],
                    ["Report Digest (.docx)", "Reports", "any report reduced to a conclusion, a short report and a handy report"],
                    ["Attack map picture (PNG)", "Forensics", "kill-chain picture with your logo"],
                    ["Vulnerability assessment report (PDF / JSON)", "Vulnerability Assessment", "cover, document control, executive "
                     "summary, scope and methodology, findings with CWE / CVSS / remediation, roadmap, compliance mapping, PT "
                     "recommendations, appendix"]],
                   [48 * mm, 34 * mm, CW - 82 * mm]))
    s.append(PageBreak())

    # 7 security
    s += section("7", "Control", "Security, privacy and control",
                 "The portal handles sensitive case data, so control is built in at the server, not only in the interface.")
    s.append(P("Offline mode (on by default)", "h2"))
    s += bullets(["The interface and every report load nothing from the internet: fonts, logos and scripts are built in.",
                  "The AI server must be on this machine or the LAN; a public AI address is refused.",
                  "Exception 1, opt-in: threat-intel reputation of public indicators only. Private and trusted addresses are never sent.",
                  "Exception 2: Vulnerability Assessment connects only to the target you enter. Administrators can restrict it "
                  "to LAN targets. Device config audits are fully offline.",
                  "Set reputation and public VA targets off for a fully air-gapped portal."])
    s.append(P("Users, roles and privileges", "h2"))
    s.append(table([["Privilege", "Allows", "Administrator", "Analyst", "Viewer"],
                    ["view", "dashboards, alerts, cases, reports, libraries", "yes", "yes", "yes"],
                    ["analyse", "upload and analyse, hunts, cases, ask the AI", "yes", "yes", "-"],
                    ["library", "add and remove Knowledge Library documents", "yes", "yes", "-"],
                    ["monitor", "manage Systems Monitor, network discovery", "yes", "yes", "-"],
                    ["remote", "open RDP / SSH to monitored machines", "yes", "yes", "-"],
                    ["vapt", "vulnerability assessments and config audits", "yes", "yes", "-"],
                    ["download", "download files, when allowed in Settings", "yes", "on request", "-"],
                    ["evidence", "open original Case Builder evidence", "yes", "never", "never"],
                    ["admin", "users, branding, settings, knowledge packs", "yes", "never", "never"]],
                   [22 * mm, 70 * mm, 26 * mm, 26 * mm, CW - 144 * mm]))
    s.append(P("Other safeguards", "h2"))
    s += bullets(["<b>Downloads off by default</b>: reports are read in the portal; administrators may download generated reports.",
                  "<b>Audit log</b> of sign-ins, uploads, analyses, downloads, scans, user and setting changes.",
                  "<b>Hardened web server</b>: strict Content-Security-Policy with per-page nonce, no framing, DNS-rebinding "
                  "protection, upload limits, salted PBKDF2 passwords, sessions that end when a role or password changes.",
                  "<b>HTTPS</b> with your certificate, and a documented firewall rule set (no any / any).",
                  "<b>Your data stays yours</b>: everything is under <i>data\\</i> and <i>config\\</i> on the server, never in Git."])
    s.append(PageBreak())

    # 8 deployment
    s += section("8", "Deployment", "Deployment",
                 "One server, about 30 minutes, most of it the one-time AI model download.")
    s.append(table([["", "Minimum", "Recommended"],
                    ["Operating system", "Windows 10 / 11 64-bit, or Ubuntu 22.04+", "Windows 11 or Ubuntu 24.04 (Kali for the full VAPT kit)"],
                    ["Memory", "8 GB (portal + 3B model)", "16 GB or more (7B / 8B model)"],
                    ["Disk", "20 GB free", "50 GB+ for logs, cases and models"],
                    ["GPU", "not needed", "NVIDIA with 6 GB+ VRAM"],
                    ["Internet", "only during installation", "then offline"]],
                   [34 * mm, 62 * mm, CW - 96 * mm]))
    s.append(P("Install in five steps", "h2"))
    s += bullets(["<b>Python 3.12</b> (tick <i>Add to PATH</i>) and Git.",
                  "<b>Get the portal</b>: <i>git clone</i> the repository and install the optional libraries "
                  "(<i>pip install reportlab pillow pypdf pyyaml</i>).",
                  "<b>Local AI</b>: install Ollama and pull a model (for example <i>dolphin3</i> or <i>qwen2.5:3b</i>).",
                  "<b>Optional tools</b>: Tesseract OCR (English and Hindi) for scans; Nmap, or the full VAPT kit on Ubuntu / Kali "
                  "(<i>vapt/install-vapt-kit.sh</i>).",
                  "<b>Start</b> with <i>start.bat</i> (Windows) or <i>./start.sh</i> (Linux), open http://127.0.0.1:8787, create the "
                  "administrator, set Branding and Trusted Networks."])
    s.append(P("Using it across the LAN", "h2"))
    s += bullets(["Set <i>host</i> to 0.0.0.0 in config.json and allow TCP 8787 from your LAN range only.",
                  "Every analyst signs in with their own account; the AI stays on 127.0.0.1 behind the portal.",
                  "Updates: <i>git pull</i>, restart, Ctrl+F5. Data and settings are not touched."])
    s.append(Spacer(1, 6))
    s.append(note("Full step-by-step guide: <b>docs/INSTALL-NEW-MACHINE.md</b>. Vulnerability Assessment guide: "
                  "<b>docs/VULNERABILITY-ASSESSMENT.md</b>. Detection lists: <b>docs/DETECTION-CONTENT.md</b>."))
    s.append(Spacer(1, 22))
    end = Table([[P('<font color="#FFFFFF" size="15"><b>AI Guardians SOC</b></font><br/>'
                    '<font color="#CFE0FF">Offline AI security operations for imported logs: analyse, hunt, investigate, '
                    'assess and report, on your own server.</font><br/><br/>'
                    f'<font color="#F59E1E"><b>{CREDIT}</b></font><br/><font color="#B9C7DB">techguardians.in</font>', "note")]],
                colWidths=[CW])
    end.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), DEEP), ("LEFTPADDING", (0, 0), (-1, -1), 16),
                             ("RIGHTPADDING", (0, 0), (-1, -1), 16), ("TOPPADDING", (0, 0), (-1, -1), 14), ("BOTTOMPADDING", (0, 0), (-1, -1), 14)]))
    s.append(end)
    return s


def build():
    doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=LM, rightMargin=RM, topMargin=20 * mm, bottomMargin=18 * mm,
                          title="AI Guardians SOC - Features and how it works", author="RJ Nehra and the Tech Guardians team",
                          subject="Product guide", creator="AI Guardians SOC")
    fr = Frame(LM, 18 * mm, W - LM - RM, H - 38 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="cover", frames=[fr], onPage=cover_page),
                          PageTemplate(id="normal", frames=[fr], onPage=normal_page)])
    doc.build(story())
    print(OUT)


if __name__ == "__main__":
    build()
