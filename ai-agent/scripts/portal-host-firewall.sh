#!/usr/bin/env bash
# Host firewall (ufw) for the SOC portal server - exact rules only, no "any / any".
#
# Every rule names a source, a destination and a port. Whatever is not listed is dropped by the
# default policy (deny incoming, deny outgoing). Same rule ids as docs/FIREWALL-REQUIREMENTS.md.
#
#   1. Fill in the addresses below (leave a feature empty to skip its rules).
#   2. Preview:  sudo DRY_RUN=1 bash scripts/portal-host-firewall.sh
#   3. Apply:    sudo bash scripts/portal-host-firewall.sh
#   Threat-intel without a proxy uses the current IPs of the TI hosts (CDNs change them):
#   re-run daily, e.g. /etc/cron.daily/portal-fw ->  bash /opt/ai-agent/scripts/portal-host-firewall.sh --ti-only
#
# Keep an SSH session open while applying, and make sure ADMIN_PC is right, or you lock yourself out.
set -euo pipefail

# ---------------------------------------------------------------- fill in (space-separated lists allowed)
PORTAL_IP="10.10.20.15"            # this server
PORTAL_PORT="8787"                 # config.json "port" (web UI + REST API /api/* + WebSocket)
SOC_LAN="10.10.30.0/24"            # analyst PCs that open the portal
ADMIN_PC="10.10.30.5"              # who may SSH to this server
DNS_INT="10.10.1.10"               # internal DNS
NTP_INT="10.10.1.11"               # internal NTP
PROXY=""                           # e.g. "10.10.1.20:3128" - threat-intel goes through it (preferred)
AI_HOST=""                         # empty = AI (Ollama) runs on this server on 127.0.0.1 - no rule needed
AI_PORT="11434"                    # Ollama 11434, LM Studio 1234, llama.cpp 8080
MON_DEVICES=""                     # subnets / IPs in Systems Monitor, e.g. "10.10.20.0/24 10.10.21.10"
MON_EXTRA_PORTS=""                 # extra "check ports" you set on devices, e.g. "8443 9443"
TRUSTED_NETS=""                    # Trusted Networks ranges you will discovery-scan
THREAT_INTEL="yes"                 # reputation look-ups (R10-R17)
REDIRECT_80="no"                   # http -> https redirect on port 80 (R02)

TI_FQDNS="api.abuseipdb.com www.virustotal.com otx.alienvault.com urlhaus-api.abuse.ch threatfox-api.abuse.ch mb-api.abuse.ch checkurl.phishtank.com cve.circl.lu"
MON_PORTS="22 80 443 3389"         # monitor up/down check (monitor.TCP_PORTS)
SCAN_PORTS="21 22 23 25 53 80 88 110 135 139 143 389 443 445 465 514 587 636 902 993 995 1433 1514 1521 2049 3128 3268 3306 3389 5432 5900 5985 6379 8006 8080 8443 9100 9200 10050 27017"
# ----------------------------------------------------------------------------------------------------

