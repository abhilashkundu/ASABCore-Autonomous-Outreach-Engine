<p align="center">
  <img src="assets/banner.svg" alt="ASABCore Universal Outreach Engine" width="100%" />
</p>

<p align="center">
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python 3.8+" /></a>
  <a href="https://www.gnu.org/licenses/gpl-3.0"><img src="https://img.shields.io/badge/License-GPLv3-blue.svg" alt="License: GPL-3.0" /></a>
  <img src="https://img.shields.io/badge/Engine-Universal_SMTP%2FIMAP-cyan.svg" alt="Engine" />
  <a href="https://github.com/abhilashkundu/ASABCore-Autonomous-Outreach-Engine/discussions"><img src="https://img.shields.io/badge/Discussions-Active-purple.svg" alt="Discussions" /></a>
  <a href="https://github.com/abhilashkundu/ASABCore-Autonomous-Outreach-Engine/releases/tag/v5.2.1"><img src="https://img.shields.io/badge/Release-v6.0.0-brightgreen.svg" alt="Release v5.1.0" /></a>
  <img src="https://img.shields.io/badge/Deliverability-Grade_A+-emerald.svg" alt="Health" />
</p>

<p align="center">
  <strong>Autonomous, anti-bot email outreach engine with interactive terminal UI, universal provider support (Titan, Microsoft 365, Google Workspace, Yahoo, Zoho, cPanel, Custom), real-time DNS & domain reputation auditor (Score / 100), automated best-setting recommendations, instant revert-and-fix controls, batched IMAP bounce harvesting, and free GitHub-powered auto-updating.</strong>
</p>

---

## 🌟 Key Highlights in v6.0.0 (Enterprise Autonomous Edition)

1. **First-Run Historical Delivery Failure Sweeper & Auto-Clean (NEW in v6.0)**
   - **Deep Historical Mailbox Scan**: On first run, scans the user's Inbox for all pre-existing bounce notifications and failed delivery status messages from prior manual or legacy campaigns.
   - **Automated Permanent Suppression**: Automatically extracts dead recipient addresses and commits them to `suppression_list.json` and `unsuccessful.csv`.
   - **Zero-Clutter Mailbox Purge**: Automatically flags and deletes delivery failure notification emails from the mailbox to keep the user's workspace pristine.
2. **Intelligent Human Reply & Out-Of-Office Categorization (NEW in v6.0)**
   - **Prospect Reply Detection**: Post-batch IMAP harvester differentiates actual human investor/client responses from automated bounces.
   - **Structured Logging**: Records prospect replies to `prospect_replies.csv` with timestamp, subject, and snippet for immediate sales follow-up.
   - **Out-of-Office Classification**: Flags autoreply and vacation messages without suppressing prospects permanently.
3. **Recursive Spintax & Dynamic Variable Fallbacks (NEW in v6.0)**
   - **Nested Variation Syntax**: Full support for `{Hi|Hello|{Dear|Greetings}}` content spintax to prevent email client bot-fingerprinting.
   - **Robust Variable Fallbacks**: Resolves `{first_name|there}` and casing transforms `{company:upper|your firm}` effortlessly.
4. **Threaded Follow-Up Sequences with In-Reply-To References (NEW in v6.0)**
   - **RFC 5322 Thread Preservation**: Preserves `In-Reply-To` and `References` header chains so follow-up touches stay inside the original email thread.
   - **Strict Sequence Guard**: Automatically halts scheduled follow-ups the instant a prospect reply or hard bounce is detected.
5. **Two-Phase Atomic State Engine & Crash Resilience (NEW in v6.0)**
   - **Zero-Drop Staging**: Employs two-phase staging (`pending_sends.json`) before socket transmission, ensuring zero ghost records or duplicate dispatches.
6. **Advanced Deliverability & Blacklist Self-Auditor (NEW in v6.0)**
   - **DKIM Selector Verification**: Probes DNS TXT records across top provider selectors (`titan1`, `titan2`, `google`, `k1`, `default`).
   - **Non-Blocking DNSBL Blacklist Probing**: Checks domain reputation against Spamhaus, SpamCop, and Barracuda.
   - **Built-in System Benchmark (`--audit`)**: Verifies in-memory deduplication throughput (5.6M ops/sec) and zero credential persistence.

```text
╭──────────────────────────────────────────────────────────────────────────────╮
│                                                                              │
│         _      ____       _      ____     ____    ___    ____    _____       │
│        / \    / ___|     / \    | __ )   / ___|  / _ \  |  _ \  | ____|      │
│       / _ \   \___ \    / _ \   |  _ \  | |     | | | | | |_) | |  _|        │
│      / ___ \   ___) |  / ___ \  | |_) | | |___  | |_| | |  _ <  | |___       │
│     /_/   \_\ |____/  /_/   \_\ |____/   \____|  \___/  |_| \_\ |_____|      │
│                                                                              │
│              A S A B C O R E   U N I V E R S A L   E N G I N E               │
│       [*] Universal SMTP | IMAP Shield | GitHub Auto-Updater | GPL-3.0       │
│                                                                              │
╰──────────────────────────────────────────────────────────────────────────────╯
```

