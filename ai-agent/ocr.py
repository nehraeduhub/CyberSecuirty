"""Offline OCR for scanned PDFs, screenshots and photographed documents.

Uses the Tesseract OCR engine (https://github.com/tesseract-ocr/tesseract) through its command line, so nothing
leaves this machine and no Python package is needed:

    Linux    sudo ./scripts/install-tools.sh   (tesseract-ocr + eng + hin, poppler-utils, pypdf, reportlab)
    Windows  install Tesseract from the UB Mannheim build; it is found in C:\\Program Files\\Tesseract-OCR

Scanned PDF pages are rendered to images with pdftoppm (poppler-utils), or with pypdfium2 / PyMuPDF when one of
them is installed. Every call has a time limit, and the number of pages is capped.
"""
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

IMAGE_EXT = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".gif", ".webp", ".jfif", ".pnm", ".ppm")
MAX_PAGES = 300
PAGE_TIMEOUT = 180
DPI = 300

_WIN_PATHS = (r"C:\Program Files\Tesseract-OCR\tesseract.exe", r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe")


class OCRUnavailable(RuntimeError):
    pass


class OCRError(ValueError):
    """the input could not be read (damaged PDF or image)"""


def tesseract_path():
    p = shutil.which("tesseract")
    if p:
        return p
    for c in _WIN_PATHS:
        if os.path.exists(c):
            return c
    return None


def languages():
    exe = tesseract_path()
    if not exe:
        return []
    try:
        r = subprocess.run([exe, "--list-langs"], capture_output=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return []
    out = (r.stdout or r.stderr).decode("utf-8", "replace").splitlines()
    return [x.strip() for x in out[1:] if re.fullmatch(r"[A-Za-z_]+", x.strip())]


def lang_arg(cfg=None):
    """config 'ocr_languages': 'auto' (English, plus Hindi when installed) or e.g. 'eng+hin'."""
    want = str((cfg or {}).get("ocr_languages") or "auto").strip()
    have = set(languages())
    if want == "auto":
        langs = [x for x in ("eng", "hin") if x in have] or ["eng"]
    else:
        langs = [x for x in re.split(r"[+,\s]+", want) if x and (not have or x in have)] or ["eng"]
    return "+".join(langs)


def status(cfg=None):
    exe = tesseract_path()
    return {"available": bool(exe), "engine": "tesseract" if exe else None, "languages": languages() if exe else [],
            "using": lang_arg(cfg) if exe else None, "pdf_renderer": _renderer_name(),
            "install": None if exe else "Install OCR: sudo ./scripts/install-tools.sh (Linux: Tesseract + Hindi, "
                                        "poppler), or the UB Mannheim Tesseract build (Windows); then restart the portal"}


def _need():
    exe = tesseract_path()
    if not exe:
        raise OCRUnavailable("OCR is not installed: run 'sudo ./scripts/install-tools.sh' (Linux) or install the UB "
                             "Mannheim Tesseract build (Windows), restart the portal and try again")
    return exe


def image_file_to_text(path, cfg=None):
    exe = _need()
    try:
        r = subprocess.run([exe, str(path), "stdout", "-l", lang_arg(cfg), "--psm", "3"], capture_output=True,
                           timeout=PAGE_TIMEOUT)
    except subprocess.TimeoutExpired:
        return ""
    except OSError as e:
        raise OCRUnavailable(f"Tesseract could not run: {e}") from e
    return r.stdout.decode("utf-8", "replace")


def image_to_text(data, name="image.png", cfg=None):
    """bytes of an image -> text"""
    _need()
    suffix = Path(name).suffix.lower() if Path(name).suffix.lower() in IMAGE_EXT else ".png"
    with tempfile.TemporaryDirectory(prefix="tg-ocr-") as d:
        p = Path(d) / ("img" + suffix)
        p.write_bytes(data)
        return image_file_to_text(p, cfg)


def _has(mod):
    try:
        __import__(mod)
        return True
    except ImportError:
        return False


def _renderer_name():
    if shutil.which("pdftoppm"):
        return "pdftoppm"
    for mod in ("pypdfium2", "fitz"):
        try:
            __import__(mod)
            return mod
        except ImportError:
            continue
    return None


def _render_pages(data, out_dir, max_pages):
    """Render PDF pages to PNG files; returns their paths in page order."""
    out_dir = Path(out_dir)
    if shutil.which("pdftoppm"):
        src = out_dir / "in.pdf"
        src.write_bytes(data)
        try:
            subprocess.run(["pdftoppm", "-r", str(DPI), "-gray", "-png", "-l", str(max_pages), str(src),
                            str(out_dir / "pg")], capture_output=True, timeout=PAGE_TIMEOUT * 4)
        except subprocess.TimeoutExpired:
            pass
        pages = sorted(out_dir.glob("pg-*.png"), key=lambda p: int(re.findall(r"(\d+)", p.stem)[-1]))
        if pages:
            return pages
        if not (_has("pypdfium2") or _has("fitz")):
            raise OCRError("the PDF pages could not be rendered (damaged PDF?)")
    try:
        if _has("pypdfium2"):
            import pypdfium2 as pdfium
            doc = pdfium.PdfDocument(data)
            pages = []
            for i in range(min(len(doc), max_pages)):
                p = out_dir / f"pg-{i + 1}.png"
                doc[i].render(scale=DPI / 72, grayscale=True).to_pil().save(p)
                pages.append(p)
            return pages
        if _has("fitz"):
            import fitz
            doc = fitz.open(stream=data, filetype="pdf")
            pages = []
            for i, page in enumerate(doc):
                if i >= max_pages:
                    break
                p = out_dir / f"pg-{i + 1}.png"
                page.get_pixmap(dpi=DPI, colorspace=fitz.csGRAY).save(p)
                pages.append(p)
            return pages
    except Exception as e:  # noqa: BLE001 - renderer libraries raise their own types
        raise OCRError(f"the PDF pages could not be rendered ({str(e)[:120]})") from e
    raise OCRUnavailable("cannot render PDF pages for OCR: install poppler-utils (pdftoppm), or pip install pypdfium2")


def pdf_to_text(data, cfg=None, progress=None, max_pages=MAX_PAGES):
    """OCR every page of a (scanned) PDF. progress(done, total) is called after each page."""
    _need()
    with tempfile.TemporaryDirectory(prefix="tg-ocr-") as d:
        pages = _render_pages(data, d, max_pages)
        out = []
        for i, p in enumerate(pages):
            out.append(image_file_to_text(p, cfg))
            if progress:
                progress(i + 1, len(pages))
        return "\n\f\n".join(out)


def pdf_page_count(data):
    try:
        import pypdf
        import io
        return len(pypdf.PdfReader(io.BytesIO(data)).pages)
    except Exception:  # noqa: BLE001
        return max(1, len(re.findall(rb"/Type\s*/Page[^s]", data)))


def looks_scanned(text, pages):
    """Too little text for the number of pages: the PDF is (mostly) images."""
    words = len(re.findall(r"[A-Za-z\u0900-\u097F]{2,}", text or ""))
    return words < max(25, 40 * max(1, pages) * 0.5)
