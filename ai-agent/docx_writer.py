"""Minimal Word (.docx) writer, standard library only, with the portal branding.

A document is a list of blocks:
    ("title", text) ("subtitle", text) ("h1", text) ("h2", text) ("p", text) ("muted", text)
    ("bullets", [text, ...]) ("numbered", [text, ...]) ("callout", text, hex_colour)
    ("kv", [(label, value), ...]) ("table", [header, ...], [[cell, ...], ...]) ("pagebreak",)
Text may hold **bold** runs. The header carries the logo, organisation and classification; the footer carries the
footer text and the page number. Opens in Word, LibreOffice and Google Docs.
"""
import io
import re
import struct
import zipfile
from datetime import datetime, timezone
from xml.sax.saxutils import escape

W_NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')
_BAD = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


def _x(s):
    return escape(_BAD.sub("", str(s if s is not None else "")))


def _hex(c, default="123E6B"):
    c = str(c or "").lstrip("#")
    return c.upper() if re.fullmatch(r"[0-9A-Fa-f]{6}", c) else default


def image_size(data):
    """(width, height) of a PNG or JPEG, else None."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) > 24:
        return struct.unpack(">II", data[16:24])
    if data[:3] == b"\xff\xd8\xff":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            seg = struct.unpack(">H", data[i + 2:i + 4])[0]
            i += 2 + seg
    return None


def _runs(text, size=None, colour=None, bold=False, italic=False):
    out = []
    for k, part in enumerate(re.split(r"\*\*(.+?)\*\*", str(text or ""))):
        if not part:
            continue
        rpr = ""
        if bold or k % 2:
            rpr += "<w:b/>"
        if italic:
            rpr += "<w:i/>"
        if colour:
            rpr += f'<w:color w:val="{colour}"/>'
        if size:
            rpr += f'<w:sz w:val="{int(size * 2)}"/><w:szCs w:val="{int(size * 2)}"/>'
        lines = part.split("\n")
        for j, ln in enumerate(lines):
            br = "<w:br/>" if j else ""
            out.append(f'<w:r>{f"<w:rPr>{rpr}</w:rPr>" if rpr else ""}{br}<w:t xml:space="preserve">{_x(ln)}</w:t></w:r>')
    return "".join(out)


def _p(text, style=None, size=None, colour=None, bold=False, italic=False, align=None, shade=None, before=None,
       after=None, indent=None, keep=False):
    ppr = ""
    if style:
        ppr += f'<w:pStyle w:val="{style}"/>'
    if keep:
        ppr += "<w:keepNext/>"
    if shade:
        ppr += (f'<w:pBdr><w:left w:val="single" w:sz="24" w:space="8" w:color="{shade[1]}"/></w:pBdr>'
                f'<w:shd w:val="clear" w:color="auto" w:fill="{shade[0]}"/>')
    if before is not None or after is not None:
        ppr += f'<w:spacing w:before="{before or 0}" w:after="{after if after is not None else 120}"/>'
    if indent:
        ppr += f'<w:ind w:left="{indent[0]}" w:hanging="{indent[1]}"/>'
    if align:
        ppr += f'<w:jc w:val="{align}"/>'
    return f'<w:p>{f"<w:pPr>{ppr}</w:pPr>" if ppr else ""}{_runs(text, size, colour, bold, italic)}</w:p>'


def _cell(text, width, fill=None, bold=False, colour=None, size=10):
    tcpr = f'<w:tcW w:w="{width}" w:type="dxa"/>'
    if fill:
        tcpr += f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>'
    paras = "".join(_p(ln, size=size, bold=bold, colour=colour, after=40) for ln in (str(text or "").split("\n") or [""]))
    return f"<w:tc><w:tcPr>{tcpr}</w:tcPr>{paras or _p('')}</w:tc>"


def _table(header, rows, widths, theme):
    total = sum(widths)
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    border = theme["border"]
    tblpr = (f'<w:tblPr><w:tblW w:w="{total}" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblBorders>'
             + "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="{border}"/>'
                       for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
             + '</w:tblBorders><w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="100" w:type="dxa"/>'
               '<w:bottom w:w="60" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr>')
    out = [f"<w:tbl>{tblpr}<w:tblGrid>{grid}</w:tblGrid>"]
    if header:
        out.append('<w:tr><w:trPr><w:tblHeader/></w:trPr>' + "".join(
            _cell(h, widths[i], theme["primary"], True, "FFFFFF") for i, h in enumerate(header)) + "</w:tr>")
    for k, r in enumerate(rows):
        fill = theme["light"] if k % 2 else None
        cells = list(r) + [""] * (len(widths) - len(r))
        out.append("<w:tr><w:trPr><w:cantSplit/></w:trPr>" + "".join(
            _cell(c, widths[i], fill) for i, c in enumerate(cells[:len(widths)])) + "</w:tr>")
    out.append("</w:tbl>")
    return "".join(out) + _p("", after=60)


def _body(blocks, theme):
    out = []
    full = 9638  # A4 text width in twips (2 cm margins)
    for b in blocks:
        kind = b[0]
        if kind == "title":
            out.append(_p(b[1], "Title"))
        elif kind == "subtitle":
            out.append(_p(b[1], "Subtitle"))
        elif kind == "h1":
            out.append(_p(b[1], "Heading1", keep=True))
        elif kind == "h2":
            out.append(_p(b[1], "Heading2", keep=True))
        elif kind == "p":
            out.append(_p(b[1]))
        elif kind == "muted":
            out.append(_p(b[1], size=9, colour="5B6B7F", italic=True))
        elif kind in ("bullets", "numbered"):
            for i, t in enumerate(b[1]):
                mark = f"{i + 1}." if kind == "numbered" else "•"
                out.append(_p(f"{mark}\t{t}", indent=(360, 360), after=60))
        elif kind == "callout":
            colour = _hex(b[2] if len(b) > 2 else None, theme["accent"])
            out.append(_p(b[1], shade=(theme["light"], colour), before=60, after=160))
        elif kind == "kv":
            rows = [(f"**{k}**", v) for k, v in b[1] if v not in (None, "")]
            if rows:
                out.append(_table(None, rows, [2800, full - 2800], theme))
        elif kind == "table":
            header, rows = b[1], b[2]
            widths = b[3] if len(b) > 3 and b[3] else [full // max(1, len(header))] * len(header)
            out.append(_table(header, rows, widths, theme))
        elif kind == "pagebreak":
            out.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
    return "".join(out)


def _styles(theme):
    p, acc = theme["primary"], theme["accent"]
    font = '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri" w:eastAsia="Calibri"/>'
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles {W_NS}>
<w:docDefaults><w:rPrDefault><w:rPr>{font}<w:sz w:val="21"/><w:szCs w:val="21"/><w:color w:val="1F2937"/><w:lang w:val="en-IN"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:qFormat/>
<w:pPr><w:spacing w:after="60"/></w:pPr><w:rPr><w:b/><w:color w:val="{p}"/><w:sz w:val="44"/><w:szCs w:val="44"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/><w:basedOn w:val="Normal"/><w:qFormat/>
<w:pPr><w:pBdr><w:bottom w:val="single" w:sz="12" w:space="6" w:color="{theme['highlight']}"/></w:pBdr><w:spacing w:after="240"/></w:pPr>
<w:rPr><w:color w:val="5B6B7F"/><w:sz w:val="24"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="320" w:after="120"/><w:outlineLvl w:val="0"/></w:pPr>
<w:rPr><w:b/><w:color w:val="{p}"/><w:sz w:val="30"/><w:szCs w:val="30"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="200" w:after="80"/><w:outlineLvl w:val="1"/></w:pPr>
<w:rPr><w:b/><w:color w:val="{acc}"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Header"><w:name w:val="header"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="0"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Footer"><w:name w:val="footer"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="0"/></w:pPr><w:rPr><w:sz w:val="16"/><w:color w:val="5B6B7F"/></w:rPr></w:style>
</w:styles>"""