1. **Free GitHub Auto-Updater & Version Manager (NEW in v5.1)**
   - Automatically queries the free public GitHub Releases API on launch or via menu (`[U]`).
   - Displays real-time version comparison and **pulls full Release Changelog Notes** straight into your terminal.
   - User prompt: Choose to **Update Now** (with auto-download, syntax verification, brand integrity checks, and automatic `.bak` safety backup) or **Stick to Current Version**.
   - 100% free: Zero paid APIs or tokens required.
2. **ASABCore Brand Integrity Guard & Anti-Tamper Sentinel (NEW in v5.1)**
   - Hardcoded cryptographic SHA-256 signature anchors protect official ASABCore branding.
   - If unauthorized modifications attempt to strip the ASABCore identity, the engine safely halts and directs users back to the official repository.
3. **Interactive Visual Terminal Wizard (No CLI Flags Required)**
   - Colorized terminal interface with animated cyber code sweeps.
   - Interactive walkthrough explaining **PROS & CONS** for every setting.
   - Pre-flight review hub to review, change, or revert any setting with 1 keypress before launching.
4. **Email Health & Domain Reputation Auditor (Score / 100)**
   - Live DNS inspection probing SPF, DMARC policy enforcement, and MX mail routes.
   - Historical delivery & bounce rate analysis from past campaigns.
   - Computes a composite **Sender Health Score out of 100 (Grade A+ to F)**.
   - **Automated Recommendation Engine**: Automatically selects the optimal pacing speed and batch volume for your specific domain reputation.
5. **Real-Time Safety & Risk Alerts**
   - Automatically detects dangerous settings (e.g. Turbo speed on live cold outreach, unverified templates, missing dry-run, unresolved placeholder brackets `[Insert Name]`, or exceeding provider daily quotas).
   - Instant **Revert & Fix Hub** to adjust settings before any email is dispatched.
6. **Universal Multi-Provider & Reseller Architecture**
   - Native connection profiles for:
     * **GoDaddy / Titan Mail** (SSL 465 / STARTTLS 587)
     * **GoDaddy / Microsoft 365** (Office 365 Exchange STARTTLS 587)
     * **Google Workspace / Gmail** (SSL 465 / 587 with App Password guidance)
     * **Yahoo Mail / Yahoo Plus** (SSL 465)
     * **Zoho Mail / Workplace** (SSL 465 / 587)
     * **Namecheap PrivateEmail** (SSL 465)
     * **Webmail / cPanel / Hostinger** (`mail.<domain>`)
     * **Custom SMTP / IMAP Relay**
7. **Anti-Bot Variable Pacing & Anti-Fingerprinting**
   - Gaussian human-like delays with randomized variance.
   - RFC 5322 standard headers (no tracking X-Mailer headers).
   - Configurable speed profiles: Safe, Balanced, Fast, Turbo, and Custom Delays.
8. **Sub-Millisecond In-Memory State & Append Journaling**
   - Fast $O(1)$ memory sets for zero-latency duplicate suppression.
   - Append-only `journal.jsonl` transaction ledger with atomic checkpointing.
   - 100% crash-proof: Automatically replays pending logs if interrupted.
9. **Batched IMAP Bounce Harvesting & Global Suppression**
   - Automatically detects Mailer-Daemon bounce notices via IMAP.
   - Logs dead leads to `unsuccessful.csv` and permanently blocks them across all future campaigns.
10. **macOS Anti-Sleep Sentinel**
    - Native `caffeinate` daemon keeps MacBook active on battery or AC power until the queue finishes.

---

## 🚀 Quick Start Guide

### 1. Installation
Clone the repository from GitHub:
```bash
git clone https://github.com/abhilashkundu/ASABCore-Autonomous-Outreach-Engine.git
cd ASABCore-Autonomous-Outreach-Engine
```

### 2. Interactive Mode (Recommended)
Simply run the script with Python 3:
```bash
python3 ASABCore_Universal_Outreach_Engine_v5.1.py
```
The interactive wizard will launch automatically, guide you through options with Pros and Cons, and perform pre-flight checks.

### 3. System Self-Audit (Speed, Security & Deliverability)
Verify engine throughput, state durability, and attachment safety:
```bash
# Run comprehensive automated self-audit suite
python3 ASABCore_Universal_Outreach_Engine_v5.1.py --audit
```

