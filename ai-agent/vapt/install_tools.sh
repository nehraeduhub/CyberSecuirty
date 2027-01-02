#!/usr/bin/env bash
#
# install_tools.sh — VAPT toolkit installer for Kali Linux and Ubuntu
# Installs the open-source / free tools used by the VAPT tool and verifies each.
# Paid tools (Burp Pro, Nessus, Qualys, Cobalt Strike, etc.) are NOT auto-installed;
# they need a licence and are listed at the end for manual setup.
#
#   Usage:
#     ./install_tools.sh                 install everything, skip what's present
#     ./install_tools.sh --only web      install one category (see CATEGORIES)
#     ./install_tools.sh --check          only verify, install nothing
#     ./install_tools.sh --update         update installed tools + nuclei templates
#     ./install_tools.sh --list           list tools and categories
#
# Only run authorised security tests. Keep written scope + authorization on file.

set -uo pipefail

# ----------------------------------------------------------------------------
# Setup
# ----------------------------------------------------------------------------
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="${SCRIPT_DIR}/logs"
OPT_DIR="${HOME}/vapt-tools"          # for git-cloned / downloaded tools
mkdir -p "${LOG_DIR}" "${OPT_DIR}"
LOG="${LOG_DIR}/install_$(date +%Y%m%d_%H%M%S).log"

ONLY=""; MODE="install"
while [ $# -gt 0 ]; do
  case "$1" in
    --only) ONLY="${2:-}"; shift 2;;
    --check) MODE="check"; shift;;
    --update) MODE="update"; shift;;
    --list) MODE="list"; shift;;
    -h|--help) grep '^#' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
    *) echo "unknown arg: $1"; exit 1;;
  esac
done

c_red=$'\e[31m'; c_grn=$'\e[32m'; c_yel=$'\e[33m'; c_blu=$'\e[34m'; c_rst=$'\e[0m'
log(){ echo "[$(date +%H:%M:%S)] $*" | tee -a "${LOG}"; }
info(){ log "${c_blu}$*${c_rst}"; }
ok(){ log "${c_grn}$*${c_rst}"; }
warn(){ log "${c_yel}$*${c_rst}"; }
err(){ log "${c_red}$*${c_rst}"; }

# OS detection
OS_ID="unknown"; OS_VER=""
if [ -r /etc/os-release ]; then
  . /etc/os-release
  OS_ID="${ID:-unknown}"; OS_VER="${VERSION_ID:-}"
fi
IS_KALI=false; [ "${OS_ID}" = "kali" ] && IS_KALI=true
info "Detected OS: ${OS_ID} ${OS_VER} (kali=${IS_KALI})"

SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"

have(){ command -v "$1" >/dev/null 2>&1; }
apt_install(){ ${SUDO} DEBIAN_FRONTEND=noninteractive apt-get install -y "$@" >>"${LOG}" 2>&1; }

# Ensure package lists + base helpers once
bootstrap(){
  [ "${MODE}" = "check" ] && return 0
  info "Updating apt and installing base helpers"
  ${SUDO} apt-get update >>"${LOG}" 2>&1 || warn "apt update had warnings"
  apt_install git curl wget unzip jq build-essential pipx python3-venv \
              ca-certificates gnupg lsb-release || warn "some base helpers failed"
  pipx ensurepath >>"${LOG}" 2>&1 || true
  export PATH="${HOME}/.local/bin:${PATH}"
  # Go (for ProjectDiscovery tools) if missing
  if ! have go; then
    info "Installing Go toolchain (for subfinder/nuclei/httpx/ffuf etc.)"
    apt_install golang-go || warn "go install failed; go-based tools may be skipped"
  fi
  export GOPATH="${HOME}/go"; export PATH="${GOPATH}/bin:${PATH}"
}