DRY="${DRY_RUN:-0}"
run() { if [ "$DRY" = "1" ]; then echo "ufw $*"; else ufw "$@" >/dev/null; fi; }
chunks() {  # ufw accepts at most 15 ports in one rule
  local -a p=($1); local i
  for ((i = 0; i < ${#p[@]}; i += 15)); do (IFS=,; echo "${p[*]:i:15}"); done
}
uniq_ports() { tr ' ' '\n' <<<"$*" | grep -E '^[0-9]+$' | sort -n -u | tr '\n' ' '; }
icmp_out() {  # ufw has no ICMP keyword: add echo-request lines to /etc/ufw/before.rules
  local net
  for net in $1; do
    local line="-A ufw-before-output -p icmp --icmp-type echo-request -d $net -m comment --comment portal-$2 -j ACCEPT"
    if [ "$DRY" = "1" ]; then echo "before.rules: $line"
    elif ! grep -qF -- "$line" /etc/ufw/before.rules; then sed -i "/^# don't delete the 'COMMIT' line/i $line" /etc/ufw/before.rules; fi
  done
}
ti_rules() {
  [ "$THREAT_INTEL" = "yes" ] || return 0
  if [ -n "$PROXY" ]; then
    run allow out from "$PORTAL_IP" to "${PROXY%%:*}" port "${PROXY##*:}" proto tcp comment "R20 threat-intel via proxy"
    return 0
  fi
  if [ "$DRY" != "1" ]; then  # drop yesterday's TI addresses, then add today's
    local n; for n in $(ufw status numbered | grep -F "R10-17" | sed -E 's/^\[ *([0-9]+)\].*/\1/' | sort -rn); do yes | ufw delete "$n" >/dev/null; done
  fi
  local h ip
  for h in $TI_FQDNS; do
    for ip in $(getent ahostsv4 "$h" | awk '{print $1}' | sort -u); do
      run allow out from "$PORTAL_IP" to "$ip" port 443 proto tcp comment "R10-17 TI $h"
    done
  done
}

if [ "${1:-}" = "--ti-only" ]; then ti_rules; [ "$DRY" = "1" ] || ufw reload >/dev/null; exit 0; fi
command -v ufw >/dev/null || { echo "ufw is not installed: sudo apt install -y ufw" >&2; exit 1; }

run default deny incoming
run default deny outgoing
run default deny routed

# inbound
for s in $SOC_LAN; do
  run allow in from "$s" to "$PORTAL_IP" port "$PORTAL_PORT" proto tcp comment "R01 portal UI + API"
  [ "$REDIRECT_80" = "yes" ] && run allow in from "$s" to "$PORTAL_IP" port 80 proto tcp comment "R02 http redirect"
done
for s in $ADMIN_PC; do run allow in from "$s" to "$PORTAL_IP" port 22 proto tcp comment "R03 admin SSH"; done

# basic services
for d in $DNS_INT; do
  run allow out from "$PORTAL_IP" to "$d" port 53 proto udp comment "R18 DNS"
  run allow out from "$PORTAL_IP" to "$d" port 53 proto tcp comment "R18 DNS"
done
for d in $NTP_INT; do run allow out from "$PORTAL_IP" to "$d" port 123 proto udp comment "R19 NTP"; done

# AI: on this server it is loopback only (ufw always allows lo); keep Ollama bound to 127.0.0.1
if [ -n "$AI_HOST" ]; then
  run allow out from "$PORTAL_IP" to "$AI_HOST" port "$AI_PORT" proto tcp comment "R21 local AI server"
fi

# systems monitor
mon=$(uniq_ports "$MON_PORTS $MON_EXTRA_PORTS")
svc=$(uniq_ports "$SCAN_PORTS $MON_EXTRA_PORTS")
for d in $MON_DEVICES; do   # includes 22 for browser SSH (R23)
  for c in $(chunks "$svc"); do run allow out from "$PORTAL_IP" to "$d" port "$c" proto tcp comment "R22+R26 monitor + services"; done
done
icmp_out "$MON_DEVICES" monitor
for d in $TRUSTED_NETS; do
  for c in $(chunks "$(uniq_ports "$SCAN_PORTS")"); do run allow out from "$PORTAL_IP" to "$d" port "$c" proto tcp comment "R24 network discovery"; done
done
icmp_out "$TRUSTED_NETS" scan

ti_rules

if [ "$DRY" = "1" ]; then echo "(dry run - nothing changed)"; exit 0; fi
ufw logging low >/dev/null
ufw --force enable >/dev/null
ufw reload >/dev/null
ufw status verbose
echo
echo "AI on this server: make sure it listens on 127.0.0.1 only, e.g. Ollama: OLLAMA_HOST=127.0.0.1:11434"
echo "Check: ss -ltnp | grep -E ':(${PORTAL_PORT}|${AI_PORT})\\b'   (AI must show 127.0.0.1, not 0.0.0.0)"
