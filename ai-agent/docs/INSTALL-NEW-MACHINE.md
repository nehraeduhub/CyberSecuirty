# Fresh install on a new machine (with the local AI)

This sets up AI Guardians SOC from the start on a new computer: the portal, the local AI and the Vulnerability
Assessment (VA / VAPT) tools. The analysis, reports and hunting run **offline** on the rules engine. The AI is optional:
it powers 🤖 AI review, AI Analyst and AI answers, and it also runs on this machine.

**Order:** 1 check the machine → 2 software → 3 AI → 4 VAPT tools (optional) → 5 start → 6 first-time setup → 7 check.

Allow about 30 minutes. Most of it is the one-time model download.

## 1. What the machine needs

| | Minimum | Recommended |
|---|---|---|
| OS | Windows 10 / 11 (64-bit), or Ubuntu 22.04+ | Windows 11 or Ubuntu 24.04 |
| RAM | 8 GB (portal + a 3B model) | 16 GB or more (7B / 8B model) |
| Disk | 20 GB free | 50 GB+ (uploaded logs, cases and models) |
| GPU | not needed | NVIDIA with 6 GB+ VRAM makes the AI several times faster |

Internet is needed **only during the install** (Python packages and the model). After that the portal runs offline.

## 2. Windows: install the software

1. **Python 3.12.** Download it from python.org (Downloads → Windows). In the installer, tick **"Add python.exe to PATH"**,
   then click *Install Now*. Check it in a new Command Prompt: `python --version`.
2. **Git.** Download it from git-scm.com and keep the default options. Check it: `git --version`.
3. **Get the portal.** Open a Command Prompt:
   ```bat
   cd C:\
   git clone -b ccr-f9d079b8-tuwqea https://github.com/nehraeduhub/CyberSecuirty.git
   cd C:\CyberSecuirty\ai-agent
   ```
   No Git, or no internet on that machine? Copy the `ai-agent` folder from the old machine instead, on a USB drive.
4. **Python libraries for PDF reports, the logo, PDFs and Sigma rules:**
   ```bat
   python -m pip install --upgrade pip
   python -m pip install reportlab pillow pypdf pyyaml
   ```
5. **OCR for scanned PDFs and photos (optional).** Install Tesseract OCR for Windows (the UB Mannheim build) and tick
   *Hindi* under "Additional language data". Add `C:\Program Files\Tesseract-OCR` to PATH. Restart the portal afterwards.
6. **Vulnerability Assessment tools (optional).** The VA tab works without them (built-in checks, port scan, DNS, PT
   probes, Config Audit). On Windows, install **Nmap** from nmap.org (keep *Add to PATH* and *Npcap* ticked) for service
   detection. `python -m pip install dnspython` is optional (a built-in DNS client is used otherwise). The other Kali
   tools (nikto, nuclei, sqlmap…) are Linux tools: for the full kit, run the portal on Ubuntu / Kali (section 8).

## 3. Windows: install the AI platform (pick one)

### Option A: Ollama (recommended, used by `start.bat`)

1. Download and install Ollama for Windows from ollama.com. It runs in the background (llama icon in the tray).
2. Download a model once. Pick it by RAM:
   ```bat
   ollama pull qwen2.5:3b        & REM  8 GB RAM, fast
   ollama pull dolphin3          & REM 16 GB RAM, best quality / speed balance
   ollama pull qwen3:30b-a3b     & REM 32 GB+ RAM, best quality
   ```
3. Check it: `ollama list` shows the model, and http://127.0.0.1:11434 says "Ollama is running".

### Option B: LM Studio

1. Install LM Studio from lmstudio.ai, search for and download a model (for example *Qwen2.5 7B Instruct*, Q4_K_M).
2. Open the **Developer** tab, load the model and click **Start Server** (port 1234).
3. Tell the portal to use it. Create `C:\CyberSecuirty\ai-agent\config.json`, or edit it if it exists:
   ```json
   { "provider": "openai", "base_url": "http://127.0.0.1:1234/v1", "model": "" }
   ```
   An empty `model` uses the first model the server reports.

## 4. Start the portal

```bat
cd C:\CyberSecuirty\ai-agent
start.bat
```

`start.bat` checks Python, starts Ollama if it is installed, and downloads `dolphin-phi` if no model exists yet. It then
starts the portal and opens **http://127.0.0.1:8787**.

To have it start with Windows, put a shortcut to `start.bat` in `shell:startup` (Win+R → `shell:startup`).

The bottom of the left sidebar should say **AI online · ollama** (or openai for LM Studio). Pick the model from the
drop-down there.

## 5. First-time setup in the portal

1. **Create the administrator.** Go to **Users & access** → **+ New user**, role *Administrator*. From then on, everybody
   signs in with their own user name and password.
2. **Branding (Tech Guardians and the logo).** Go to **Users & access** → **Open Branding**, or **Branding** in the
   sidebar.
   - Set the organisation name (**Tech Guardians**) and the application name.
   - Upload the logo (PNG or JPEG, a square image of 256 px or more looks best).
   - Set the colours, report header / footer, and classification.

   The logo then appears on every page, on every report, and on the attack-map picture.