# ----------------------------------------------------------------------------
# Tool registry
#   register <category> <name> <check-cmd> <install-fn-or-apt-pkg> [repo-url]
# install field:  apt:<pkg> | pipx:<pkg> | go:<module> | fn:<function> | manual
# ----------------------------------------------------------------------------
declare -A T_CAT T_CHECK T_INSTALL T_REPO
CATEGORIES=(recon scan vuln web api exploit ad passwd net wireless mobile cloud sast db hardening postexp container reporting)
ORDER=()

register(){ # cat name check install [repo]
  local n="$2"; ORDER+=("$n")
  T_CAT["$n"]="$1"; T_CHECK["$n"]="$3"; T_INSTALL["$n"]="$4"; T_REPO["$n"]="${5:-}"
}

# --- Recon / OSINT ---
register recon amass        "amass version"        "apt:amass"
register recon subfinder    "subfinder -version"   "go:github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest"
register recon assetfinder  "assetfinder --help"   "go:github.com/tomnomnom/assetfinder@latest"
register recon theharvester "theHarvester -h"      "apt:theharvester"
register recon spiderfoot   "test -d ${OPT_DIR}/spiderfoot" "fn:inst_spiderfoot" "https://github.com/smicallef/spiderfoot"
register recon recon-ng     "recon-ng -h"          "apt:recon-ng"
register recon httpx        "httpx -version"       "go:github.com/projectdiscovery/httpx/cmd/httpx@latest"
register recon dnsx         "dnsx -version"        "go:github.com/projectdiscovery/dnsx/cmd/dnsx@latest"
register recon waybackurls  "waybackurls -h"       "go:github.com/tomnomnom/waybackurls@latest"
register recon gau          "gau --version"        "go:github.com/lc/gau/v2/cmd/gau@latest"

# --- Network scan ---
register scan nmap      "nmap --version"    "apt:nmap"
register scan masscan   "masscan --version" "apt:masscan"
register scan rustscan  "rustscan --version" "fn:inst_rustscan" "https://github.com/bee-san/RustScan"
register scan naabu     "naabu -version"    "go:github.com/projectdiscovery/naabu/v2/cmd/naabu@latest"

# --- Vulnerability scan ---
register vuln nuclei   "nuclei -version"   "go:github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest"
register vuln openvas  "test -x /usr/sbin/gvmd || command -v gvm-setup" "fn:inst_openvas"
register vuln trivy    "trivy --version"   "fn:inst_trivy" "https://github.com/aquasecurity/trivy"
register vuln grype    "grype version"     "fn:inst_grype" "https://github.com/anchore/grype"

# --- Web app ---
register web zap        "test -d ${OPT_DIR}/ZAP || command -v zaproxy" "fn:inst_zap" "https://github.com/zaproxy/zaproxy"
register web nikto      "nikto -Version"   "apt:nikto"
register web ffuf       "ffuf -V"          "go:github.com/ffuf/ffuf/v2@latest"
register web feroxbuster "feroxbuster --version" "apt:feroxbuster"
register web sqlmap     "sqlmap --version" "apt:sqlmap"
register web dalfox     "dalfox version"   "go:github.com/hahwul/dalfox/v2@latest"
register web arjun      "arjun -h"         "pipx:arjun"
register web wpscan     "wpscan --version" "fn:inst_wpscan"
register web xsstrike   "test -d ${OPT_DIR}/XSStrike" "fn:inst_xsstrike" "https://github.com/s0md3v/XSStrike"
register web wfuzz      "wfuzz --version"  "pipx:wfuzz"

# --- API ---
register api kiterunner "test -x ${OPT_DIR}/kiterunner/kr" "fn:inst_kiterunner" "https://github.com/assetnote/kiterunner"
register api mitmproxy  "mitmproxy --version" "pipx:mitmproxy"

# --- Exploitation ---
register exploit metasploit  "msfconsole --version" "fn:inst_metasploit"
register exploit searchsploit "searchsploit -h"     "apt:exploitdb"

