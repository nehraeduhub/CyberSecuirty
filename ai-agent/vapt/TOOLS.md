# Tech Guardians VAPT — External Tool Installation Guide

> **Fastest path — install the whole kit in one command (Ubuntu/Kali):**
> ```bash
> sudo ./install-vapt-kit.sh          # core + standard kit
> sudo ./install-vapt-kit.sh --full   # also OpenVAS/GVM + OWASP ZAP
> ```
> Then open the portal's **🧰 Kit Readiness** tab to see what installed.

The portal **auto-detects** these tools and uses whichever are present. None are
required (built-in Python checks always run), but installing them makes the
assessment much deeper. Install the ones you want, then just re-run a scan.

> All tools below are free / open-source. Use them **only** against systems you
> are authorised to test.

---

## Fastest path: Kali Linux

Most of these ship with Kali or are one `apt`/`go install` away.

```bash
sudo apt update
sudo apt install -y \
  nmap nikto whatweb wafw00f dnsrecon dnsenum fierce \
  sslscan testssl.sh dirb wapiti theharvester amass
```

WordPress + Ruby tool:
```bash
sudo apt install -y wpscan        # or: gem install wpscan
```

Go-based tools (fast, modern — install Go first: `sudo apt install golang-go`):
```bash
go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
go install github.com/projectdiscovery/httpx/cmd/httpx@latest
go install github.com/ffuf/ffuf/v2@latest
# add Go bins to PATH:
echo 'export PATH=$PATH:$(go env GOPATH)/bin' >> ~/.bashrc && source ~/.bashrc
nuclei -update-templates
```

Python-based:
```bash
pipx install sslyze
pipx install sublist3r        # or: sudo apt install sublist3r
```

Rust-based directory scanner:
```bash
sudo apt install -y feroxbuster     # or cargo install feroxbuster
```

---

## The full list (what each does + how it's used)

| Tool | Type | Purpose | How the portal uses it |
|------|------|---------|------------------------|
| **nmap** | passive | Port & service/version discovery | `-T4 -F -sV --open` top-ports scan |
| **whatweb** | passive | Web technology fingerprint | summarises detected stack |
| **wafw00f** | passive | WAF/CDN detection | records defensive controls |
| **dnsrecon** | passive | DNS enumeration | standard record enum |
| **dnsenum** | passive | DNS enumeration | detected only (manual use) |
| **fierce** | passive | DNS recon / subdomains | detected only |
| **sslscan** | passive | TLS cipher/protocol audit | flags weak ciphers/protocols |
| **testssl.sh** | passive | TLS configuration audit | fallback if sslscan absent |
| **sslyze** | passive | TLS analysis | detected only |
| **nikto** | passive | Web-server misconfig scanner | `-Tuning 123b`, time-bounded |
| **subfinder** | passive | Passive subdomain discovery | enumerates subdomains |
| **sublist3r** | passive | Subdomain discovery | alt to subfinder |
| **amass** | passive | Attack-surface / subdomain mapping | `enum -passive` |
| **theHarvester** | passive | OSINT emails/hosts | detected only |
| **httpx** | passive | HTTP probing of hosts | detected only |
| **nuclei** | active | Template-based vuln/exposure scan | low→critical templates |
| **wpscan** | active | WordPress core/plugin/theme audit | only if WordPress detected |
| **wapiti** | active | Black-box web vuln scan (XSS/SQLi…) | `-m xss,sql,exec,file`, time-capped |
| **gobuster** | active | Directory/content brute-force | common.txt wordlist |
| **ffuf** | active | Fast web fuzzer | alt to gobuster |
| **dirb** | active | Directory brute-force | alt to gobuster |
| **feroxbuster** | active | Recursive content discovery | time-limited |

**passive** tools are read-only recon. **active** tools send many requests and
run only when you tick *"Allow active tools"* in the portal (authorised testing).

---

## macOS (Homebrew)

```bash
brew install nmap nikto whatweb wafw00f sslscan testssl dnsrecon amass ffuf feroxbuster
brew install nuclei subfinder httpx        # projectdiscovery tap
pipx install sslyze sublist3r
```

## Windows

Use **WSL2 with Kali/Ubuntu** (recommended — follow the Kali steps above), or
install native builds of `nmap` and the Go/Rust tools. The portal detects
whatever is on `PATH`.

---

## Verifying detection

Start the portal — the home page shows a green ✓ next to every tool it found.
Anything not installed simply shows `—` and is skipped; the built-in checks
still run.

---

## Penetration-testing (PT) tools — for Full VAPT mode

These power the active exploitation-verification layer. All are free/open-source
and used in **non-destructive, confirmation** modes. The portal auto-detects them.

```bash
# Kali / Debian
sudo apt update
sudo apt install -y sqlmap commix nmap

# Go-based XSS scanner
go install github.com/hahwul/dalfox/v2@latest

# Python-based (optional alternatives)
pipx install xsstrike         # or: git clone https://github.com/s0md3v/XSStrike
pipx install wapiti3          # black-box web scanner
```

| Tool | Confirms | How the portal uses it |
|------|----------|------------------------|
| **sqlmap** | SQL injection | `--batch --level=1 --risk=1 --smart` (read-only confirm) |
| **dalfox** | XSS | `dalfox url <u> --silence` (PoC generation) |
| **xsstrike** | XSS | reflected-XSS fuzzing (alt to dalfox) |
| **commix** | Command injection | `--batch --level=1` |
| **nmap** | Service CVEs | `--script vuln` NSE scripts |
| **nuclei** | CVE/exposure templates | low→critical templates |

> ⚠️ **Full VAPT runs active exploitation probes.** Use it **only** on targets
> explicitly in your authorised penetration-test scope. The portal requires a
> separate scope confirmation before PT runs.

---

## Network / infrastructure tools (routers, switches, firewalls, hosts)

For auditing network devices and hosts by IP. Auto-detected; used in standard
read-only / enumeration modes. Install on Kali:

```bash
sudo apt update
sudo apt install -y ssh-audit snmp snmp-check onesixtyone nbtscan enum4linux nmap
# nmap network/vuln NSE scripts ship with nmap
```

| Tool | Audits | How the portal uses it |
|------|--------|------------------------|
| **ssh-audit** | SSH server hardening | `ssh-audit -n <host>` |
| **snmp-check** | SNMP exposure | `snmp-check <host>` |
| **onesixtyone** | Default SNMP communities | tries `public` / `private` |
| **nbtscan** | NetBIOS names | `nbtscan <host>` |
| **enum4linux** | SMB / Windows shares | `enum4linux -a <host>` |
| **nmap NSE** | SNMP/SSH/TLS/vuln scripts | `--script snmp-info,ssh2-enum-algos,ssl-enum-ciphers,vuln` |

> Point the **Web / Network Scan** tab at a device IP to run these. For a
> device **configuration export**, use the **Config Audit** tab instead — it
> runs fully offline.

---

## Config Audit tab (offline, no tools required)

Upload a router / switch / firewall configuration and the portal audits it
against CIS / vendor hardening guidance — no network access, no device
interaction. Supported: **Cisco IOS, Cisco ASA, FortiGate, Juniper JunOS,
Linux iptables**, and generic text configs. Checks include password encryption,
Telnet/HTTP management, default SNMP communities, AAA, logging, idle timeouts,
permissive firewall rules and legacy services. Output is the same branded PDF.
