⚡ ASABCore Universal Outreach Engine (v5.0)
Python 3.8+ License: GPL-3.0 license Engine: Universal SMTP/IMAP Deliverability: 95/100
Autonomous, anti-bot email outreach engine with interactive terminal UI, universal provider support (Titan, Microsoft 365, Google Workspace, Yahoo, Zoho, cPanel, Custom), real-time DNS & domain reputation auditor (Score / 100), automated best-setting recommendations, instant revert-and-fix controls, batched IMAP bounce harvesting, and sub-millisecond in-memory state management.

🌟 Key Highlights in v5.0
╭──────────────────────────────────────────────────────────────────────────────╮
│   ▲   A S A B C O R E   U N I V E R S A L   O U T R E A C H   E N G I N E    │
│  [⚡] Autonomous B2B Pipeline • Zero-Spam Cadence • IMAP Auto-Clean • v5.0   │
╰──────────────────────────────────────────────────────────────────────────────╯
Interactive Visual Terminal Wizard (No CLI Flags Required)
Beautiful, colorized terminal interface with clean ASCII card layouts and live code verification animation.
Walkthrough setup wizard explaining PROS & CONS for every option.
Pre-flight review hub to review, change, or revert any setting with 1 keypress before launching.
Email Health & Domain Reputation Auditor (Score / 100)
Live DNS inspection probing SPF, DMARC policy enforcement, and MX mail routes.
Historical delivery & bounce rate analysis from past campaigns.
Computes a composite Sender Health Score out of 100 (Grade A+ to F).
Automated Recommendation Engine: Automatically selects the optimal pacing speed and batch volume for your specific domain reputation, explaining what changed and why.
Real-Time Safety & Risk Alerts
Automatically detects dangerous settings (e.g. Turbo speed on live cold outreach, unverified templates, missing dry-run, unresolved placeholder brackets [Insert Name], or exceeding provider daily quotas).
Provides an instant Revert & Fix Hub to adjust settings before any email is dispatched.
Universal Multi-Provider & Reseller Architecture
Native pre-configured connection profiles for:
GoDaddy / Titan Mail (SSL 465 / STARTTLS 587)
GoDaddy / Microsoft 365 (Office 365 Exchange STARTTLS 587)
Google Workspace / Gmail (SSL 465 / 587 with App Password guidance)
Yahoo Mail / Yahoo Plus (SSL 465)
Zoho Mail / Workplace (SSL 465 / 587)
Namecheap PrivateEmail (SSL 465)
Webmail / cPanel / Hostinger (mail.<domain> on port 465)
Custom SMTP / IMAP Relay (Any private server or relay)
Blazing Fast State Engine (O(1) Memory Caching + Append Journaling)
Instant in-memory hashing for deduplication and suppression lookups.
Dual-tier persistence: High-speed append-only JSONL transaction journal (journal.jsonl) for 0ms disk writes per send, backed by auto-consolidated atomic JSON snapshots.
100% crash-proof: Automatically replays pending journal transactions on boot.
Batched IMAP Bounce Harvesting & Global Suppression
Automatically connects to your Inbox after each batch, parses Mailer-Daemon delivery failure notices, logs failed emails into unsuccessful.csv, permanently adds them to .outreach_state/suppression_list.json, and deletes bounce notification clutter from your Inbox.
Native macOS Sleep Inhibit Sentinel
Integrates native caffeinate to keep your Mac awake whether plugged in or running on battery until outreach finishes.

🚀 Quick Start Guide
Prerequisites
Python 3.8 or higher
Any macOS, Linux, or Windows system
No external pip dependencies required (runs 100% on standard Python libraries: smtplib, imaplib, ssl, json, subprocess, etc.)
1. Download & Launch
Place titan_mailer_modular.py in your outreach working folder:
# Launch the Interactive Terminal Wizard (Default)
python3 titan_mailer_modular.py
2. Run a Risk-Free Dry-Run
When prompted in the wizard, select [1] Dry-Run Test. The engine will:
Discover all lead files (.csv, .json, .txt) in the folder.
Deduplicate leads against past campaigns.
Filter out any previously bounced or suppressed addresses.
Render a live preview of the recipient, subject line, and body without sending a single byte.

