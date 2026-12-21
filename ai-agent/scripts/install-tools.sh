#!/usr/bin/env bash
# Install the optional tools the portal uses to read reports, scanned PDFs and images.
#
#   sudo ./scripts/install-tools.sh            # install everything (English + Hindi OCR)
#   ./scripts/install-tools.sh --check         # only show what is installed
#   sudo ./scripts/install-tools.sh --lang "eng hin ben"   # extra OCR languages
#   sudo ./scripts/install-tools.sh --office   # also LibreOffice (old .doc / .xls / .ppt in Report Digest)
#
# What each tool is for:
#   tesseract-ocr (+ eng, hin)  OCR: scanned PDF pages and images (.png .jpg .tif ...) in Case Library / Case Builder
#   poppler-utils               pdftoppm (PDF page -> image for OCR) and pdftotext (text-layer PDFs)
#   python3 pypdf               PDF text reader (first choice for normal PDFs)
#   python3 reportlab           branded PDF reports (forensic, case study, hunting, e-mail)
#   python3 Pillow              logo handling on the Branding page
#   python3 PyYAML              Sigma rules written in YAML
#   openssh-client              Browser SSH in Systems Monitor
#   openssl                     the self-signed HTTPS certificate
#   catdoc                      old Word .doc / Excel .xls text (light fallback for Report Digest)
#   libreoffice (--office)      best reader for old .doc / .xls / .ppt files (about 300 MB)
# Safe to run again. Restart the portal afterwards so it picks the tools up.
set -uo pipefail

CHECK_ONLY=0
OFFICE=0
LANGS="eng hin"
while [ $# -gt 0 ]; do
  case "$1" in
    --check) CHECK_ONLY=1; shift ;;
    --lang) LANGS="$2"; shift 2 ;;
    --office) OFFICE=1; shift ;;
    -h|--help) sed -n 2,20p "$0"; exit 0 ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"
say() { printf '\n\033[1;32m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33m  ! %s\033[0m\n' "$*"; }

check() {
  say "Installed tools"
  ok() { printf '  %-14s \033[32mOK\033[0m  %s\n' "$1" "$2"; }
  no() { printf '  %-14s \033[31mMISSING\033[0m  %s\n' "$1" "$2"; }
  if command -v tesseract >/dev/null; then
    ok tesseract "$(tesseract --version 2>&1 | head -1); languages: $(tesseract --list-langs 2>/dev/null | tail -n +2 | tr '\n' ' ')"
  else no tesseract "OCR of scanned PDFs and images"; fi
  for t in pdftoppm pdftotext ssh openssl catdoc soffice; do
    if command -v "$t" >/dev/null; then ok "$t" "$(command -v "$t")"; else no "$t" ""; fi
  done
  for m in pypdf reportlab PIL yaml; do
    if python3 -c "import $m" 2>/dev/null; then
      ok "py:$m" "$(python3 -c "import $m; print(getattr($m, '__version__', getattr($m, 'Version', '')))" 2>/dev/null)"
    else no "py:$m" ""; fi
  done
}

if [ "$CHECK_ONLY" = 1 ]; then check; exit 0; fi

pip_install() {  # last resort for Python packages the OS does not ship
  python3 -m pip install --user -q "$@" 2>/dev/null \
    || python3 -m pip install --user -q --break-system-packages "$@" 2>/dev/null \
    || warn "pip could not install: $* (install python3-pip, or copy the wheel from another machine)"
}

if command -v apt-get >/dev/null; then
  say "Debian / Ubuntu packages"
  $SUDO apt-get update -qq || warn "apt-get update failed (no internet / mirror?)"
  PKGS="tesseract-ocr poppler-utils python3-reportlab python3-pil python3-yaml openssh-client openssl catdoc"
  for l in $LANGS; do PKGS="$PKGS tesseract-ocr-$l"; done
  [ "$OFFICE" = 1 ] && PKGS="$PKGS libreoffice-writer-nogui libreoffice-calc-nogui libreoffice-impress-nogui"
  for p in $PKGS; do
    $SUDO apt-get install -y -qq "$p" >/dev/null 2>&1 && echo "  installed $p" || warn "could not install $p"
  done
  $SUDO apt-get install -y -qq python3-pypdf >/dev/null 2>&1 || true
elif command -v dnf >/dev/null || command -v yum >/dev/null; then
  PM=$(command -v dnf || command -v yum)
  say "RHEL / Rocky / Alma / Fedora packages"
  # tesseract is in EPEL on RHEL-family systems
  if [ -f /etc/redhat-release ] && ! grep -qi fedora /etc/redhat-release; then
    $SUDO "$PM" install -y -q epel-release >/dev/null 2>&1 || warn "could not enable EPEL (needed for tesseract)"
  fi
  PKGS="tesseract poppler-utils python3-reportlab python3-pillow python3-pyyaml openssh-clients openssl catdoc"
  for l in $LANGS; do PKGS="$PKGS tesseract-langpack-$l"; done
  [ "$OFFICE" = 1 ] && PKGS="$PKGS libreoffice-writer libreoffice-calc libreoffice-impress"
  for p in $PKGS; do
    $SUDO "$PM" install -y -q "$p" >/dev/null 2>&1 && echo "  installed $p" || warn "could not install $p"
  done
  $SUDO "$PM" install -y -q python3-pypdf >/dev/null 2>&1 || true
elif command -v zypper >/dev/null; then
  say "openSUSE packages"
  PKGS="tesseract-ocr poppler-tools python3-reportlab python3-Pillow python3-PyYAML openssh-clients openssl"
  [ "$OFFICE" = 1 ] && PKGS="$PKGS libreoffice-writer libreoffice-calc libreoffice-impress"
  for l in $LANGS; do PKGS="$PKGS tesseract-ocr-traineddata-$( [ "$l" = eng ] && echo english || echo "$l")"; done
  for p in $PKGS; do
    $SUDO zypper -q -n install "$p" >/dev/null 2>&1 && echo "  installed $p" || warn "could not install $p"
  done
else
  warn "unknown package manager: install tesseract-ocr, poppler-utils and openssh-client by hand"
fi

say "Python packages the OS did not provide"
python3 -c "import pypdf" 2>/dev/null || pip_install pypdf
python3 -c "import reportlab" 2>/dev/null || pip_install reportlab
python3 -c "import PIL" 2>/dev/null || pip_install Pillow
python3 -c "import yaml" 2>/dev/null || pip_install PyYAML

check
echo
echo "Now restart the portal (stop agent.py and start it again, or: sudo systemctl restart cybersec-agent)."
echo "Case Library / Case Builder should then show: OCR: Tesseract ($(echo "$LANGS" | tr ' ' '+'))."
