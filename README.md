<p align="center">
  <img src="assets/banner.svg" alt="ASABCore Universal Outreach Engine" width="100%" />
</p>

<p align="center">
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python 3.8+" /></a>
  <a href="https://www.gnu.org/licenses/gpl-3.0"><img src="https://img.shields.io/badge/License-GPLv3-blue.svg" alt="License: GPL-3.0" /></a>
  <img src="https://img.shields.io/badge/Engine-Universal_SMTP%2FIMAP-cyan.svg" alt="Engine" />
  <a href="https://github.com/abhilashkundu/ASABCore-Autonomous-Outreach-Engine/discussions"><img src="https://img.shields.io/badge/Discussions-Active-purple.svg" alt="Discussions" /></a>
  <a href="https://github.com/abhilashkundu/ASABCore-Autonomous-Outreach-Engine/releases/tag/v7.5.0"><img src="https://img.shields.io/badge/Release-v7.5.0-brightgreen.svg" alt="Release v7.0.0" /></a>
  <img src="https://img.shields.io/badge/Deliverability-Grade_A+-emerald.svg" alt="Health" />
</p>

<p align="center">
  <strong>Autonomous, anti-bot email outreach engine with interactive terminal UI, universal provider support (Titan, Microsoft 365, Google Workspace, Yahoo, Zoho, cPanel, Custom), real-time DNS & domain reputation auditor, automated IMAP bounce harvesting, intelligent prospect reply intent classification, zero-dependency local web telemetry dashboard, and cross-platform continuous execution.</strong>
</p>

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
python3 ASABCore_Universal_Outreach_Engine_v7.5.py
```

### 2. CLI Modes & Telemetry Flags
```bash
# Launch Zero-Dependency Web Dashboard on http://localhost:8080
python3 ASABCore_Universal_Outreach_Engine_v7.5.py --dashboard

# Run in Autonomous Folder Watcher mode
python3 ASABCore_Universal_Outreach_Engine_v7.5.py --watch ./incoming_leads

# Run comprehensive system performance, deliverability & security self-audit
python3 ASABCore_Universal_Outreach_Engine_v7.5.py --audit

# Install persistent headless background service
python3 ASABCore_Universal_Outreach_Engine_v7.5.py --install-daemon

# Encrypt / Decrypt local state files at rest
python3 ASABCore_Universal_Outreach_Engine_v7.5.py --encrypt-state
python3 ASABCore_Universal_Outreach_Engine_v7.5.py --decrypt-state

# Check for updates or auto-upgrade from GitHub Releases
python3 ASABCore_Universal_Outreach_Engine_v7.5.py --check-update
python3 ASABCore_Universal_Outreach_Engine_v7.5.py --update
```

### 3. AI Agent & Local Model Configuration (Optional)
```bash
# Profile host hardware and get recommended local model
python3 ASABCore_Universal_Outreach_Engine_v7.5.py --hw-profile

# Run with Local Ollama (auto-pull model with explicit user consent)
python3 ASABCore_Universal_Outreach_Engine_v7.5.py --ai-provider ollama --ai-model llama3.2:3b --auto-pull-model

# Run with Cloud Anthropic Claude 3.5 Haiku (Token-Optimized)
export ANTHROPIC_API_KEY="sk-ant-..."
python3 ASABCore_Universal_Outreach_Engine_v7.5.py --ai-provider anthropic --ai-model claude-3-5-haiku-latest

# Run with Stdio CLI Agent (Claude Code or local terminal binary)
python3 ASABCore_Universal_Outreach_Engine_v7.5.py --ai-provider stdio --ai-stdio "claude"
```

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

## 📜 License

Distributed under the **GNU General Public License v3.0**. See `LICENSE` for details.  
Copyright © 2026 ASABCore Systems.