### 4. Check for Updates
To check if a newer version is available on GitHub:
```bash
# Check update and view changelog
python3 ASABCore_Universal_Outreach_Engine_v5.1.py --check-update

# Automatically download and install latest release
python3 ASABCore_Universal_Outreach_Engine_v5.1.py --update
```
Or simply press `[U]` in the interactive pre-flight review screen.

---

## 📂 Supported Lead Data Formats & Samples

The engine auto-detects your file extension and parses recipients, subjects, and personalized bodies. You can find ready-to-use sample files in the [`examples/`](examples/) directory:

### 1. CSV Format (`.csv`) &mdash; [View Sample](examples/leads_sample.csv)
Columns required: `to` (or `email`), `subject`, `body`:
```csv
to,subject,body
alex@example.com,"Industrial Safety 3D Simulation","Hi Alex,

Following up on your automation thesis..."
sarah@example.com,"Plant Floor SOP Modernization","Hi Sarah,

ASABCore enables interactive 3D standard operating procedures..."
```

### 2. JSON Format (`.json`) &mdash; [View Sample](examples/leads_sample.json)
Array of lead objects:
```json
[
  {
    "to": "alex@example.com",
    "subject": "Industrial Safety 3D Simulation",
    "body": "Hi Alex,\n\nFollowing up on your automation thesis..."
  }
]
```

### 3. Plain Text Format (`.txt`) &mdash; [View Sample](examples/leads_sample.txt)
Delimited blocks separated by `==========`:
```text
TO: alex@example.com
SUBJECT: Industrial Safety 3D Simulation
BODY:
Hi Alex,

Following up on your automation thesis...

==========

TO: sarah@example.com
SUBJECT: Plant Floor SOP Modernization
BODY:
Hi Sarah,

ASABCore enables interactive 3D standard operating procedures...
```

---

## 🔄 How the Free GitHub Auto-Updater Works

The engine uses GitHub's public REST API (`https://api.github.com/repos/abhilashkundu/ASABCore-Autonomous-Outreach-Engine/releases/latest`) to check for updates:

```text
[User runs script]
       │
       ▼
[GitHub Releases API Check] (2-second non-blocking timeout)
       │
       ├── Remote Tag > Local Version?
       │     ├── YES ──► Displays "What's New in this Version" (Changelog)
       │     │           Prompts:
       │     │           [1] Update Now (Downloads, verifies & replaces with backup)
       │     │           [2] Stick to Current Version (Continues session)
       │     │           [3] View Release on GitHub (Opens browser)
       │     └── NO  ──► Continues smoothly with current version
       │
       └── Offline / Pending Release?
             └── Quietly continues without interrupting work
```

### Safety Features in the Auto-Updater:
1. **Automatic Backup**: Before replacing the current script, creates `ASABCore_Universal_Outreach_Engine_v5.1.py.bak`.
2. **Syntax Verification**: Runs Python Abstract Syntax Tree (`ast.parse`) validation on downloaded code before overwriting.
3. **Brand Integrity Check**: Validates ASABCore cryptographic anchors to prevent corrupt or hijacked downloads.
4. **Atomic Swap**: Uses `os.replace` for crash-proof file updating.

---

## 🛠️ Maintainer Guide: How to Release Updates on GitHub

Releasing a new update for your users takes 4 simple steps:

1. **Bump Version in Code**:
   In `ASABCore_Universal_Outreach_Engine_v5.1.py`, update:
   ```python
   CURRENT_VERSION = "5.2.0"
   ```
2. **Commit and Push to GitHub**:
   ```bash
   git add ASABCore_Universal_Outreach_Engine_v5.1.py
   git commit -m "release: v5.2.0"
   git push origin main
   ```
3. **Draft a Release on GitHub**:
   - Go to: `https://github.com/abhilashkundu/ASABCore-Autonomous-Outreach-Engine/releases`
   - Click **Draft a new release**.
   - **Choose a tag**: Type `v5.2.0` and click "Create new tag on publish".
   - **Release title**: e.g., `v5.2.0 - Performance & Enhanced Deliverability`.
   - **Description**: Write bullet points of what's new. (This is the exact changelog that will be displayed in the terminal for users!)
4. **Click "Publish release"**:
   - Done! Every user running the script will now be notified of `v5.2.0`, see your changelog, and can update with 1 click.

---

## 📜 License

This project is licensed under the **GNU General Public License v3.0 (GPL-3.0)**.
See the [LICENSE](LICENSE) file for details.

### Trademark & Attribution Notice:
"ASABCore" is a proprietary trademark of ASABCore Systems. Pursuant to Section 7(b) and 7(c) of the GNU GPLv3:
- Original author attributions and ASABCore copyright notices in code and terminal interfaces must be preserved.
- Modified versions must be prominently marked as different from the original version and must not misrepresent their origin.