3. **Trusted Networks.** Add your own LAN ranges, servers and DCs. Addresses in Trusted Networks never show up as
   suspicious or malicious.
4. **Downloads.** Under **Users & access → File downloads**, the default is *Off*. Administrators can still download the
   reports the portal generates (PDF, attack-map PNG, case study and so on) and every CSV export (Threat Hunting
   results, Trusted Networks, Systems Monitor devices, case register). Under **CSV exports** an administrator can also
   allow CSV downloads for users with the *download* privilege, or for everyone signed in.
5. **Vulnerability Assessment.** Analysts and administrators have the **vapt** privilege; viewers can only read the
   results. Under **Settings**, *Vulnerability Assessment may scan public targets* is on by default. Switch it off if
   only machines on your LAN may be scanned. Open **Vulnerability Assessment → Kit Readiness** to see which tools were found.
6. **Check the AI.** Open **Log Analysis**, run a sample (for example *auth.log*), then press **🤖 AI review**.

### Check that everything works

| Check | Expected |
|---|---|
| Sidebar bottom | **AI online · ollama** (or openai) |
| Log Analysis → sample *auth.log* | findings appear; **🤖 AI review** answers |
| Reports → PDF | a PDF with your logo (needs reportlab) |
| Vulnerability Assessment → Config Audit → paste a router config, tick authorisation | a report with findings in seconds |
| Vulnerability Assessment → Web / Network Scan → a test server on your LAN, tick authorisation | progress log, then the report and **View PDF** |
| Vulnerability Assessment → Kit Readiness | the tools you installed are green |

## 6. Moving your data from the old machine (optional)

Stop the portal on both machines, then copy these from the old `ai-agent` folder into the new one:

| Copy | What it holds |
|---|---|
| `data\` | History, VA / VAPT assessments (`data\vapt`), cases, Case Builder builds, Endpoint Activity collections, hunting store, Knowledge Library uploads and packs, users, audit log |
| `config.json` | Server settings (AI, port, downloads) |
| `config\branding.json`, `config\trusted_assets.json`, the logo in `assets\branding\` | Branding and Trusted Networks |

These hold private case data. **Never commit them to Git or upload them anywhere.** Copy them only by USB or the LAN.

## 7. Using it from other computers on the LAN (optional)

1. In `config.json`, set `"host": "0.0.0.0"` (or this machine's IP address), then restart.
2. Allow inbound TCP **8787** in Windows Defender Firewall, for your LAN subnet only:
   ```bat
   netsh advfirewall firewall add rule name="TG SOC portal" dir=in action=allow protocol=TCP localport=8787 remoteip=10.0.0.0/8
   ```
   Replace `10.0.0.0/8` with your LAN range.
3. Others open `http://<this-machine-IP>:8787` and sign in with their own account. Keep Ollama on 127.0.0.1: only the
   portal talks to it.

## 8. Linux (Ubuntu) in short

```bash
sudo apt update && sudo apt install -y git python3 python3-pip
git clone -b ccr-f9d079b8-tuwqea https://github.com/nehraeduhub/CyberSecuirty.git
cd CyberSecuirty/ai-agent
sudo ./scripts/install-tools.sh            # ReportLab, Pillow, PyYAML, Tesseract OCR (eng+hin), Poppler
curl -fsSL https://ollama.com/install.sh | sh
ollama pull dolphin3
sudo ./vapt/install-vapt-kit.sh            # optional: VAPT kit (nmap, nikto, nuclei, sqlmap, ffuf, gobuster…)
                                           # add --full for OpenVAS/GVM and MobSF (heavy)
./start.sh
```

For a service that starts at boot, HTTPS and the host firewall, see `docs/LINUX-GUIDE.md` and
`scripts/setup-linux.sh`.

## 9. Updating later

```bat
cd C:\CyberSecuirty\ai-agent
git pull origin ccr-f9d079b8-tuwqea
```

Restart `start.bat`, then press Ctrl+F5 in the browser. Your `data\`, `config.json` and `config\*.json` are not
touched by an update.

## Troubleshooting

| You see | Do this |
|---|---|
| `python` is not recognised | Reinstall Python with "Add python.exe to PATH" ticked, then open a new Command Prompt |
| Sidebar says **AI offline** | Start Ollama (tray icon) or LM Studio's server. Check `ollama list`, and for LM Studio check `base_url` in `config.json` |
| AI answers are very slow | Use a smaller model (`qwen2.5:3b`), or a machine with an NVIDIA GPU |
| "PDF reports need reportlab" | `python -m pip install reportlab`, then restart |
| Port 8787 is in use | Set `"port": 8788` in `config.json` |
| VA: "… is on the internet. Offline mode allows only …" | An administrator switches on *Vulnerability Assessment may scan public targets* in Settings, or scan a LAN target |
| VA: "… does not resolve from this machine" | Check the host name / DNS on the portal server, or enter the IP address |
| VA: Kit Readiness shows tools missing | Optional. On Ubuntu / Kali run `sudo ./vapt/install-vapt-kit.sh`, then restart the portal |
| Scanned PDFs show no text | Install Tesseract (step 2.5) and restart. The Case Builder shows "OCR: Tesseract" when it is found |