# --- Active Directory ---
register ad netexec   "netexec --version || crackmapexec --version" "pipx:git+https://github.com/Pennyw0rth/NetExec"
register ad impacket  "python3 -c 'import impacket'"  "pipx:impacket"
register ad responder "responder -h"       "apt:responder"
register ad bloodhound-py "bloodhound-python -h" "pipx:bloodhound"
register ad certipy   "certipy -h || certipy-ad -h" "pipx:certipy-ad"
register ad kerbrute  "kerbrute -h"         "go:github.com/ropnop/kerbrute@latest"

# --- Password audit ---
register passwd hashcat "hashcat --version" "apt:hashcat"
register passwd john    "john --help"       "apt:john"
register passwd hydra   "hydra -h"          "apt:hydra"
register passwd medusa  "medusa -V"         "apt:medusa"
register passwd cewl    "cewl --version"    "apt:cewl"

# --- Network traffic / firewall ---
register net wireshark "tshark --version" "apt:tshark"
register net tcpdump   "tcpdump --version" "apt:tcpdump"
register net bettercap "bettercap -version" "apt:bettercap"
register net zeek      "zeek --version"    "apt:zeek"

# --- Wireless ---
register wireless aircrack   "aircrack-ng --help" "apt:aircrack-ng"
register wireless kismet     "kismet --version"   "apt:kismet"
register wireless wifite     "wifite --help"      "apt:wifite"
register wireless hcxdumptool "hcxdumptool --version" "apt:hcxdumptool"

# --- Mobile ---
register mobile mobsf    "test -d ${OPT_DIR}/Mobile-Security-Framework-MobSF" "fn:inst_mobsf" "https://github.com/MobSF/Mobile-Security-Framework-MobSF"
register mobile frida    "frida --version"   "pipx:frida-tools"
register mobile objection "objection version" "pipx:objection"
register mobile apktool  "apktool --version" "apt:apktool"
register mobile jadx     "jadx --version"    "apt:jadx"
register mobile drozer   "drozer --version"  "pipx:drozer"

# --- Cloud ---
register cloud scoutsuite  "scout --help"      "pipx:scoutsuite"
register cloud prowler     "prowler --version" "pipx:prowler"
register cloud pacu        "test -d ${OPT_DIR}/pacu" "fn:inst_pacu" "https://github.com/RhinoSecurityLabs/pacu"
register cloud kube-bench  "test -x ${OPT_DIR}/kube-bench/kube-bench || command -v kube-bench" "fn:inst_kubebench" "https://github.com/aquasecurity/kube-bench"
register cloud kube-hunter "kube-hunter --help" "pipx:kube-hunter"
register cloud kubescape   "kubescape version" "fn:inst_kubescape" "https://github.com/kubescape/kubescape"

# --- SAST / secrets ---
register sast semgrep   "semgrep --version"  "pipx:semgrep"
register sast bandit    "bandit --version"   "pipx:bandit"
register sast gitleaks  "gitleaks version"   "fn:inst_gitleaks" "https://github.com/gitleaks/gitleaks"
register sast trufflehog "trufflehog --version" "fn:inst_trufflehog" "https://github.com/trufflesecurity/trufflehog"
register sast depcheck  "test -x ${OPT_DIR}/dependency-check/bin/dependency-check.sh" "fn:inst_depcheck" "https://github.com/jeremylong/DependencyCheck"

# --- Database ---
register db sqlmap-db "sqlmap --version" "apt:sqlmap"   # shared with web

# --- OS hardening / CIS ---
register hardening lynis    "lynis show version" "apt:lynis"
register hardening openscap "oscap --version"    "apt:libopenscap8 openscap-scanner"

# --- Post-exploitation ---
register postexp peass "test -f ${OPT_DIR}/peass/linpeas.sh" "fn:inst_peass" "https://github.com/peass-ng/PEASS-ng"
register postexp pspy  "test -x ${OPT_DIR}/pspy/pspy64"     "fn:inst_pspy" "https://github.com/DominicBreuker/pspy"

# --- Container ---
register container dockle "dockle --version" "fn:inst_dockle" "https://github.com/goodwithtech/dockle"