🩺 Email Health & Reputation Auditor (Score / 100)
Press [H] in the pre-flight menu to run a live health check on your sender domain.
How the Score is Calculated:
Metric	Weight	What it Checks
SPF Record	25 pts	Validates v=spf1 TXT record authorizing your mail provider (e.g. include:secureserver.net for GoDaddy/Titan, include:_spf.google.com for Google).
DMARC Record	25 pts	Validates _dmarc.<domain> TXT record with alignment policy (p=quarantine, p=reject, or p=none).
MX Routing	20 pts	Verifies DNS MX mail exchangers are properly configured and receiving incoming mail.
Bounce Rate History	20 pts	Analyzes lifetime sends vs bounces. Score is 20 pts if bounce rate < 2.0%, 12 pts if 2.0–5.0%, and 0 pts if > 5.0%.
Daily Volume & Sockets	10 pts	Verifies daily send volume is within provider safe thresholds.
Total	100 pts	Grade A+ (90–100), Grade A (75–89), Grade B (60–74), Grade F (<60)
Automated Settings Adaptation:
Based on your score, the engine automatically recommends and adjusts settings:
Score ≥ 90 (Grade A+): Domain is authenticated. Recommends Balanced (18–28s) or Fast (12–18s) with batch size up to 100.
Score 75–89 (Grade A): Recommends Balanced pacing (18–28s) with batch size capped at 75 to protect fresh domain reputation.
Score < 75 (Grade B or F): Missing DNS records or high bounce risk. Automatically enforces Safe Mode (30–50s delay, 60s micro-pause) and caps batch size at 30–50 leads, while outputting the exact DNS records needed to reach 100!

⚙️ Pacing Profiles & Deliverability
Profile	Delay (Jitter)	Micro-Pause	Throughput	Best For
Safe (Conservative)	30.0s – 50.0s	60s every 15 sends	~45–60/hr	New domains, un-warmed inboxes, or DNS Grade B/F
Balanced (Recommended)	18.0s – 28.0s	45s every 20 sends	~90–110/hr	Standard cold outreach, natural human emulation
Fast (High Velocity)	12.0s – 18.0s	30s every 25 sends	~160–200/hr	Warmed domains with verified SPF & DMARC (Grade A+)
Turbo (Blazing Fast)	6.0s – 12.0s	20s every 30 sends	~300+/hr	Internal testing, transactional alerts, or dry-runs

📁 Supported Lead Formats
Drop any .csv, .json, or .txt file into the folder. The engine automatically parses and standardizes them:
CSV Format (leads.csv)
to,subject,body
alex@venturecapital.com,"ASABCore 3D Simulation Platform","Alex, noticed your investments in industrial tech..."
sarah@manufacturing.org,"Plant Safety Walkthrough","Sarah, we built a zero-headset 3D SOP platform..."
JSON Format (leads.json)
[
  {
    "to": "investor@fund.com",
    "subject": "ASABCore (Pre-seed) | Enterprise B2B Tech",
    "body": "Hi John, following your deeptech thesis..."
  }
]
TXT Format (leads.txt)
=== RECORD ===
TO: contact@enterprise.com
SUBJECT: Zero-Headset 3D Plant Simulation
BODY:
Hello team,
ASABCore provides browser-based 3D digital twins for plant training.
=== END RECORD ===

🛡️ Anti-Spam & Delivery Safeguards
Persistent Global Suppression (.outreach_state/suppression_list.json): Bounced leads are permanently suppressed. Even if you re-import old lead files in the future, suppressed addresses are never contacted again.
Automated unsuccessful.csv Generation: Bounced addresses, bounce reasons, and dates are recorded in unsuccessful.csv for clean reporting.
File Renaming Protection (SHA-256): Files are tracked by content hash. If you rename leads.csv to leads_backup.csv, the engine recognizes that it was already processed and skips it.
Crash Recovery: If your terminal closes or your battery dies, the engine resumes from the exact next unsent lead.

💻 CLI Headless Commands (For Advanced Power Users)
For crontabs, servers, or headless scripts:
# Safe Dry-Run (headless)
python3 titan_mailer_modular.py --dry-run

# Run with specific pacing
python3 titan_mailer_modular.py --safe
python3 titan_mailer_modular.py --balanced
python3 titan_mailer_modular.py --fast

# Target a specific file
python3 titan_mailer_modular.py --file=campaign_batch2_leads.csv

# Run Standalone Inbox Bounce Audit
python3 titan_mailer_modular.py --check-inbox

📜 License
MIT License. Built for enterprise cold outreach and B2B pipeline automation.
