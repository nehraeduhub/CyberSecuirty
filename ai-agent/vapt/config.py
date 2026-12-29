"""Branding and engine settings for the Vulnerability Assessment tab.

Names, colours and the classification come from the portal's own Branding page (config/branding.json), so the VA
report carries the same organisation name and colours as every other report. refresh() re-reads them before each
report is built.
"""
from __future__ import annotations

BRAND_NAME = "Tech Guardians"
BRAND_TAGLINE = "Vulnerability Assessment & Penetration Testing"
BRAND_SHORT = "Tech Guardians"
BRAND_WEBSITE = ""
BRAND_EMAIL = ""
APP_NAME = "AI Guardians SOC"

# Permanent authorship credit.
AUTHOR_MARK = "Designed & Developed by RJ Nehra and the Tech Guardians team"
AUTHOR_NAME = "RJ Nehra"
AUTHOR_TITLE = "Master in Cyber Security"

COLOR_PRIMARY = "#123E6B"
COLOR_ACCENT = "#1E9E4F"
COLOR_ACCENT2 = "#F59E1E"
COLOR_LIGHT = "#eef3f9"
COLOR_INK = "#16202e"

REPORT_CLASSIFICATION = "CONFIDENTIAL"
REPORT_TITLE = "Security Assessment Report"
REPORT_DOC_PREFIX = "TG-VA"
REPORT_STANDARDS = [
    "OWASP Testing Guide (WSTG) v4.2",
    "OWASP Top 10 (2021)",
    "OWASP API Security Top 10",
    "NIST SP 800-115",
    "PTES (Penetration Testing Execution Standard)",
    "CERT-In guidance for security auditing",
]
LOGO_FILE = ""          # PNG / JPEG for the report cover; set by refresh()

DEFAULT_HTTP_TIMEOUT = 15
DEFAULT_ENABLE_ACTIVE_TOOLS = True
DEFAULT_PORT_SCAN = True
PT_CRAWL_MAX_PAGES = 40
PT_CRAWL_MAX_DEPTH = 2


def refresh():
    """Take names, colours, classification and logo from the portal's Branding settings."""
    global BRAND_NAME, BRAND_SHORT, APP_NAME, COLOR_PRIMARY, COLOR_ACCENT, COLOR_ACCENT2, COLOR_LIGHT
    global REPORT_CLASSIFICATION, LOGO_FILE, BRAND_EMAIL, AUTHOR_MARK
    from pathlib import Path
    try:
        import branding
        b = branding.load()
    except Exception:  # noqa: BLE001 - branding is optional for the scanner itself
        return
    BRAND_NAME = BRAND_SHORT = b.get("organisation_name") or BRAND_NAME
    APP_NAME = b.get("application_name") or APP_NAME
    COLOR_PRIMARY = b.get("primary_colour") or COLOR_PRIMARY
    COLOR_ACCENT = b.get("accent_colour") or COLOR_ACCENT
    COLOR_ACCENT2 = b.get("highlight_colour") or COLOR_ACCENT2
    COLOR_LIGHT = b.get("secondary_colour") or COLOR_LIGHT
    REPORT_CLASSIFICATION = b.get("classification") or REPORT_CLASSIFICATION
    BRAND_EMAIL = b.get("contact") or ""
    logo = None
    if b.get("logo_path"):
        try:
            logo = branding.resolve_logo(b["logo_path"])
        except Exception:  # noqa: BLE001
            logo = None
    default = Path(__file__).resolve().parent.parent / "static" / "brand-shield.png"
    LOGO_FILE = str(logo or (default if default.exists() else ""))