def _logo_run(logo, rid="rIdLogo", height_cm=1.3):
    w, h = logo["size"]
    cy = int(height_cm * 360000)
    cx = int(cy * w / max(1, h))
    return (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:docPr id="1" name="Logo"/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic><pic:nvPicPr><pic:cNvPr id="1" name="logo"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            f'</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')


def _header(theme, logo):
    p = theme["primary"]
    left = _logo_run(logo) if logo else ""
    org = (f'<w:r><w:tab/></w:r>' if logo else "") + _runs(theme["org"], 12, p, bold=True)
    sub = _runs(theme["subtitle"], 8, "5B6B7F")
    cls = _runs(theme["classification"], 8, theme["highlight"], bold=True)
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:hdr {W_NS}>'
            f'<w:p><w:pPr><w:pStyle w:val="Header"/><w:tabs><w:tab w:val="left" w:pos="1400"/><w:tab w:val="right" w:pos="9638"/></w:tabs></w:pPr>'
            f'{left}{org}<w:r><w:tab/></w:r>{cls}</w:p>'
            f'<w:p><w:pPr><w:pStyle w:val="Header"/><w:pBdr><w:bottom w:val="single" w:sz="12" w:space="4" w:color="{theme["highlight"]}"/></w:pBdr>'
            f'<w:tabs><w:tab w:val="left" w:pos="1400"/></w:tabs></w:pPr>{"<w:r><w:tab/></w:r>" if logo else ""}{sub}</w:p></w:hdr>')


