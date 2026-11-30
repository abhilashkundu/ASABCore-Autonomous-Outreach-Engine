<p align="center">
  <img src="assets/banner.svg" alt="ASABCore Universal Outreach Engine" width="100%" />
</p>

<p align="center">
  <a href="https://asabcore.com"><img src="https://img.shields.io/badge/Official_Website-asabcore.com-00D2C4?style=flat&logo=safari&logoColor=07090e" alt="Official Website: asabcore.com" /></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python 3.8+" /></a>
  <a href="https://www.gnu.org/licenses/gpl-3.0"><img src="https://img.shields.io/badge/License-GPLv3-blue.svg" alt="License: GPL-3.0" /></a>
  <img src="https://img.shields.io/badge/Engine-Universal_SMTP%2FIMAP-cyan.svg" alt="Engine" />
  <a href="https://github.com/abhilashkundu/ASABCore-Autonomous-Outreach-Engine/discussions"><img src="https://img.shields.io/badge/Discussions-Active-purple.svg" alt="Discussions" /></a>
  <a href="https://github.com/abhilashkundu/ASABCore-Autonomous-Outreach-Engine/releases/tag/v7.5.1"><img src="https://img.shields.io/badge/Release-v7.5.1-brightgreen.svg" alt="Release v7.5.1" /></a>
  <img src="https://img.shields.io/badge/Deliverability-Grade_A+-emerald.svg" alt="Health" />
</p>

<p align="center">
  <strong>Autonomous, anti-bot email outreach engine with interactive terminal UI, universal provider support (Titan, Microsoft 365, Google Workspace, Yahoo, Zoho, cPanel, Custom), real-time DNS & domain reputation auditor, automated IMAP bounce harvesting, intelligent prospect reply intent classification, zero-dependency local web telemetry dashboard, and cross-platform continuous execution.</strong>
</p>

---

## 🌟 What's New in v7.5.1 (asabcore.com Ecosystem & Frictionless Folder Flow)

