# VAPT Toolkit integration

The **Toolkit Scan** tab in Vulnerability Assessment drives the open-source
security tools from `install_tools.sh` against a scope you are **authorised** to
test, normalises every tool's output into one finding schema, and builds a
branded report (HTML + PDF) mapped to **OWASP WSTG / MASTG** and **CIS**.

It is fully gated: nothing runs without a confirmed scope and written
authorization, and only VA / recon / web and network-infra tools are executed by
the portal. Exploit, password, wireless, AD and post-exploitation tools are
**advisory only** — listed with manual guidance, never fired by the portal.

## How it fits together

| Piece | File |
|---|---|
| Declarative catalog (add a tool = add an entry, no code) | `vapt/tools/tools.yaml` |
| Catalog loader + readiness check (stdlib only) | `vapt/tools/registry.py` |
| Authorization gate (scope + written-auth, per-target) | `vapt/tools/authorization.py` |
| Scope-gated runner (raw logs + normalized findings) | `vapt/tools/runner.py` |
| Per-tool output → common schema | `vapt/tools/parsers.py` |
| OWASP/CIS HTML report | `vapt/report/html_generator.py` |
| Coverage + authorization in the PDF | `vapt/report/pdf_generator.py` |
| API: `GET /api/vapt/tools`, `POST /api/vapt/toolscan` | `vapt_api.py` |

### Intrusiveness classes (`mode` in tools.yaml)

| mode | meaning | run by portal? |
|---|---|---|
| `passive` | read-only recon / fingerprint | yes |
| `active` | web / VA (sends many requests) | yes (with authorization) |
| `network` | infra probes (ssh/snmp/smb) | yes (with authorization) |
| `advisory` | exploit / password / wireless / AD / SAST / host | **no — manual, operator-driven** |

### Adding a new tool

Add one entry to `vapt/tools/tools.yaml` with its `check`, `run` template
(placeholders `{url} {host} {target} {outfile} {wordlist}`), a `parser` from
`parsers.py`, and its `owasp` / `cis` mapping. No code change is needed. For a
new output format, add a parser function to `parsers.py` and reference it.

## Reports

Every assessment offers **View/Download PDF**, **View/Download HTML** and
**JSON**. The HTML and PDF both show:
- the scope and written-authorization record,
- tool coverage: what ran, what was skipped (not installed), what is advisory,
- findings grouped by OWASP (and CIS mapping per finding).

Raw tool output is kept per assessment under `data/vapt/logs/<id>/` for evidence.

## Authorization (mandatory)

A toolkit scan is refused unless **all** of these are present:
- at least one target in scope,
- assessor name, client / system owner, and a written-authorization reference,
- the "I hold written authorization" confirmation.

Each target is re-checked against the scope immediately before every tool runs,
so a tool can never touch a host outside the agreed scope. Every scan is written
to the audit log with the scope and who authorised it.

---

## Server setup (what to do on the server)

The portal uses whichever tools are installed; missing ones are skipped and noted
in the report. To enable the active tools:

1. **Install the toolkit (Kali / Ubuntu):**
   ```bash
   cd ai-agent/vapt
   sudo ./install_tools.sh            # installs recon/scan/web/net + more, verifies each
   sudo ./install_tools.sh --check    # only report what is present / missing
   sudo ./install_tools.sh --only web # one category at a time
   sudo ./install_tools.sh --update   # update tools + nuclei templates
   ```
   Go-based tools (subfinder, httpx, nuclei, ffuf) install to `~/go/bin` — make
   sure that and `~/.local/bin` are on the service user's `PATH`.

2. **Check readiness in the portal:** open **Vulnerability Assessment → Toolkit
   Scan**. The right-hand panel shows green for installed tools. The counter
   reads e.g. `18/22 tools installed`.

3. **Allow the traffic the tools need.** The scanner connects to the targets you
   enter. On an offline install, an administrator enables public targets in
   **Settings** (or keep it LAN-only). Content-discovery (ffuf) needs a wordlist
   (SecLists / dirb) on the server.

4. **Run a scan:** enter the scope, assessor, client and written-authorization
   reference, tick the authorization box, pick the categories, and run.

### Recommended steps / good practice

- **Keep scope tight and written.** Put only hosts you have signed approval for;
  the portal blocks anything else.
- **Start passive, then active.** Run recon first, confirm the discovered hosts
  are in scope, then enable the web/VA categories.
- **Run as a low-privilege service user**, not root, except tools that genuinely
  need raw sockets (nmap SYN scan). Prefer a dedicated assessment VM/Kali.
- **Update templates regularly** (`install_tools.sh --update`) so nuclei and
  trivy databases are current.
- **Advisory tools are manual.** Exploitation, password cracking, wireless and
  AD testing are operator-driven in a live engagement and are never automated
  here — the report lists them with guidance so they are not forgotten.
- **Archive the evidence.** Keep `data/vapt/logs/<id>/` and the HTML/PDF report
  with the engagement file; they record exactly what ran and under whose
  authorization.
