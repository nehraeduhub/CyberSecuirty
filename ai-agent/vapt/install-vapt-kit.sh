#!/usr/bin/env bash
# =============================================================================
#  Tech Guardians — VAPT Tool-Kit Installer  (Ubuntu / Debian / Kali)
#  Designed & Developed by Rajesh Nehra · Master in Cyber Security
# -----------------------------------------------------------------------------
#  Installs the open-source tools the portal auto-detects. Safe to re-run
#  (idempotent). Core tools install first; heavy daemons (OpenVAS, MobSF,
#  Wazuh) are optional and only install when you pass --full.
#
#  Usage:
#     chmod +x install-vapt-kit.sh
#     sudo ./install-vapt-kit.sh          # core + standard kit
#     sudo ./install-vapt-kit.sh --full   # also OpenVAS/GVM + MobSF (heavy)
# =============================================================================
set -u
FULL=0; [ "${1:-}" = "--full" ] && FULL=1
OK=0; FAIL=0; SKIP=0
say(){ printf "\n\033[1;34m[*]\033[0m %s\n" "$1"; }
good(){ printf "  \033[1;32m✓\033[0m %s\n" "$1"; OK=$((OK+1)); }
warn(){ printf "  \033[1;33m!\033[0m %s\n" "$1"; FAIL=$((FAIL+1)); }
have(){ command -v "$1" >/dev/null 2>&1; }

if [ "$(id -u)" -ne 0 ]; then
  echo "Please run with sudo:  sudo ./install-vapt-kit.sh"; exit 1
fi
if ! have apt-get; then
  echo "This installer targets Debian/Ubuntu/Kali (apt). For other distros see TOOLS.md."
  exit 1
fi

# Who is the real (non-root) user, for per-user Go/pipx installs
RUSER="${SUDO_USER:-$USER}"
RHOME="$(getent passwd "$RUSER" | cut -d: -f6)"

say "Updating package lists"
apt-get update -y >/dev/null 2>&1 && good "apt updated" || warn "apt update failed"

# ---------------------------------------------------------------- apt packages
APT_PKGS="nmap nikto whatweb wafw00f dnsrecon dnsenum fierce sslscan testssl.sh \
dirb wapiti amass sqlmap commix gobuster ffuf \
ssh-audit snmp snmp-check onesixtyone nbtscan enum4linux \
openscap-scanner \
jadx apktool \
git curl wget python3 python3-pip python3-venv pipx golang-go"

say "Installing core kit via apt (this can take a few minutes)"
for p in $APT_PKGS; do
  if dpkg -s "$p" >/dev/null 2>&1; then good "$p (already installed)"; continue; fi
  if apt-get install -y "$p" >/dev/null 2>&1; then good "$p"; else warn "$p (not in repo / failed)"; fi
done

# ---------------------------------------------------------------- Go tools
say "Installing Go-based tools (nuclei, dalfox, subfinder, httpx)"
export GOPATH="$RHOME/go"; export GOBIN="$GOPATH/bin"; mkdir -p "$GOBIN"
goget(){ # goget <bin> <module>
  if have "$1"; then good "$1 (already installed)"; return; fi
  if sudo -u "$RUSER" env PATH="$PATH:/usr/local/go/bin" GOPATH="$GOPATH" GOBIN="$GOBIN" \
       go install "$2" >/dev/null 2>&1; then good "$1"; else warn "$1 (go install failed)"; fi
}
if have go; then
  goget nuclei    github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
  goget dalfox    github.com/hahwul/dalfox/v2@latest
  goget subfinder github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
  goget httpx     github.com/projectdiscovery/httpx/cmd/httpx@latest
  grep -q 'go/bin' "$RHOME/.bashrc" 2>/dev/null || \
    echo 'export PATH=$PATH:$HOME/go/bin' >> "$RHOME/.bashrc"
else
  warn "go not available; skipping Go tools"
fi

# ---------------------------------------------------------------- pipx tools
say "Installing Python tools via pipx (xsstrike, frida, suzieq, napalm, mobsfscan)"
pipxi(){ # pipxi <name>
  if sudo -u "$RUSER" pipx list 2>/dev/null | grep -qi "$1"; then good "$1 (already installed)"; return; fi
  if sudo -u "$RUSER" pipx install "$1" >/dev/null 2>&1; then good "$1"; else warn "$1 (pipx failed)"; fi
}
if have pipx; then
  sudo -u "$RUSER" pipx ensurepath >/dev/null 2>&1 || true
  pipxi wapiti3; pipxi xsstrike; pipxi frida-tools
  pipxi suzieq; pipxi napalm; pipxi mobsfscan
else
  warn "pipx not available; skipping pipx tools"
fi

# ---------------------------------------------------------------- nuclei templates
if have nuclei || [ -x "$GOBIN/nuclei" ]; then
  say "Updating nuclei templates"
  sudo -u "$RUSER" env PATH="$PATH:$GOBIN" nuclei -update-templates >/dev/null 2>&1 \
    && good "nuclei templates" || warn "nuclei templates update failed"
fi

# ---------------------------------------------------------------- heavy (optional)
if [ "$FULL" -eq 1 ]; then
  say "Installing heavy components (--full): OpenVAS/GVM, OWASP ZAP"
  apt-get install -y gvm zaproxy >/dev/null 2>&1 && good "gvm + zaproxy installed" \
    || warn "gvm/zaproxy (run 'sudo gvm-setup' after install)"
  echo "  Note: finish OpenVAS with 'sudo gvm-setup' (downloads feeds, ~20 min)."
  echo "  MobSF (full): docker run -it -p 8000:8000 opensecurity/mobile-security-framework-mobsf"
  echo "  Wazuh SIEM:   see https://documentation.wazuh.com"
else
  say "Skipping heavy daemons (OpenVAS/GVM, full MobSF, Wazuh)"
  echo "  Re-run with --full to add OpenVAS/GVM and OWASP ZAP."
fi

# ---------------------------------------------------------------- summary
say "VAPT kit installation summary"
printf "  Installed/OK: \033[1;32m%s\033[0m   Issues/skipped: \033[1;33m%s\033[0m\n" "$OK" "$FAIL"
echo "  Re-open your terminal (or 'source ~/.bashrc') so Go/pipx tools are on PATH."
echo "  Then start the portal — installed tools show a green ✓ on the Kit page."
echo ""
echo "  Designed & Developed by Rajesh Nehra · Master in Cyber Security"