1. **`leads_list/` Default Intake Directory**: Drop any `.csv`, `.json`, or `.txt` lead documents into `leads_list/`. The engine automatically discovers and stages them on startup with zero CLI arguments needed.
2. **`leads_executed/` Automated Archival**: The moment a campaign completes its dispatch and bounce analysis, the engine automatically archives the file to `leads_executed/` with collision-safe timestamps, eliminating accidental re-dispatching.
3. **Official [asabcore.com](https://asabcore.com) Integration**: Deep branding synchronization across terminal banners, startup intro sequences, setup wizard, and localhost telemetry cockpit.
4. **Synced Web GUI Portal**: Direct `🌐 asabcore.com ↗` navigation button, real-time live telemetry footer, and enhanced responsive controls.
5. **Universal Python v7.5.1 Executable**: Upgraded standalone script `ASABCore_Universal_Outreach_Engine_v7.5.1.py` with refreshed integrity checks in `asabcore_brand_guard.py`.
6. **macOS Closed-Lid Auto-Dim & Adaptive Brightness Curve**: On MacBooks, closing the lid automatically fades screen brightness to 0% (backlight off) via a smooth cosine S-curve to maximize battery longevity during background outreach, while opening the lid smoothly brightens the display back to the user's saved preference. Includes failsafe exit restoration.

---

## 🌟 Key Innovations in v7.5.0 (Autonomous AI & Multi-Agent Intelligence Suite)

1. **Instant Webhook Alerts**: Asynchronously pushes real-time prospect engagement notifications to Slack, Discord, or webhook gateways the second an investor or client replies.
2. **AI First-Line Personalizer**: Integrates with local Ollama or OpenAI-compatible endpoints to generate tailored icebreakers per prospect without cloud vendor lock-in.
3. **Deterministic A/B Testing**: Splits subject lines and email bodies across leads with automatic variant tracking to measure open and reply rates.
4. **Pre-Dispatch DNS MX & Syntax Guard**: Verifies recipient domain mail exchange records locally before connecting to SMTP, catching invalid addresses and keeping bounce rates near zero.
5. **Recipient Timezone & Working Hours Scheduler**: Detects country and timezone offsets from international TLDs (.co.uk, .de, .in) and metadata to schedule dispatches during optimal working hours (09:00–17:00).
6. **Smart Reply Intent Classification**: Categorizes incoming replies into `HOT_INTERESTED`, `OBJECTION_TIMING`, `OUT_OF_OFFICE`, or `NOT_INTERESTED`, saving warm leads into `hot_leads.csv`.
7. **Autonomous Folder Watcher (`--watch`)**: Polls an incoming leads directory, automatically auditing, queueing, and dispatching newly dropped CSV/JSON/TXT files.
8. **Local Spam Score Heuristic Auditor**: Analyzes subjects and bodies for spam trigger patterns, capitalization density, and urgency signals to ensure inbox placement before sending.
9. **Cross-Platform Desktop & Audio Alerts**: Delivers native notifications and chimes across macOS (Notification Center via AppleScript), Windows (Toast balloons), and Linux (`notify-send`).
10. **Headless Background Service Installer (`--install-daemon`)**: Generates native background services for macOS (`LaunchAgents`), Linux (`systemd --user`), and Windows (`Startup`).
11. **Battery Safety Voltage Cutoff**: Continuously monitors laptop battery health; if running on battery below 15%, cleanly commits transaction journals, restores normal sleep, and pauses.
12. **Zero-Dependency Local Web Dashboard (`--dashboard`)**: Serves an executive telemetry dashboard on `http://localhost:8080` with zero external dependencies.
13. **Encrypted State at Rest (`--encrypt-state`)**: Hardens local `.outreach_state/` data with PBKDF2 key derivation (100,000 iterations) and authenticated CTR-HMAC encryption.
14. **Standalone ASABCore Brand Guard (`asabcore_brand_guard.py`)**: Standalone cryptographic anchor verifying brand integrity and authentic repository links before runtime execution.

---

## 🚀 Quick Start Guide

### 1. Zero-Setup Default Execution (Simply drop your leads and run)
```bash
git clone https://github.com/abhilashkundu/ASABCore-Autonomous-Outreach-Engine.git
cd ASABCore-Autonomous-Outreach-Engine

# Launch interactive terminal setup wizard
python3 ASABCore_Universal_Outreach_Engine_v7.5.1.py
```

### 2. CLI Modes & Telemetry Flags
```bash
# Launch Zero-Dependency Web Dashboard on http://localhost:8080
python3 ASABCore_Universal_Outreach_Engine_v7.5.1.py --dashboard

# Run in Autonomous Folder Watcher mode
python3 ASABCore_Universal_Outreach_Engine_v7.5.1.py --watch ./incoming_leads

# Run comprehensive system performance, deliverability & security self-audit
python3 ASABCore_Universal_Outreach_Engine_v7.5.1.py --audit

# Install persistent headless background service
python3 ASABCore_Universal_Outreach_Engine_v7.5.1.py --install-daemon

# Encrypt / Decrypt local state files at rest
python3 ASABCore_Universal_Outreach_Engine_v7.5.1.py --encrypt-state
python3 ASABCore_Universal_Outreach_Engine_v7.5.1.py --decrypt-state

# Check for updates or auto-upgrade from GitHub Releases
python3 ASABCore_Universal_Outreach_Engine_v7.5.1.py --check-update
python3 ASABCore_Universal_Outreach_Engine_v7.5.1.py --update
```

### 3. AI Agent & Local Model Configuration (Optional)
```bash
# Profile host hardware and get recommended local model
python3 ASABCore_Universal_Outreach_Engine_v7.5.1.py --hw-profile

# Run with Local Ollama (auto-pull model with explicit user consent)
python3 ASABCore_Universal_Outreach_Engine_v7.5.1.py --ai-provider ollama --ai-model llama3.2:3b --auto-pull-model

# Run with Cloud Anthropic Claude 3.5 Haiku (Token-Optimized)
export ANTHROPIC_API_KEY="sk-ant-..."
python3 ASABCore_Universal_Outreach_Engine_v7.5.1.py --ai-provider anthropic --ai-model claude-3-5-haiku-latest

# Run with Stdio CLI Agent (Claude Code or local terminal binary)
python3 ASABCore_Universal_Outreach_Engine_v7.5.1.py --ai-provider stdio --ai-stdio "claude"
```

---

---

## 📂 Autonomous Leads Workflow (`leads_list` & `leads_executed`)

Starting in **v7.5.1**, organizing and executing outreach campaigns is completely frictionless:

```
ASABCore-Autonomous-Outreach-Engine/
├── leads_list/              <-- 📥 Drop incoming lead files here (.csv, .json, .txt)
│   └── Q4_investors.csv
├── leads_executed/          <-- 📦 Completed campaigns are automatically moved here
│   └── Q3_investors_executed.csv
├── examples/                <-- 🧪 Sample data schemas (.csv, .json, .txt)
├── .outreach_state/         <-- 🛡️ Hidden deduplication, journals & suppression lists
├── asabcore_brand_guard.py  <-- 🔒 Cryptographic integrity anchor
└── ASABCore_Universal_Outreach_Engine_v7.5.1.py
```

- **Default Search Directory**: When you run the engine without flags, it scans `leads_list/` first. If no files are present, it gracefully falls back to the current root directory.
- **Automated Lifecycle Archival**: The second a lead file finishes dispatch and post-batch IMAP harvesting, the engine safely moves the file from `leads_list/` into `leads_executed/`.
- **Zero Accidental Re-Sends**: Moving completed files out of the intake folder ensures pristine batch isolation and clean project folders.

---

## 📂 Supported Lead Data Formats

The engine automatically identifies and extracts recipient addresses from arbitrary schemas:
- **CSV**: Standard comma-separated files (`examples/leads_sample.csv`).
- **JSON**: Array of objects or dictionary mappings (`examples/leads_sample.json`).
- **TXT**: Structured multi-record blocks with delimiter support (`examples/leads_sample.txt`).

Only `to`/`email`, `subject`, and `body` drive dispatch; all additional columns (`company`, `role`, `funding_stage`) are preserved as template variables and logged to CRM transaction journals.

---

## 🔒 Security, Permissions & Privacy

For full details on system permissions requested across macOS, Windows, and Linux, consult [PERMISSIONS.md](PERMISSIONS.md).

- **Zero Plaintext Credential Storage**: Passwords and App Passwords are input silently via `getpass` and never written to disk.
- **Local Loopback Only**: Web telemetry runs exclusively on `127.0.0.1`.
- **Anti-Spam & Deliverability Compliance**: Adheres to strict SPF/DKIM/DMARC standards, pre-dispatch MX verification, and automatic recipient opt-out suppression.

---

---

## 🌐 ASABCore Systems & Official Portal

- **Official Portal**: [asabcore.com](https://asabcore.com) — Enterprise Procedural 3D SOP Simulations & Autonomous Systems.
- **GitHub Releases**: [Latest Release v7.5.1](https://github.com/abhilashkundu/ASABCore-Autonomous-Outreach-Engine/releases)
- **Discussions**: [Community Discussions](https://github.com/abhilashkundu/ASABCore-Autonomous-Outreach-Engine/discussions)

## 📜 License

Distributed under the **GNU General Public License v3.0**. See `LICENSE` for details.  
**ASABCore Systems** • [asabcore.com](https://asabcore.com) • Empowering Autonomous Enterprise Systems.  
Copyright © 2026 ASABCore Systems.