# --- Reporting ---
register reporting ghostwriter "test -d ${OPT_DIR}/Ghostwriter" "fn:inst_ghostwriter" "https://github.com/GhostManager/Ghostwriter"
register reporting faraday     "faraday-manage --help || true"  "pipx:faradaysec"

# ----------------------------------------------------------------------------
# Custom install functions (git / release-download tools)
# ----------------------------------------------------------------------------
clone_or_pull(){ # url dir
  if [ -d "$2/.git" ]; then git -C "$2" pull --ff-only >>"${LOG}" 2>&1
  else git clone --depth 1 "$1" "$2" >>"${LOG}" 2>&1; fi
}
gh_latest_asset(){ # repo  grep-pattern  -> prints download url
  curl -fsSL "https://api.github.com/repos/$1/releases/latest" \
    | jq -r '.assets[].browser_download_url' | grep -iE "$2" | head -n1
}

inst_spiderfoot(){ clone_or_pull https://github.com/smicallef/spiderfoot "${OPT_DIR}/spiderfoot"; pipx install -e "${OPT_DIR}/spiderfoot" >>"${LOG}" 2>&1 || pip3 install -r "${OPT_DIR}/spiderfoot/requirements.txt" >>"${LOG}" 2>&1 || true; }
inst_rustscan(){ if ${IS_KALI}; then apt_install rustscan; else local u; u=$(gh_latest_asset bee-san/RustScan 'amd64.*\.deb$'); [ -n "$u" ] && { curl -fsSL "$u" -o /tmp/rustscan.deb && ${SUDO} dpkg -i /tmp/rustscan.deb >>"${LOG}" 2>&1 || apt_install cargo; }; fi; }
inst_trivy(){ curl -fsSL https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh | ${SUDO} sh -s -- -b /usr/local/bin >>"${LOG}" 2>&1; }
inst_grype(){ curl -fsSL https://raw.githubusercontent.com/anchore/grype/main/install.sh | ${SUDO} sh -s -- -b /usr/local/bin >>"${LOG}" 2>&1; }
inst_openvas(){ if ${IS_KALI}; then apt_install gvm && warn "Run 'sudo gvm-setup' once (downloads feeds, takes a while)"; else warn "OpenVAS/GVM: easiest via Docker (greenbone/community); skipping apt on non-Kali"; fi; }
inst_zap(){ apt_install zaproxy || { local u; u=$(gh_latest_asset zaproxy/zaproxy 'Linux\.tar\.gz$'); [ -n "$u" ] && { curl -fsSL "$u" -o /tmp/zap.tgz && mkdir -p "${OPT_DIR}/ZAP" && tar xzf /tmp/zap.tgz -C "${OPT_DIR}/ZAP" --strip-components=1; }; }; }
inst_wpscan(){ have gem || apt_install ruby ruby-dev; ${SUDO} gem install wpscan >>"${LOG}" 2>&1; }
inst_xsstrike(){ clone_or_pull https://github.com/s0md3v/XSStrike "${OPT_DIR}/XSStrike"; pip3 install -r "${OPT_DIR}/XSStrike/requirements.txt" >>"${LOG}" 2>&1 || true; }
inst_kiterunner(){ mkdir -p "${OPT_DIR}/kiterunner"; local u; u=$(gh_latest_asset assetnote/kiterunner 'linux_amd64.*\.tar\.gz$'); [ -n "$u" ] && { curl -fsSL "$u" -o /tmp/kr.tgz && tar xzf /tmp/kr.tgz -C "${OPT_DIR}/kiterunner"; }; }
inst_metasploit(){ if ${IS_KALI}; then apt_install metasploit-framework; else curl -fsSL https://raw.githubusercontent.com/rapid7/metasploit-omnibus/master/config/templates/metasploit-framework-wrappers/msfupdate.erb -o /tmp/msfinstall && chmod +x /tmp/msfinstall && ${SUDO} /tmp/msfinstall >>"${LOG}" 2>&1; fi; }
inst_mobsf(){ clone_or_pull https://github.com/MobSF/Mobile-Security-Framework-MobSF "${OPT_DIR}/Mobile-Security-Framework-MobSF"; warn "MobSF: run ./setup.sh inside ${OPT_DIR}/Mobile-Security-Framework-MobSF, or use docker: docker pull opensecurity/mobile-security-framework-mobsf"; }
inst_pacu(){ clone_or_pull https://github.com/RhinoSecurityLabs/pacu "${OPT_DIR}/pacu"; (cd "${OPT_DIR}/pacu" && pip3 install -e . >>"${LOG}" 2>&1) || true; }
inst_kubebench(){ mkdir -p "${OPT_DIR}/kube-bench"; local u; u=$(gh_latest_asset aquasecurity/kube-bench 'linux_amd64\.tar\.gz$'); [ -n "$u" ] && { curl -fsSL "$u" -o /tmp/kb.tgz && tar xzf /tmp/kb.tgz -C "${OPT_DIR}/kube-bench"; }; }
inst_kubescape(){ curl -fsSL https://raw.githubusercontent.com/kubescape/kubescape/master/install.sh | /bin/bash >>"${LOG}" 2>&1; }
inst_gitleaks(){ local u; u=$(gh_latest_asset gitleaks/gitleaks 'linux_x64\.tar\.gz$'); [ -n "$u" ] && { curl -fsSL "$u" -o /tmp/gl.tgz && tar xzf /tmp/gl.tgz -C /tmp gitleaks && ${SUDO} install /tmp/gitleaks /usr/local/bin/; }; }
inst_trufflehog(){ curl -fsSL https://raw.githubusercontent.com/trufflesecurity/trufflehog/main/scripts/install.sh | ${SUDO} sh -s -- -b /usr/local/bin >>"${LOG}" 2>&1; }
inst_depcheck(){ local u; u=$(gh_latest_asset jeremylong/DependencyCheck 'release\.zip$'); [ -n "$u" ] && { curl -fsSL "$u" -o /tmp/dc.zip && unzip -oq /tmp/dc.zip -d "${OPT_DIR}"; }; }
inst_peass(){ mkdir -p "${OPT_DIR}/peass"; curl -fsSL https://github.com/peass-ng/PEASS-ng/releases/latest/download/linpeas.sh -o "${OPT_DIR}/peass/linpeas.sh"; curl -fsSL https://github.com/peass-ng/PEASS-ng/releases/latest/download/winPEASx64.exe -o "${OPT_DIR}/peass/winPEASx64.exe" 2>/dev/null; chmod +x "${OPT_DIR}/peass/linpeas.sh"; }
inst_pspy(){ mkdir -p "${OPT_DIR}/pspy"; curl -fsSL https://github.com/DominicBreuker/pspy/releases/latest/download/pspy64 -o "${OPT_DIR}/pspy/pspy64"; chmod +x "${OPT_DIR}/pspy/pspy64"; }
inst_dockle(){ local u; u=$(gh_latest_asset goodwithtech/dockle 'Linux-64bit\.tar\.gz$'); [ -n "$u" ] && { curl -fsSL "$u" -o /tmp/dk.tgz && tar xzf /tmp/dk.tgz -C /tmp dockle && ${SUDO} install /tmp/dockle /usr/local/bin/; }; }
inst_ghostwriter(){ clone_or_pull https://github.com/GhostManager/Ghostwriter "${OPT_DIR}/Ghostwriter"; warn "Ghostwriter runs via docker compose inside ${OPT_DIR}/Ghostwriter (see its docs)"; }

# ----------------------------------------------------------------------------
# Install / check engine
# ----------------------------------------------------------------------------
install_one(){
  local name="$1" spec="${T_INSTALL[$1]}"
  case "${spec}" in
    apt:*)  apt_install ${spec#apt:} ;;
    pipx:*) pipx install "${spec#pipx:}" >>"${LOG}" 2>&1 || pipx install --force "${spec#pipx:}" >>"${LOG}" 2>&1 ;;
    go:*)   have go && GOBIN="${HOME}/go/bin" go install "${spec#go:}" >>"${LOG}" 2>&1 ;;
    fn:*)   "${spec#fn:}" ;;
    manual) warn "${name}: manual install — see repo ${T_REPO[$name]}" ;;
    *) err "${name}: unknown install spec ${spec}" ;;
  esac
}

check_one(){ eval "${T_CHECK[$1]}" >/dev/null 2>&1; }
version_of(){ eval "${T_CHECK[$1]}" 2>&1 | head -n1 | tr -d '\r' | cut -c1-40; }

declare -A RESULT VERSN
run(){
  bootstrap
  for name in "${ORDER[@]}"; do
    [ -n "${ONLY}" ] && [ "${T_CAT[$name]}" != "${ONLY}" ] && continue
    local cat="${T_CAT[$name]}"
    if check_one "${name}"; then
      RESULT[$name]="present"; VERSN[$name]="$(version_of "$name")"
      ok "[${cat}] ${name}: already installed"
      continue
    fi
    if [ "${MODE}" = "check" ]; then RESULT[$name]="missing"; warn "[${cat}] ${name}: MISSING"; continue; fi
    info "[${cat}] installing ${name} (${T_INSTALL[$name]})"
    install_one "${name}"
    hash -r 2>/dev/null || true
    if check_one "${name}"; then RESULT[$name]="installed"; VERSN[$name]="$(version_of "$name")"; ok "[${cat}] ${name}: installed"
    else RESULT[$name]="failed"; err "[${cat}] ${name}: FAILED (see ${LOG})"; fi
  done
}

update_all(){
  bootstrap
  info "Updating apt packages"; ${SUDO} apt-get update >>"${LOG}" 2>&1; ${SUDO} apt-get upgrade -y >>"${LOG}" 2>&1 || true
  have pipx && { info "Updating pipx tools"; pipx upgrade-all >>"${LOG}" 2>&1 || true; }
  have nuclei && { info "Updating nuclei templates"; nuclei -update-templates >>"${LOG}" 2>&1 || true; }
  have trivy && trivy --download-db-only >>"${LOG}" 2>&1 || true
  for d in "${OPT_DIR}"/*/; do [ -d "${d}/.git" ] && { info "git pull ${d}"; git -C "${d}" pull --ff-only >>"${LOG}" 2>&1 || true; }; done
  ok "Update finished"
}

print_table(){
  echo
  printf "%-14s %-16s %-10s %s\n" "TOOL" "CATEGORY" "STATUS" "VERSION" | tee -a "${LOG}"
  printf "%-14s %-16s %-10s %s\n" "----" "--------" "------" "-------" | tee -a "${LOG}"
  for name in "${ORDER[@]}"; do
    [ -n "${ONLY}" ] && [ "${T_CAT[$name]}" != "${ONLY}" ] && continue
    local s="${RESULT[$name]:-skipped}"; local col="${c_yel}"
    case "$s" in present|installed) col="${c_grn}";; failed|missing) col="${c_red}";; esac
    printf "${col}%-14s %-16s %-10s${c_rst} %s\n" "$name" "${T_CAT[$name]}" "$s" "${VERSN[$name]:-}" | tee -a "${LOG}"
  done
  echo
  warn "Paid / licensed (install manually with your licence):"
  warn "  Burp Suite Pro, Nessus Pro, Qualys, Rapid7 InsightVM, Invicti, Acunetix,"
  warn "  Cobalt Strike, Core Impact, PlexTrac, AttackForge, Nipper (Titania),"
  warn "  Maltego Pro, Shodan/Censys API, NowSecure, Wiz, Prisma Cloud."
}

list_tools(){
  for cat in "${CATEGORIES[@]}"; do
    echo "== ${cat} =="
    for name in "${ORDER[@]}"; do [ "${T_CAT[$name]}" = "${cat}" ] && echo "   ${name}  (${T_INSTALL[$name]})"; done
  done
}

# ----------------------------------------------------------------------------
case "${MODE}" in
  list)   list_tools ;;
  update) update_all ;;
  *)      run; print_table ;;
esac
log "Log saved to ${LOG}"