def _footer(theme):
    fld = ('<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
           '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>')
    left = " · ".join(x for x in (theme["footer"], theme["classification"]) if x)
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {W_NS}>'
            f'<w:p><w:pPr><w:pStyle w:val="Footer"/><w:pBdr><w:top w:val="single" w:sz="4" w:space="4" w:color="{theme["border"]}"/></w:pBdr>'
            f'<w:tabs><w:tab w:val="right" w:pos="9638"/></w:tabs></w:pPr>{_runs(left, 8)}'
            f'<w:r><w:tab/></w:r>{_runs("Page ", 8)}{fld}</w:p></w:ftr>')


def theme_from_branding(b=None):
    """Colours and labels from the portal branding (falls back to the Tech Guardians defaults)."""
    try:
        import branding
        b = dict(branding.DEFAULTS, **(b or branding.load()))
    except Exception:  # noqa: BLE001
        b = b or {}
    return {"org": b.get("organisation_name") or "Tech Guardians",
            "subtitle": b.get("report_subtitle") or "Security Operations & Incident Response",
            "classification": (b.get("classification") or "CONFIDENTIAL").upper(),
            "footer": b.get("footer_text") or "", "app": b.get("application_name") or "CyberSec AI Agent",
            "analyst": b.get("analyst_name") or "", "notice": b.get("confidentiality_notice") or "",
            "primary": _hex(b.get("primary_colour"), "123E6B"), "accent": _hex(b.get("accent_colour"), "1E9E4F"),
            "highlight": _hex(b.get("highlight_colour"), "F59E1E"), "light": _hex(b.get("secondary_colour"), "EEF3F9"),
            "border": "C9D3DF", "logo": _logo(b)}


def _logo(b):
    data = None
    try:
        import branding
        data, _ = branding.logo_bytes(b)
    except Exception:  # noqa: BLE001
        data = None
    if not data:
        from pathlib import Path
        p = Path(__file__).resolve().parent / "static" / "brand-shield.png"
        data = p.read_bytes() if p.is_file() else None
    size = image_size(data) if data else None
    if not size:
        return None
    return {"data": data, "ext": "png" if data[:4] == b"\x89PNG" else "jpeg", "size": size}


def build(blocks, title="Report", theme=None, author=""):
    """-> bytes of a .docx file."""
    theme = theme or theme_from_branding()
    logo = theme.get("logo")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sect = ('<w:sectPr><w:headerReference w:type="default" r:id="rIdHdr"/><w:footerReference w:type="default" r:id="rIdFtr"/>'
            '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1531" w:right="1134" w:bottom="1134" w:left="1134" '
            'w:header="567" w:footer="510" w:gutter="0"/></w:sectPr>')
    doc = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {W_NS}><w:body>'
           f'{_body(blocks, theme)}{sect}</w:body></w:document>')
    ct_img = f'<Default Extension="{logo["ext"] if logo else "png"}" ContentType="image/{logo["ext"] if logo else "png"}"/>'
    files = {
        "[Content_Types].xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>' + ct_img +
            '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
            '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
            '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>'
            '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
            '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
            '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
            '</Types>'),
        "_rels/.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
            '</Relationships>'),
        "word/_rels/document.xml.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
            '<Relationship Id="rIdHdr" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>'
            '<Relationship Id="rIdFtr" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>'
            '</Relationships>'),
        "word/_rels/header1.xml.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            + (f'<Relationship Id="rIdLogo" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/logo.{logo["ext"]}"/>' if logo else "")
            + '</Relationships>'),
        "word/document.xml": doc,
        "word/styles.xml": _styles(theme),
        "word/header1.xml": _header(theme, logo),
        "word/footer1.xml": _footer(theme),
        "docProps/core.xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            f'<dc:title>{_x(title)}</dc:title><dc:creator>{_x(author or theme["org"])}</dc:creator>'
            f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>'
            f'<dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified></cp:coreProperties>'),
        "docProps/app.xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
            f'<Application>{_x(theme["app"])}</Application></Properties>'),
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in files.items():
            z.writestr(name, content)
        if logo:
            z.writestr(f"word/media/logo.{logo['ext']}", logo["data"])
    return buf.getvalue()
