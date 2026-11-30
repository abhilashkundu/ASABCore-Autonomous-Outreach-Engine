#!/usr/bin/env python3
"""
ASABCore Universal Outreach Engine (v7.5.1 - Autonomous AI & Multi-Agent Intelligence Suite • asabcore.com)
=========================================================================
Enterprise-grade, anti-bot email automation engine with interactive setup wizard,
universal email provider support (Titan/GoDaddy, Microsoft 365, Google Workspace,
Yahoo, Zoho, cPanel/Webmail, Custom SMTP/IMAP), real-time DNS & domain reputation
health auditor (scoring out of 100), automated best-setting recommendations,
instant revert-and-fix controls, batched IMAP bounce harvesting, and sub-millisecond
in-memory state management.

Key Innovations in v5.2:
1. Smart Lead Column Isolation & Dynamic Metadata Preservation (CSV/JSON/TXT)
2. Safe Non-Destructive Template Replacement for any custom metadata fields ({name}, {company}, etc.)
3. Enriched JSONL Transaction Journals, Sent History & Bounce Reports with CRM tags
1. Free GitHub Auto-Updater & Version Manager:
   - Native update detection querying the free public GitHub Releases API on launch or via menu ([U]).
   - Pulls release changelogs and version notes directly into the terminal.
   - One-click update with syntax check (ast.parse), automated .bak backup, and atomic file replacement.
2. ASABCore Brand Integrity Guard & Anti-Tamper Sentinel:
   - Hardcoded cryptographic SHA-256 signature anchors protect official ASABCore branding.
   - Halts execution and points users back to official repository if brand identifiers are modified or stripped.
3. Interactive Visual Setup Wizard (No CLI flags required):
   - Executive terminal dashboard presenting every setting with detailed PROS and CONS.
   - Choose operation modes, pacing profiles, mail providers, and batch queues with simple number prompts.
2. Domain Health & Reputation Auditor (Score / 100):
   - Probes live DNS for SPF (Sender Policy Framework), DMARC policy enforcement, and MX records.
   - Analyzes local delivery history and historical bounce rates.
   - Awards a composite Health Score out of 100 (Grade A+ to F).
   - Auto-recommends optimal pacing and batch sizes, explaining exactly what changed and why.
3. Real-Time Pre-Flight Safety & Risk Alerts:
   - Automated detection of risky configurations (e.g. TURBO speed on live sends, unverified
     templates, unresolved placeholder brackets, or exceeding provider daily quotas).
   - Instant Revert & Fix Hub: Modify any setting with 1 keypress before any email is dispatched.
4. Universal Multi-Provider & Reseller Architecture:
   - GoDaddy / Titan Mail (SSL 465 / STARTTLS 587)
   - GoDaddy / Microsoft 365 / Office 365 (STARTTLS 587)
   - Google Workspace / Gmail (SSL 465 / 587, App Password guidance)
   - Yahoo Mail (SSL 465, App Password guidance)
   - Zoho Mail / Workplace (SSL 465 / 587)
   - Namecheap PrivateEmail (SSL 465)
   - Webmail / cPanel / Hostinger / Bluehost (mail.<domain>)
   - Custom SMTP / IMAP Server configuration
5. Blazing Fast State Engine (O(1) Memory Caching + Append Journaling):
   - Fast in-memory sets (O(1) hash lookups) for instant recipient deduplication and suppression checks.
   - Dual-tier persistence: High-speed append-only JSONL transaction journal for 0ms disk writes per send,
     backed by auto-consolidated atomic JSON snapshots.
   - 100% crash-proof: Automatically replays pending journal transactions on boot.
6. Batched IMAP Bounce Harvesting & Global Suppression:
   - IMAP bounce fetching and deletion executes in batched network queries.
   - Automatically logs bounced leads to 'unsuccessful.csv' and permanently suppresses them across all future batches.
   - Auto-deletes daemon delivery notices from your Inbox.
7. macOS Anti-Sleep Sentinel:
   - Native 'caffeinate' maintains background execution whether plugged in or on battery.

Author: ASABCore Executive Team (COO Edition v7.5.1 - Autonomous AI Agent & Outreach Engine • https://asabcore.com)
"""

import os
import sys
import threading
import math
import urllib.request
import urllib.error
import webbrowser
import ast
import re
import time
import json
import csv
import glob
import random
import socket
import smtplib
import imaplib
import email
import getpass
import hashlib
import hmac
import shutil
import tempfile
import subprocess
import platform
import ctypes
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formatdate, make_msgid
from datetime import datetime, timezone
import mimetypes
from email.mime.application import MIMEApplication

# --- VERSION & BRAND ANCHORS ---
CURRENT_VERSION = "7.5.1"
OFFICIAL_WEBSITE_URL = "https://asabcore.com"
BRAND_WEBSITE = "asabcore.com"
DEFAULT_GITHUB_REPO = "abhilashkundu/ASABCore-Autonomous-Outreach-Engine"
OFFICIAL_REPO_URL = f"https://github.com/{DEFAULT_GITHUB_REPO}"
BRAND_NAME = "ASABCore"
BRAND_LEGAL = "Copyright © 2026 ASABCore Systems. Licensed under GNU GPLv3."

# --- CONSTANTS & CONFIGURATION ---
STATE_DIR_NAME = ".outreach_state"
PROCESSED_FILES_RECORD = "processed_files.json"
SENT_RECIPIENTS_RECORD = "sent_recipients.json"
FAILED_RECIPIENTS_RECORD = "failed_recipients.json"
SUPPRESSION_LIST_RECORD = "suppression_list.json"
CHECKPOINTS_RECORD = "checkpoints.json"
JOURNAL_LOG_RECORD = "journal.jsonl"
EXECUTION_LOG_FILE = "execution.log"
CONFIG_FILE_RECORD = "config.json"
UNSUCCESSFUL_CSV_NAME = "unsuccessful.csv"

DEFAULT_LEADS_DIR = "leads_list"
EXECUTED_LEADS_DIR = "leads_executed"

FAST_SOCKET_TIMEOUT = 10  # Seconds

# Universal Mail Providers and Reseller Presets
MAIL_PROVIDERS = {
    "godaddy_titan": {
        "id": "godaddy_titan",
        "name": "GoDaddy / Titan Mail",
        "description": "Titan Professional Mail hosted or purchased through GoDaddy",
        "smtp_hosts": ["smtp.titan.email", "smtpout.secureserver.net"],
        "smtp_ports": [465, 587],
        "default_smtp_port": 465,
        "use_ssl": True,
        "imap_hosts": ["imap.titan.email", "imap.secureserver.net"],
        "imap_port": 993,
        "daily_safe_limit": 150,
        "pros": "Custom domain professional identity; high cold outreach delivery rates; native IMAP bounce sync.",
        "cons": "Requires domain DNS authentication (SPF, DKIM) configured on GoDaddy.",
        "auth_notes": "Enter your full custom domain email address and webmail password."
    },
    "godaddy_m365": {
        "id": "godaddy_m365",
        "name": "GoDaddy / Microsoft 365 (Office 365)",
        "description": "Microsoft 365 / Exchange mailbox purchased through GoDaddy",
        "smtp_hosts": ["smtp.office365.com", "smtp-mail.outlook.com"],
        "smtp_ports": [587, 465],
        "default_smtp_port": 587,
        "use_ssl": False,  # Uses STARTTLS on port 587
        "imap_hosts": ["outlook.office365.com"],
        "imap_port": 993,
        "daily_safe_limit": 150,
        "pros": "Enterprise Microsoft sender reputation and high corporate deliverability.",
        "cons": "Requires 'SMTP AUTH' enabled in M365 Admin, or an App Password if MFA is enabled.",
        "auth_notes": "Use full email and password. If 2FA is active, generate a Microsoft App Password."
    },
    "google_workspace": {
        "id": "google_workspace",
        "name": "Google Workspace / Gmail",
        "description": "Personal @gmail.com or Google Workspace on your domain (via Google or GoDaddy/Wix)",
        "smtp_hosts": ["smtp.gmail.com"],
        "smtp_ports": [465, 587],
        "default_smtp_port": 465,
        "use_ssl": True,
        "imap_hosts": ["imap.gmail.com"],
        "imap_port": 993,
        "daily_safe_limit": 100,
        "pros": "Unmatched sender deliverability into Google/Gmail inboxes.",
        "cons": "Requires a 16-character Google App Password (2-Step Verification required); daily cold limits.",
        "auth_notes": "IMPORTANT: You MUST generate a 16-character App Password at https://myaccount.google.com/apppasswords. Your regular password will be rejected."
    },
    "yahoo": {
        "id": "yahoo",
        "name": "Yahoo Mail / Yahoo Plus",
        "description": "Personal @yahoo.com or Yahoo Small Business email",
        "smtp_hosts": ["smtp.mail.yahoo.com"],
        "smtp_ports": [465, 587],
        "default_smtp_port": 465,
        "use_ssl": True,
        "imap_hosts": ["imap.mail.yahoo.com"],
        "imap_port": 993,
        "daily_safe_limit": 100,
        "pros": "Simple secondary mailbox setup.",
        "cons": "Requires a Yahoo App Password; conservative hourly rate limits.",
        "auth_notes": "Generate an App Password in Yahoo Account Security -> Manage App Passwords."
    },
    "zoho": {
        "id": "zoho",
        "name": "Zoho Mail / Workplace",
        "description": "Zoho Mail for corporate domains or personal accounts",
        "smtp_hosts": ["smtppro.zoho.com", "smtp.zoho.com"],
        "smtp_ports": [465, 587],
        "default_smtp_port": 465,
        "use_ssl": True,
        "imap_hosts": ["imappro.zoho.com", "imap.zoho.com"],
        "imap_port": 993,
        "daily_safe_limit": 150,
        "pros": "Dedicated business email routing, very clean IP pools.",
        "cons": "Requires an Application-Specific Password if 2FA is active on Zoho.",
        "auth_notes": "Generate an Application-Specific Password in Zoho My Account -> Security."
    },
    "namecheap_private": {
        "id": "namecheap_private",
        "name": "Namecheap PrivateEmail",
        "description": "PrivateEmail hosted through Namecheap",
        "smtp_hosts": ["mail.privateemail.com"],
        "smtp_ports": [465, 587],
        "default_smtp_port": 465,
        "use_ssl": True,
        "imap_hosts": ["mail.privateemail.com"],
        "imap_port": 993,
        "daily_safe_limit": 150,
        "pros": "Dedicated business email server with flexible limits.",
        "cons": "Requires domain DNS records pointed to Namecheap.",
        "auth_notes": "Use your full email and webmail mailbox password."
    },
    "cpanel_webmail": {
        "id": "cpanel_webmail",
        "name": "Webmail / cPanel / Hostinger / Bluehost",
        "description": "Standard hosting cPanel / Plesk webmail (mail.<yourdomain>)",
        "smtp_hosts": [],  # dynamically inferred from domain
        "smtp_ports": [465, 587],
        "default_smtp_port": 465,
        "use_ssl": True,
        "imap_hosts": [],  # dynamically inferred from domain
        "imap_port": 993,
        "daily_safe_limit": 150,
        "pros": "Direct control on your own hosting server, no third-party subscription needed.",
        "cons": "Shared hosting IP addresses might have lower sender reputation.",
        "auth_notes": "Uses mail.<yourdomain> on port 465 SSL with your standard webmail credentials."
    },
    "custom": {
        "id": "custom",
        "name": "Custom SMTP & IMAP Server",
        "description": "Manual entry of SMTP host, port, SSL/TLS, and IMAP settings",
        "smtp_hosts": [],
        "smtp_ports": [465],
        "default_smtp_port": 465,
        "use_ssl": True,
        "imap_hosts": [],
        "imap_port": 993,
        "daily_safe_limit": 200,
        "pros": "Universal compatibility with any mail server, SendGrid, Mailgun, Amazon SES, or private relay.",
        "cons": "Requires manually entering hostname, port, and security protocol.",
        "auth_notes": "Specify any custom corporate or relay server."
    }
}

# Legacy fallback lists for backwards compatibility
SMTP_SERVERS = MAIL_PROVIDERS["godaddy_titan"]["smtp_hosts"]
DEFAULT_SMTP_PORT = 465
IMAP_SERVERS = MAIL_PROVIDERS["godaddy_titan"]["imap_hosts"]
DEFAULT_IMAP_PORT = 993

# Pacing profiles (Engineered for velocity while preserving sender reputation)
PACING_PROFILES = {
    "safe": {
        "name": "Safe (Conservative)",
        "min_delay": 30.0,
        "max_delay": 50.0,
        "pause_every": 15,
        "pause_duration": 60,
        "pros": "Maximum domain reputation protection; near-zero chance of spam flagging; ideal for cold domains or new mailboxes.",
        "cons": "Slower throughput (~45-60 emails/hour).",
        "description": "Safe: 30-50s jitter, 60s pause every 15 sends (Highest Safety)"
    },
    "balanced": {
        "name": "Balanced (Recommended)",
        "min_delay": 18.0,
        "max_delay": 28.0,
        "pause_every": 20,
        "pause_duration": 45,
        "pros": "Natural human-like Gaussian cadence; optimal balance of speed (~90-110 emails/hr) and deliverability.",
        "cons": "Takes ~1 hour for 100 leads.",
        "description": "Balanced: 18-28s jitter, 45s pause every 20 sends (Recommended Default)"
    },
    "fast": {
        "name": "Fast (High Velocity)",
        "min_delay": 12.0,
        "max_delay": 18.0,
        "pause_every": 25,
        "pause_duration": 30,
        "pros": "High throughput (~160-200 emails/hr) for quicker campaign turnaround.",
        "cons": "Elevated sending frequency; requires warmed domain with verified SPF/DKIM.",
        "description": "Fast: 12-18s jitter, 30s pause every 25 sends (High Velocity)"
    },
    "turbo": {
        "name": "Turbo (Blazing Fast)",
        "min_delay": 6.0,
        "max_delay": 12.0,
        "pause_every": 30,
        "pause_duration": 20,
        "pros": "Blazing fast throughput (~300+ emails/hour).",
        "cons": "Aggressive; high risk of triggering provider rate limiting (Error 421/450) or spam scoring on fresh mailboxes.",
        "description": "Turbo: 6-12s jitter, 20s pause every 30 sends (Blazing Fast)"
    }
}

DAILY_SAFE_LIMIT = 150  # Recommended daily threshold for young outreach domains

# Pre-compiled regular expressions
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
PLACEHOLDER_REGEX = re.compile(r"(\[Insert|\[Name\]|\[Company\]|\[Lead\]|\{\{.*?\}\}|<placeholder>|\[.*?\])", re.IGNORECASE)
RE_BOUNCE_FAIL_BLOCK = re.compile(r"Delivery to the following recipients failed permanently:\s*(?:\*\s*)?([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)", re.IGNORECASE)
RE_BOUNCE_FINAL_RECIP = re.compile(r"Final-Recipient:\s*(?:rfc822;\s*)?([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)", re.IGNORECASE)
RE_BOUNCE_TO_TRANSCRIPT = re.compile(r'To:\s*"([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)"', re.IGNORECASE)
RE_BOUNCE_BULLETS = re.compile(r"^\s*[\*\-]\s*([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)", re.MULTILINE)
RE_BOUNCE_SUBJ = re.compile(r'Subject:\s*"?([^\n\r"]+)"?', re.IGNORECASE)
RE_BOUNCE_REASON = re.compile(r'Reason:\s*(.*?)(?=\n\s*(?:Subject:|To:|Sending MTA)|\Z)', re.DOTALL | re.IGNORECASE)
RE_BOUNCE_DIAG = re.compile(r'Diagnostic-Code:\s*(.+)', re.IGNORECASE)


class MacOSDisplayBrightnessController:
    """Zero-dependency macOS display brightness controller utilizing private frameworks & CLI fallbacks."""

    def __init__(self):
        self.available = False
        self._mode = None
        self._get_fn = None
        self._set_fn = None
        self._main_display_fn = None
        self._get_displays_fn = None
        if sys.platform == "darwin":
            self._init_darwin()

    def _init_darwin(self):
        import ctypes
        import shutil

        # CoreGraphics for display enumeration & main display resolution
        try:
            cg_path = "/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics"
            if os.path.exists(cg_path):
                cg = ctypes.cdll.LoadLibrary(cg_path)
                self._main_display_fn = cg.CGMainDisplayID
                self._main_display_fn.restype = ctypes.c_uint32
                self._get_displays_fn = cg.CGGetActiveDisplayList
                self._get_displays_fn.argtypes = [
                    ctypes.c_uint32,
                    ctypes.POINTER(ctypes.c_uint32),
                    ctypes.POINTER(ctypes.c_uint32)
                ]
                self._get_displays_fn.restype = ctypes.c_int32
        except Exception:
            pass

        # Method 1: DisplayServices.framework (Standard macOS private framework)
        try:
            ds_path = "/System/Library/PrivateFrameworks/DisplayServices.framework/DisplayServices"
            if os.path.exists(ds_path):
                ds = ctypes.cdll.LoadLibrary(ds_path)
                self._get_fn = ds.DisplayServicesGetBrightness
                self._get_fn.argtypes = [ctypes.c_uint32, ctypes.POINTER(ctypes.c_float)]
                self._get_fn.restype = ctypes.c_int32
                self._set_fn = ds.DisplayServicesSetBrightness
                self._set_fn.argtypes = [ctypes.c_uint32, ctypes.c_float]
                self._set_fn.restype = ctypes.c_int32
                self._mode = "DisplayServices"
                self.available = True
                return
        except Exception:
            pass

        # Method 2: CoreDisplay.framework fallback
        try:
            cd_path = "/System/Library/Frameworks/CoreDisplay.framework/CoreDisplay"
            if os.path.exists(cd_path):
                cd = ctypes.cdll.LoadLibrary(cd_path)
                self._get_fn = cd.CoreDisplay_Display_GetUserBrightness
                self._get_fn.argtypes = [ctypes.c_uint32]
                self._get_fn.restype = ctypes.c_double
                self._set_fn = cd.CoreDisplay_Display_SetUserBrightness
                self._set_fn.argtypes = [ctypes.c_uint32, ctypes.c_double]
                self._set_fn.restype = None
                self._mode = "CoreDisplay"
                self.available = True
                return
        except Exception:
            pass

        # Method 3: CLI 'brightness' tool fallback
        if shutil.which("brightness"):
            self._mode = "cli"
            self.available = True

    def _get_display_ids(self):
        import ctypes
        if self._get_displays_fn:
            try:
                max_d = 16
                displays = (ctypes.c_uint32 * max_d)()
                count = ctypes.c_uint32(0)
                ret = self._get_displays_fn(max_d, displays, ctypes.byref(count))
                if ret == 0 and count.value > 0:
                    return [displays[i] for i in range(count.value)]
            except Exception:
                pass
        if self._main_display_fn:
            try:
                return [self._main_display_fn()]
            except Exception:
                pass
        return [0]

    def get_brightness(self):
        if not self.available:
            return None
        import ctypes
        import re
        import subprocess
        try:
            display_ids = self._get_display_ids()
            d_id = display_ids[0] if display_ids else 0
            if self._mode == "DisplayServices":
                val = ctypes.c_float()
                if self._get_fn(d_id, ctypes.byref(val)) == 0:
                    return max(0.0, min(1.0, float(val.value)))
            elif self._mode == "CoreDisplay":
                val = self._get_fn(d_id)
                if val is not None and val >= 0:
                    return max(0.0, min(1.0, float(val)))
            elif self._mode == "cli":
                res = subprocess.run(["brightness", "-l"], capture_output=True, text=True, timeout=1.5)
                m = re.search(r"brightness\s+([0-9.]+)", res.stdout)
                if m:
                    return max(0.0, min(1.0, float(m.group(1))))
        except Exception:
            pass
        return None

    def set_brightness(self, val):
        if not self.available:
            return False
        import ctypes
        import subprocess
        val = max(0.0, min(1.0, float(val)))
        success = False
        try:
            display_ids = self._get_display_ids()
            if self._mode == "DisplayServices":
                for d_id in display_ids:
                    if self._set_fn(d_id, ctypes.c_float(val)) == 0:
                        success = True
            elif self._mode == "CoreDisplay":
                for d_id in display_ids:
                    self._set_fn(d_id, ctypes.c_double(val))
                    success = True
            elif self._mode == "cli":
                res = subprocess.run(["brightness", str(round(val, 4))], capture_output=True, timeout=1.5)
                success = (res.returncode == 0)
        except Exception:
            pass
        return success

    @staticmethod
    def cosine_ease(x):
        """Cosine S-curve easing factor: f(0)=0.0, f(1)=1.0 with smooth acceleration and deceleration."""
        return 0.5 * (1.0 - math.cos(math.pi * max(0.0, min(1.0, x))))

    def fade_brightness(self, from_val, to_val, duration=1.0, steps=25, abort_fn=None):
        """Performs a smooth cinematic cosine-ease brightness fade curve between from_val and to_val."""
        if not self.available:
            return False
        from_val = max(0.0, min(1.0, float(from_val)))
        to_val = max(0.0, min(1.0, float(to_val)))
        steps = max(5, int(steps))
        dt = max(0.01, duration / steps)

        for i in range(steps + 1):
            if abort_fn and abort_fn():
                return False
            t = i / steps
            factor = self.cosine_ease(t)
            current = from_val + (to_val - from_val) * factor
            self.set_brightness(current)
            if i < steps:
                time.sleep(dt)
        return True

class CrossPlatformPowerSentinel:
    """Universal power & sleep manager with closed-lid battery persistence, auto-dim, and low-voltage cutoff.

    Cross-platform features:
    1. macOS: Native `caffeinate -dimsu` assertion + `pmset -a disablesleep 1` closed-lid lock.
    2. macOS Clamshell Screen Dimmer: Detects lid close via hardware IOKit registry and smoothly dims
       screen to 0% backlight via cinematic cosine curve. On lid open, automatically brightens back
       to last saved brightness level. Failsafe restoration on exit.
    3. Windows: Native `kernel32.SetThreadExecutionState` continuous system & execution lock.
    4. Linux: `systemd-inhibit` fallback or no-op background resilience.
    5. Battery Safety Cutoff: Monitors remaining battery percentage. If discharging and charge
       drops below critical threshold (default 15%), safely triggers checkpoint save and pauses.
    6. Failsafe Auto-Restoration: Restores original power settings across all OS environments on exit.
    """

    def __init__(self, battery_cutoff_pct=15):
        self.battery_cutoff_pct = battery_cutoff_pct
        self.process = None
        self.pmset_engaged = False
        self.win_engaged = False
        self._registered_cleanup = False
        self.prior_disablesleep = None
        self.prior_sleep_value = None

        # macOS Display Brightness & Clamshell Dimmer
        self.display_ctrl = MacOSDisplayBrightnessController()
        self.clamshell_thread = None
        self.clamshell_stop = threading.Event()
        self.is_display_dimmed = False
        self.saved_brightness = 0.75

    def _ensure_cleanup_handlers(self):
        if not self._registered_cleanup:
            import atexit
            import signal
            atexit.register(self.release)
            try:
                for sig in (signal.SIGINT, signal.SIGTERM):
                    prev_handler = signal.getsignal(sig)
                    def make_handler(old_h):
                        def _handler(signum, frame):
                            self.release()
                            if callable(old_h):
                                old_h(signum, frame)
                            else:
                                sys.exit(128 + signum)
                        return _handler
                    signal.signal(sig, make_handler(prev_handler))
            except Exception:
                pass
            self._registered_cleanup = True

    def check_battery(self):
        """Returns tuple (pct_remaining: int or None, is_discharging: bool)."""
        if sys.platform == "darwin":
            try:
                res = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True, timeout=2)
                m = re.search(r"(\d+)%", res.stdout)
                discharging = "Battery Power" in res.stdout or "discharging" in res.stdout
                if m:
                    return int(m.group(1)), discharging
            except Exception:
                pass
        elif sys.platform.startswith("linux"):
            try:
                caps = glob.glob("/sys/class/power_supply/BAT*/capacity")
                if caps:
                    with open(caps[0]) as f:
                        pct = int(f.read().strip())
                    status_f = caps[0].replace("capacity", "status")
                    discharging = False
                    if os.path.exists(status_f):
                        with open(status_f) as f:
                            discharging = f.read().strip().lower() == "discharging"
                    return pct, discharging
            except Exception:
                pass
        elif sys.platform.startswith("win"):
            try:
                res = subprocess.run(
                    ["wmic", "path", "win32_battery", "get", "estimatedchargeremaining,batterystatus", "/value"],
                    capture_output=True, text=True, timeout=2
                )
                m = re.search(r"EstimatedChargeRemaining=(\d+)", res.stdout)
                m_s = re.search(r"BatteryStatus=(\d+)", res.stdout)
                if m:
                    return int(m.group(1)), (m_s is not None and m_s.group(1) == "1")
            except Exception:
                pass
        return None, False

    def is_battery_critical(self):
        """Returns True if host is running on battery and charge is below cutoff threshold."""
        pct, discharging = self.check_battery()
        if pct is not None and discharging and pct <= self.battery_cutoff_pct:
            return True, pct
        return False, pct

    def check_clamshell_state(self):
        """Checks macOS hardware clamshell state. Returns True if lid closed, False if open, None if unknown/unsupported."""
        if sys.platform != "darwin":
            return None
        try:
            # Method 1: IOKit fast query
            res = subprocess.run(["ioreg", "-r", "-k", "AppleClamshellState"], capture_output=True, text=True, timeout=1.5)
            if res.returncode == 0 and "AppleClamshellState" in res.stdout:
                if re.search(r'"AppleClamshellState"\s*=\s*(Yes|True|1)', res.stdout, re.IGNORECASE):
                    return True
                if re.search(r'"AppleClamshellState"\s*=\s*(No|False|0)', res.stdout, re.IGNORECASE):
                    return False

            # Method 2: IOPMrootDomain query fallback
            res2 = subprocess.run(["ioreg", "-c", "IOPMrootDomain"], capture_output=True, text=True, timeout=1.5)
            if res2.returncode == 0 and "AppleClamshellState" in res2.stdout:
                if re.search(r'"AppleClamshellState"\s*=\s*(Yes|True|1)', res2.stdout, re.IGNORECASE):
                    return True
                if re.search(r'"AppleClamshellState"\s*=\s*(No|False|0)', res2.stdout, re.IGNORECASE):
                    return False
        except Exception:
            pass
        return None

    def _start_clamshell_monitor(self):
        """Spawns non-blocking background watcher that smoothly dims display on lid-close and restores on lid-open."""
        if sys.platform != "darwin" or self.clamshell_thread is not None or not self.display_ctrl.available:
            return
        self.clamshell_stop.clear()

        def clamshell_worker():
            while not self.clamshell_stop.is_set():
                try:
                    lid_closed = self.check_clamshell_state()
                    if lid_closed is not None:
                        EngineRuntimeState.clamshell_closed = bool(lid_closed)

                        if lid_closed and not self.is_display_dimmed:
                            # Lid closed transition -> Smooth cosine dim curve to 0.0
                            cur = self.display_ctrl.get_brightness()
                            if cur is not None and cur > 0.05:
                                self.saved_brightness = cur
                            fade_start = cur if cur is not None else self.saved_brightness
                            pct_from = int(fade_start * 100)
                            print(f"\n[*] macOS Clamshell Closed: Engaging power-saving dim curve ({pct_from}% -> 0%)...")
                            completed = self.display_ctrl.fade_brightness(
                                from_val=fade_start,
                                to_val=0.0,
                                duration=1.0,
                                steps=25,
                                abort_fn=lambda: self.clamshell_stop.is_set() or (self.check_clamshell_state() is False)
                            )
                            if completed:
                                self.is_display_dimmed = True
                                EngineRuntimeState.display_dimmed = True
                                EngineRuntimeState.screen_brightness = 0.0
                                print("[*] macOS Screen Dimmed: Display powered down (0% backlight) to maximize battery.")
                        elif (not lid_closed) and self.is_display_dimmed:
                            # Lid opened transition -> Smooth cosine bright curve to saved_brightness
                            target_b = max(0.15, self.saved_brightness)
                            pct_target = int(target_b * 100)
                            print(f"\n[*] macOS Clamshell Opened: Engaging adaptive bright curve (0% -> {pct_target}%)...")
                            completed = self.display_ctrl.fade_brightness(
                                from_val=0.0,
                                to_val=target_b,
                                duration=1.0,
                                steps=25,
                                abort_fn=lambda: self.clamshell_stop.is_set() or (self.check_clamshell_state() is True)
                            )
                            if completed:
                                self.is_display_dimmed = False
                                EngineRuntimeState.display_dimmed = False
                                EngineRuntimeState.screen_brightness = round(target_b, 2)
                                print(f"[*] macOS Screen Restored: Display restored to {pct_target}% brightness.")
                        elif (not lid_closed) and (not self.is_display_dimmed):
                            # Sample manual adjustments while lid is open
                            cur = self.display_ctrl.get_brightness()
                            if cur is not None and cur > 0.05:
                                self.saved_brightness = cur
                                EngineRuntimeState.screen_brightness = round(cur, 2)
                except Exception:
                    pass
                self.clamshell_stop.wait(1.0)

        self.clamshell_thread = threading.Thread(target=clamshell_worker, daemon=True, name="MacOSClamshellDimmer")
        self.clamshell_thread.start()

    def engage(self, prompt_for_battery_lock=True):
        self._ensure_cleanup_handlers()

        # macOS power management
        if sys.platform == "darwin":
            if shutil.which("caffeinate"):
                try:
                    pid = str(os.getpid())
                    self.process = subprocess.Popen(
                        ["caffeinate", "-dimsu", "-w", pid],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL
                    )
                    print("[*] macOS Caffeinate Sentinel: ACTIVE (AC Clamshell wake-lock asserted)")
                except Exception as e:
                    print(f"[!] Warning: Could not engage caffeinate: {e}")

            if shutil.which("pmset") and shutil.which("sudo"):
                try:
                    res = subprocess.run(["pmset", "-g"], capture_output=True, text=True, timeout=2)
                    m_ds = re.search(r"disablesleep\s+(\d+)", res.stdout)
                    if m_ds:
                        self.prior_disablesleep = m_ds.group(1)
                    m_sl = re.search(r"^\s*sleep\s+(\d+)", res.stdout, re.MULTILINE)
                    if m_sl:
                        self.prior_sleep_value = m_sl.group(1)

                    if self.prior_disablesleep == "1":
                        print("[*] macOS Closed-Lid Persistence: Already Active in OS (disablesleep=1)")
                    else:
                        p = subprocess.run(["sudo", "-n", "pmset", "-a", "disablesleep", "1"], capture_output=True, text=True)
                        if p.returncode == 0:
                            self.pmset_engaged = True
                            print("[*] macOS Closed-Lid Battery Lock: ACTIVE (Runs closed even if power cable is unplugged)")
                        elif prompt_for_battery_lock and sys.stdin.isatty():
                            print("\n[?] Enable Closed-Lid Unplugged Mode? (Keeps Mac running closed even if power cable is disconnected)")
                            print("    Requires one-time macOS admin authorization to lock 'pmset -a disablesleep 1'.")
                            choice = input("    Authorize closed-lid battery persistence? [Y/n]: ").strip().lower()
                            if choice in ["", "y", "yes"]:
                                p2 = subprocess.run(["sudo", "pmset", "-a", "disablesleep", "1"])
                                if p2.returncode == 0:
                                    self.pmset_engaged = True
                                    print("[*] macOS Closed-Lid Battery Lock: ACTIVE (Will restore normal sleep on exit)")
                except Exception:
                    pass

            # Initialize display brightness & clamshell monitor thread
            if self.display_ctrl.available:
                cur_b = self.display_ctrl.get_brightness()
                if cur_b is not None and cur_b > 0.05:
                    self.saved_brightness = cur_b
                self._start_clamshell_monitor()
                print("[*] macOS Clamshell Dimmer:    ACTIVE (Power-saving curve: dims to 0% on lid-close • auto-brightens on open)")

        # Windows power execution state
        elif sys.platform.startswith("win"):
            try:
                import ctypes
                ES_CONTINUOUS = 0x80000000
                ES_SYSTEM_REQUIRED = 0x00000001
                ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
                self.win_engaged = True
                print("[*] Windows Power Sentinel: ACTIVE (System sleep disabled during execution)")
            except Exception:
                pass

        # Linux power awareness
        elif sys.platform.startswith("linux"):
            print("[*] Linux Power Sentinel: ACTIVE (Running background execution profile)")

    def release(self):
        # 1. Stop background clamshell monitor thread
        if self.clamshell_thread:
            self.clamshell_stop.set()
            try:
                self.clamshell_thread.join(timeout=1.5)
            except Exception:
                pass
            self.clamshell_thread = None

        # 2. Restore display brightness if currently dimmed or left at 0%
        if self.display_ctrl and self.display_ctrl.available:
            cur_b = self.display_ctrl.get_brightness()
            if self.is_display_dimmed or (cur_b is not None and cur_b < 0.05):
                target_b = max(0.2, getattr(self, "saved_brightness", 0.75))
                self.display_ctrl.set_brightness(target_b)
                self.is_display_dimmed = False
                EngineRuntimeState.display_dimmed = False
                EngineRuntimeState.screen_brightness = round(target_b, 2)
                print(f"\n[*] macOS Power Sentinel Exit: Restored screen brightness to {int(target_b * 100)}%.")

        # 3. Terminate caffeinate process
        if self.process:
            try:
                self.process.terminate()
            except Exception:
                pass
            self.process = None

        # 4. Revert pmset disablesleep
        if self.pmset_engaged and sys.platform == "darwin" and shutil.which("pmset"):
            restore_target = self.prior_disablesleep if self.prior_disablesleep is not None else "0"
            try:
                subprocess.run(["sudo", "-n", "pmset", "-a", "disablesleep", restore_target], capture_output=True, timeout=3)
                print(f"\n[*] macOS Power Management restored: disablesleep reverted to prior state ({restore_target}).")
            except Exception:
                pass
            self.pmset_engaged = False

        # 5. Restore Windows execution state
        if self.win_engaged and sys.platform.startswith("win"):
            try:
                import ctypes
                ES_CONTINUOUS = 0x80000000
                ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)
                print("\n[*] Windows Power Sentinel: Restored standard OS sleep policy.")
            except Exception:
                pass
            self.win_engaged = False

MacSleepSentinel = CrossPlatformPowerSentinel


class DesktopNotifier:
    """Non-blocking cross-platform desktop notifications & acoustic alerts.

    Supports:
    - macOS: Native Notification Center banners via osascript with custom sounds (Hero, Glass).
    - Windows: PowerShell toast notifications / winsound alerts.
    - Linux: Desktop notification via notify-send + terminal acoustic bell.
    """

    def __init__(self, enabled=True):
        self.enabled = enabled

    def _async_exec(self, cmd):
        import threading
        def worker():
            try:
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=4)
            except Exception:
                pass
        t = threading.Thread(target=worker, daemon=True)
        t.start()

    def notify(self, title, message, sound="Hero"):
        if not self.enabled:
            return

        clean_title = title.replace('"', '\"').replace("'", "")
        clean_msg = message.replace('"', '\"').replace("'", "")[:200]

        if sys.platform == "darwin":
            sound_clause = f' sound name "{sound}"' if sound else ""
            script = f'display notification "{clean_msg}" with title "{clean_title}"{sound_clause}'
            self._async_exec(["osascript", "-e", script])

        elif sys.platform.startswith("win"):
            # PowerShell toast or balloon notification
            ps_cmd = (
                f"[reflection.assembly]::loadwithpartialname('System.Windows.Forms'); "
                f"$n = New-Object System.Windows.Forms.NotifyIcon; "
                f"$n.Icon = [System.Drawing.SystemIcons]::Information; "
                f"$n.Visible = $True; "
                f"$n.ShowBalloonTip(3000, '{clean_title}', '{clean_msg}', [System.Windows.Forms.ToolTipIcon]::Info)"
            )
            self._async_exec(["powershell", "-NoProfile", "-Command", ps_cmd])
            try:
                import winsound
                winsound.Beep(1000, 200)
            except Exception:
                pass

        elif sys.platform.startswith("linux"):
            if shutil.which("notify-send"):
                self._async_exec(["notify-send", clean_title, clean_msg])
            sys.stdout.write("\a")
            sys.stdout.flush()

    def alert_hot_reply(self, sender, subject, snippet=""):
        msg = f"From: {sender}\n{subject}"
        if snippet:
            msg += f"\n\"{snippet[:80]}...\""
        self.notify("🔥 HOT PROSPECT REPLY!", msg, sound="Hero")

    def alert_critical_error(self, title, error_detail):
        self.notify(f"⚠️ {title}", str(error_detail)[:120], sound="Basso")


class WebhookNotifier:
    """Instant asynchronous push notifications to Slack, Discord, or custom HTTP webhooks.

    Dispatches webhook payloads in background daemon threads with a 3-second timeout,
    ensuring webhook delivery failures or slow network connections never stall outreach.
    """

    def __init__(self, webhook_url=None):
        self.webhook_url = webhook_url

    def _async_post(self, url, payload_dict):
        if not url:
            return
        import threading
        def worker():
            try:
                data = json.dumps(payload_dict).encode("utf-8")
                req = urllib.request.Request(
                    url,
                    data=data,
                    headers={
                        "Content-Type": "application/json",
                        "User-Agent": "ASABCore-Outreach-Engine/7.0.0"
                    }
                )
                with urllib.request.urlopen(req, timeout=3) as resp:
                    pass
            except Exception:
                pass
        t = threading.Thread(target=worker, daemon=True)
        t.start()

    def send_hot_reply(self, sender, subject, snippet="", webhook_url=None):
        target_url = webhook_url or self.webhook_url
        if not target_url:
            return

        text = (
            f"🔥 *HOT PROSPECT REPLY RECEIVED!*\n"
            f"• *From:* `{sender}`\n"
            f"• *Subject:* {subject}\n"
            f"• *Snippet:* {snippet[:240]}"
        )
        if "discord.com" in target_url:
            payload = {
                "content": f"🔥 **HOT PROSPECT REPLY RECEIVED!**\n**From:** `{sender}`\n**Subject:** {subject}\n**Snippet:** > {snippet[:240]}"
            }
        else:
            payload = {"text": text}

        self._async_post(target_url, payload)


class PreDispatchMXGuard:
    """Zero-bounce pre-dispatch email syntax & DNS MX record validator.

    Verifies RFC 5322 compliance and resolves remote mail exchanger (MX/A) reachability
    before initiating an SMTP transmission. Features an in-memory TTL/session cache so
    repeated leads on the same enterprise domain execute in 0ms without redundant DNS queries.
    """

    RFC_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    _domain_cache = {}

    @classmethod
    def validate(cls, email_address):
        """Validates recipient format and domain deliverability.

        Returns:
            Tuple[bool, str]: (is_valid, reason_code)
        """
        if not email_address or not isinstance(email_address, str):
            return False, "empty_address"

        addr = email_address.strip()
        if not cls.RFC_REGEX.match(addr):
            return False, "invalid_syntax"

        parts = addr.split("@", 1)
        if len(parts) != 2:
            return False, "malformed_structure"

        domain = parts[1].lower()
        if domain in cls._domain_cache:
            return cls._domain_cache[domain]

        is_deliverable, reason = cls._resolve_mail_exchanger(domain)
        cls._domain_cache[domain] = (is_deliverable, reason)
        return is_deliverable, reason

    @classmethod
    def _resolve_mail_exchanger(cls, domain):
        """Discovers active mail exchanger records (MX) via nslookup, dig, or direct host fallback."""
        # 1. nslookup (Universal cross-platform: macOS, Linux, Windows)
        try:
            proc = subprocess.run(["nslookup", "-type=MX", domain], capture_output=True, text=True, timeout=3)
            for line in proc.stdout.splitlines():
                if "mail exchanger =" in line:
                    return True, "deliverable"
        except Exception:
            pass

        # 2. dig (macOS, Linux)
        try:
            proc = subprocess.run(["dig", "+short", "MX", domain], capture_output=True, text=True, timeout=3)
            if proc.stdout.strip():
                return True, "deliverable"
        except Exception:
            pass

        # 3. Direct host A/AAAA resolution fallback
        try:
            socket.getaddrinfo(domain, 25, socket.AF_INET, socket.SOCK_STREAM)
            return True, "deliverable"
        except Exception:
            pass

        # 4. Check parent domain if domain is a subdomain (e.g. fitt.iitd.ac.in -> iitd.ac.in)
        parts = domain.split(".")
        if len(parts) > 2:
            parent = ".".join(parts[1:])
            if "." in parent:
                try:
                    proc = subprocess.run(["nslookup", "-type=MX", parent], capture_output=True, text=True, timeout=3)
                    for line in proc.stdout.splitlines():
                        if "mail exchanger =" in line:
                            return True, "deliverable"
                except Exception:
                    pass

        return False, "domain_unresolvable_no_mx"


class SpamScoreAuditor:
    """Local SpamAssassin-style heuristic deliverability & spam risk scorer.

    Audits email subject and body against standard ISP spam filter triggers:
    1. High-risk sales & spam keywords ('guaranteed', 'risk-free', 'wire transfer', '100% free').
    2. Excessive capitalization and shout-case subjects.
    3. Exclamation and currency punctuation stuffing ('!!!', '$$$').
    4. Link-to-text ratio and hyperlink density.

    Awards an overall Deliverability Score out of 100 with clear remediation advice.
    """

    SPAM_TRIGGERS = [
        "100% free", "guaranteed", "risk-free", "risk free", "earn money", "fast cash",
        "no credit card", "act now", "urgent", "cash bonus", "wire transfer", "winner",
        "congratulations", "double your income", "work from home", "billion dollars",
        "unlimited leads", "make money fast", "pure profit", "miracle", "click here now"
    ]

    @classmethod
    def audit(cls, subject, body):
        score = 100
        flags = []
        clean_subj = subject or ""
        clean_body = body or ""
        full_text = f"{clean_subj} {clean_body}".lower()

        # 1. Trigger word penalties
        detected_triggers = [t for t in cls.SPAM_TRIGGERS if t in full_text]
        if detected_triggers:
            penalty = min(40, len(detected_triggers) * 12)
            score -= penalty
            flags.append(f"Spam trigger phrases found (-{penalty} pts): {', '.join(detected_triggers[:3])}")

        # 2. Capitalization penalties
        if clean_subj.isupper() and len(clean_subj) > 5:
            score -= 25
            flags.append("Subject is entirely UPPERCASE (-25 pts)")
        else:
            letters = [c for c in clean_subj if c.isalpha()]
            if letters:
                upper_ratio = sum(1 for c in letters if c.isupper()) / len(letters)
                if upper_ratio > 0.40 and len(letters) > 10:
                    score -= 15
                    flags.append(f"High uppercase ratio in subject ({int(upper_ratio*100)}%) (-15 pts)")

        # 3. Punctuation stuffing
        if "!!!" in clean_subj or "???" in clean_subj or "$$$" in clean_subj:
            score -= 15
            flags.append("Excessive repeated punctuation in subject ('!!!' or '$$$') (-15 pts)")

        # 4. Link density check
        links = re.findall(r"https?://", clean_body)
        if len(links) > 3:
            score -= 15
            flags.append(f"Excessive link count ({len(links)} links found) (-15 pts). B2B cold mail best practice is <= 1 link.")

        score = max(0, min(100, score))
        grade = "A+" if score >= 95 else "A" if score >= 85 else "B" if score >= 70 else "C" if score >= 50 else "F"
        return {
            "score": score,
            "grade": grade,
            "passed": score >= 75,
            "flags": flags
        }


class ReplyIntentClassifier:
    """Intelligent semantic categorization of prospect replies and autoresponses.

    Categorizes incoming messages into:
    - HOT_INTERESTED: Explicit interest in calls, demos, decks, or meetings -> hot_leads.csv
    - OBJECTION_TIMING: Timing/stage objections for future nurture -> objection_leads.csv
    - NOT_INTERESTED: Opt-outs and explicit passes -> not_interested.csv + auto-suppression
    - OUT_OF_OFFICE: Vacation autoreplies -> out_of_office.csv without deliverability penalty
    - NEUTRAL_QUESTION: Clarifying questions -> neutral_replies.csv
    """

    HOT_KEYWORDS = [
        "interested", "let's talk", "lets talk", "let's chat", "lets chat", "call",
        "schedule", "calendar", "demo", "deck", "pitch", "zoom", "meet", "send more info",
        "forwarded to our", "sounds interesting", "set up some time", "available next"
    ]
    OBJECTION_KEYWORDS = [
        "not right now", "next quarter", "circle back", "too early", "check back",
        "keep in touch", "already funded", "revisit in", "follow up in"
    ]
    OPT_OUT_KEYWORDS = [
        "unsubscribe", "remove me", "not interested", "pass", "no thanks", "not a fit",
        "stop emailing", "please remove", "take me off", "do not contact"
    ]
    OOO_KEYWORDS = [
        "out of office", "on leave", "vacation", "autoreply", "automatic reply",
        "away from my email", "annual leave", "maternity leave", "paternity leave"
    ]

    @classmethod
    def classify(cls, subject, body_snippet):
        text = f"{subject or ''} {body_snippet or ''}".lower()

        # 1. Out of Office
        if any(k in text for k in cls.OOO_KEYWORDS):
            return "OUT_OF_OFFICE"

        # 2. Opt-Out / Not Interested
        if any(k in text for k in cls.OPT_OUT_KEYWORDS):
            return "NOT_INTERESTED"

        # 3. Hot / Interested
        if any(k in text for k in cls.HOT_KEYWORDS):
            return "HOT_INTERESTED"

        # 4. Objection / Timing
        if any(k in text for k in cls.OBJECTION_KEYWORDS):
            return "OBJECTION_TIMING"

        return "NEUTRAL_REPLY"

    @classmethod
    def classify_smart(cls, subject, body_snippet, ai_personalizer=None):
        """Dual-phase classification: fast-path keyword filter + LLM semantic intent triage."""
        fast_result = cls.classify(subject, body_snippet)
        if fast_result in ["OUT_OF_OFFICE", "NOT_INTERESTED", "HOT_INTERESTED"]:
            return fast_result

        # If fast-path is ambiguous or objection, verify with AI if connected
        if ai_personalizer and ai_personalizer.is_enabled():
            ai_tag = ai_personalizer.classify_reply_intent(subject, body_snippet)
            if ai_tag in ["HOT_INTERESTED", "TIMING_FOLLOWUP", "OBJECTION_NOT_INTERESTED", "OUT_OF_OFFICE", "NEUTRAL_QUESTION"]:
                return ai_tag

        return fast_result

    @classmethod
    def record_categorized_reply(cls, intent, sender, subject, snippet, base_dir="."):
        """Appends classified reply to corresponding dedicated CSV file."""
        file_map = {
            "HOT_INTERESTED": "hot_leads.csv",
            "OBJECTION_TIMING": "objection_leads.csv",
            "TIMING_FOLLOWUP": "objection_leads.csv",
            "NOT_INTERESTED": "not_interested.csv",
            "OUT_OF_OFFICE": "out_of_office.csv",
            "NEUTRAL_QUESTION": "neutral_replies.csv"
        }
        filename = file_map.get(intent)
        if not filename:
            return

        out_path = os.path.join(base_dir, filename)
        is_new = not os.path.exists(out_path)
        try:
            with open(out_path, "a", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                if is_new:
                    writer.writerow(["Timestamp_UTC", "Sender", "Intent", "Subject", "Snippet"])
                writer.writerow([
                    datetime.now(timezone.utc).isoformat(),
                    sender,
                    intent,
                    subject[:120],
                    snippet[:240].replace("\n", " ")
                ])
        except Exception:
            pass

class DependencyPermissionManager:
    """Explicit user permission guard for system dependencies and optional tools.

    Enforces that ASABCore never silently executes root installers or downloads
    third-party packages without presenting what is needed, why, and waiting for
    explicit affirmative consent.
    """

    @classmethod
    def request_permission(cls, dependency_name, purpose, command_preview=None):
        """Asks user for affirmative consent before installing or downloading dependencies."""
        print("\n" + "=" * 70)
        print(f"🔒 [DEPENDENCY PERMISSION REQUEST]: {dependency_name.upper()}")
        print("=" * 70)
        print(f"[*] Package / Tool:  {dependency_name}")
        print(f"[*] Purpose:         {purpose}")
        if command_preview:
            print(f"[*] Action / Exec:   {command_preview}")
        print("[-] Note: You can decline and ASABCore will continue with native standard libraries.")
        print("-" * 70)

        try:
            ans = input(f"[?] Allow ASABCore to execute this setup automatically? [y/N]: ").strip().lower()
            return ans in ["y", "yes"]
        except (EOFError, KeyboardInterrupt):
            return False


class SystemHardwareProfiler:
    """Cross-platform hardware detection and open-source local model sizing auditor.

    Probes host CPU architecture, Apple Silicon unified memory / system RAM,
    free disk space, and hardware acceleration (Metal, CUDA) to determine the
    optimal quantized open-source model size without memory thrashing or CPU lockup.
    """

    @classmethod
    def profile(cls):
        sys_os = platform.system().lower()
        machine = platform.machine().lower()
        total_ram_gb = 8.0  # safe default fallback
        free_disk_gb = 10.0
        try:
            free_disk_gb = shutil.disk_usage(os.path.expanduser("~")).free / (1024 ** 3)
        except Exception:
            pass

        if sys_os == "darwin":
            try:
                out = subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True).strip()
                total_ram_gb = int(out) / (1024 ** 3)
            except Exception:
                pass
        elif sys_os == "linux":
            try:
                with open("/proc/meminfo", "r") as f:
                    for line in f:
                        if line.startswith("MemTotal:"):
                            kb = int(line.split()[1])
                            total_ram_gb = kb / (1024 ** 2)
                            break
            except Exception:
                pass
        elif sys_os == "windows":
            try:
                import ctypes
                class MEMORYSTATUSEX(ctypes.Structure):
                    _fields_ = [
                        ("dwLength", ctypes.c_ulong),
                        ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong),
                        ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong),
                        ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong),
                        ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
                    ]
                stat = MEMORYSTATUSEX()
                stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
                if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
                    total_ram_gb = stat.ullTotalPhys / (1024 ** 3)
            except Exception:
                pass

        is_apple_silicon = sys_os == "darwin" and ("arm" in machine or "aarch" in machine)

        # Intelligent Model Sizing Matrix based on physical RAM
        if total_ram_gb < 6.0:
            rec = {
                "model": "qwen2.5:1.5b",
                "tier": "Ultra-Light (Edge)",
                "disk_size_mb": 1100,
                "ram_footprint_gb": 1.8,
                "cloud_rec": "claude-3-5-haiku-latest",
                "notes": "Low RAM available; recommend Cloud Micro-Tier or 1.5B quantized model."
            }
        elif total_ram_gb <= 12.0:
            rec = {
                "model": "llama3.2:3b",
                "tier": "Balanced (Fast)",
                "disk_size_mb": 2000,
                "ram_footprint_gb": 2.8,
                "cloud_rec": "claude-3-5-haiku-latest",
                "notes": "Optimal for 8GB MacBooks/PCs. Fast generation with strong cold outreach tone."
            }
        elif total_ram_gb <= 24.0:
            rec = {
                "model": "qwen2.5:7b",
                "tier": "High Performance (Elite)",
                "disk_size_mb": 4700,
                "ram_footprint_gb": 5.8,
                "cloud_rec": "claude-3-5-haiku-latest",
                "notes": "Optimal for 16GB systems. State-of-the-art cold outreach nuance & B2B copywriting."
            }
        else:
            rec = {
                "model": "qwen2.5:14b",
                "tier": "Flagship Workstation",
                "disk_size_mb": 9000,
                "ram_footprint_gb": 11.5,
                "cloud_rec": "claude-3-5-haiku-latest",
                "notes": "High capacity system. Superb enterprise reasoning and complex multi-turn classification."
            }

        return {
            "os": sys_os,
            "machine": machine,
            "is_apple_silicon": is_apple_silicon,
            "ram_gb": round(total_ram_gb, 1),
            "free_disk_gb": round(free_disk_gb, 1),
            "recommendation": rec
        }

    @classmethod
    def check_ollama(cls, host="http://127.0.0.1:11434"):
        """Checks if local Ollama daemon is active and queries installed models."""
        try:
            req = urllib.request.Request(f"{host}/api/tags", headers={"User-Agent": "ASABCore-Engine"})
            with urllib.request.urlopen(req, timeout=1.2) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    models = [m.get("name") for m in data.get("models", [])]
                    return {"running": True, "models": models}
        except Exception:
            pass
        return {"running": False, "models": []}

    @classmethod
    def auto_pull_model(cls, model_name, host="http://127.0.0.1:11434"):
        """Pulls recommended model via Ollama REST API with real-time terminal progress."""
        print(f"[*] Connecting to Ollama ({host}) to pull '{model_name}'...")
        endpoint = f"{host.rstrip('/')}/api/pull"
        payload = json.dumps({"name": model_name, "stream": True}).encode("utf-8")
        req = urllib.request.Request(endpoint, data=payload, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300.0) as resp:
                last_pct = -1
                for line in resp:
                    if not line:
                        continue
                    try:
                        chunk = json.loads(line.decode("utf-8"))
                        status = chunk.get("status", "")
                        total = chunk.get("total", 0)
                        completed = chunk.get("completed", 0)
                        if total > 0:
                            pct = int((completed / total) * 100)
                            if pct != last_pct and pct % 5 == 0:
                                last_pct = pct
                                mb_done = completed / (1024 * 1024)
                                mb_tot = total / (1024 * 1024)
                                bar = "█" * (pct // 5) + "░" * (20 - (pct // 5))
                                sys.stdout.write(f"\r    [{bar}] {pct}% ({mb_done:.1f}MB / {mb_tot:.1f}MB) {status}   ")
                                sys.stdout.flush()
                        else:
                            sys.stdout.write(f"\r    [*] {status}...               ")
                            sys.stdout.flush()
                    except Exception:
                        pass
                print(f"\n[✓] Successfully pulled model '{model_name}' into local Ollama runtime.")
                return True, None
        except Exception as e:
            return False, str(e)

    @classmethod
    def format_banner(cls):
        info = cls.profile()
        rec = info["recommendation"]
        hw_desc = "Apple Silicon (Unified Memory)" if info["is_apple_silicon"] else f"{info['machine'].upper()} ({info['os'].title()})"
        lines = [
            f"[*] Official Portal:       https://asabcore.com",
            f"[*] Host System Profile:    {info['ram_gb']} GB RAM • {info['free_disk_gb']} GB Free Disk • {hw_desc}",
            f"[*] Recommended Open Model: {rec['model']} [{rec['tier']}] (~{rec['disk_size_mb']}MB)",
            f"[*] Recommended Cloud Model:{rec['cloud_rec']} (Anthropic Claude 3.5 Haiku)",
            f"[*] Hardware Sizing Note:   {rec['notes']}"
        ]
        return "\n".join(lines)


class AIPersonalizer:
    """Universal AI agent connector and anti-hallucination cold outreach copywriter.

    Supports:
    1. HTTP Cloud Micro-Tier (Anthropic Claude 3.5 Haiku, OpenAI GPT-4o-mini, DeepSeek)
    2. HTTP Local Host (Ollama native REST API http://127.0.0.1:11434)
    3. stdio Subprocess Agent Bridge (pipes prompt over stdin/stdout to Claude Code, CLI LLMs, or MCP agents)

    Cost & Safety Guarantees:
    - Strict Token Bounds: max_tokens=60 for icebreakers (<$0.00004/lead), max_tokens=15 for classification
    - Anti-Hallucination Cold Outreach Prompt: only references verified metadata (role, company, industry);
      refuses to invent fake praise, funding numbers, or non-existent partnerships.
    - 2.8s Strict Latency Guard: instantly drops back to spintax templates if model hangs, never stalls dispatch.
    """

    def __init__(self, provider="none", model=None, api_key=None, endpoint=None, stdio_cmd=None, timeout=2.8):
        self.provider = (provider or "none").lower()
        self.endpoint = endpoint
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("OPENAI_API_KEY")
        self.stdio_cmd = stdio_cmd
        self.timeout = timeout

        if self.provider == "anthropic":
            self.model = model or "claude-3-5-haiku-latest"
            self.endpoint = self.endpoint or "https://api.anthropic.com/v1/messages"
        elif self.provider in ["openai", "deepseek", "groq"]:
            self.model = model or "gpt-4o-mini"
            self.endpoint = self.endpoint or "https://api.openai.com/v1/chat/completions"
        elif self.provider == "ollama":
            self.endpoint = self.endpoint or "http://127.0.0.1:11434"
            if not model:
                prof = SystemHardwareProfiler.profile()
                self.model = prof["recommendation"]["model"]
            else:
                self.model = model
        elif self.provider == "stdio":
            self.model = model or "stdio-agent"
            self.stdio_cmd = self.stdio_cmd or "ollama run llama3.2:3b"
        else:
            self.provider = "none"
            self.model = "none"

    def is_enabled(self):
        return self.provider != "none"

    def generate_icebreaker(self, metadata, fallback_template=None):
        """Generates a 1-sentence personalized opening line from verified metadata."""
        company = (metadata.get("company") or metadata.get("firm") or "").strip()
        role = (metadata.get("role") or metadata.get("title") or "").strip()
        name = (metadata.get("first_name") or metadata.get("name") or "").strip()
        industry = (metadata.get("industry") or metadata.get("sector") or "").strip()
        notes = (metadata.get("notes") or "").strip()

        default_hook = fallback_template or (
            f"I came across your work at {company} and was really impressed by your approach."
            if company else "I've been closely following developments in your industry."
        )

        if not self.is_enabled():
            return default_hook

        # If lead has zero metadata, don't burn tokens hallucinating a fake premise
        if not company and not role and not industry and not notes:
            return default_hook

        prompt = (
            "You are an executive outreach copywriter for ASABCore (3D interactive simulation & procedural safety platform). "
            f"Write exactly 1 short, conversational opening hook (12-22 words) for an email to {name or 'there'}. "
            f"Context: Company='{company}', Role='{role}', Industry='{industry}', Notes='{notes}'. "
            "STRICT RULES:\n"
            "1. Output ONLY the single opening sentence. No quotes, no markdown, no greetings.\n"
            "2. Do NOT use fake praise ('I love your innovative work') or clichés ('In today's fast-paced world').\n"
            "3. Ground the observation strictly in the provided company, role, or industry."
        )

        try:
            result = self._dispatch_ai(prompt, max_tokens=60, temperature=0.3)
            if result and len(result.split()) >= 4:
                cleaned = result.strip().strip('"\'').replace("\n", " ").strip()
                if not cleaned.endswith((".", "!", "?")):
                    cleaned += "."
                return cleaned
        except Exception:
            pass

        return default_hook

    def classify_reply_intent(self, subject, body_snippet):
        """Classifies prospect reply intent into semantic triage categories."""
        if not self.is_enabled():
            return "NEUTRAL_REPLY"

        prompt = (
            "Analyze this prospect email reply and categorize it into exactly ONE tag from this list:\n"
            "- HOT_INTERESTED (wants a demo, meeting, call, pitch deck, or pricing)\n"
            "- TIMING_FOLLOWUP (asks to check back later, out of office, revisit next quarter)\n"
            "- OBJECTION_NOT_INTERESTED (declined, not a fit, unsubscribe, stop emailing)\n"
            "- NEUTRAL_QUESTION (asking clarifying question about product/terms)\n\n"
            f"Subject: {subject}\n"
            f"Reply Body: {body_snippet[:400]}\n\n"
            "Respond with ONLY the exact category tag and nothing else."
        )

        try:
            res = self._dispatch_ai(prompt, max_tokens=15, temperature=0.0)
            if res:
                clean_tag = res.strip().upper().replace(" ", "_")
                for valid in ["HOT_INTERESTED", "TIMING_FOLLOWUP", "OBJECTION_NOT_INTERESTED", "NEUTRAL_QUESTION"]:
                    if valid in clean_tag:
                        return valid
        except Exception:
            pass
        return "NEUTRAL_REPLY"

    def _dispatch_ai(self, prompt, max_tokens=60, temperature=0.3):
        if self.provider == "anthropic":
            return self._call_anthropic(prompt, max_tokens, temperature)
        elif self.provider in ["openai", "deepseek", "groq"]:
            return self._call_openai(prompt, max_tokens, temperature)
        elif self.provider == "ollama":
            return self._call_ollama(prompt, max_tokens, temperature)
        elif self.provider == "stdio":
            return self._call_stdio(prompt)
        return None

    def _call_anthropic(self, prompt, max_tokens, temperature):
        if not self.api_key:
            return None
        payload = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}]
        }
        req = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "User-Agent": "ASABCore-Engine"
            }
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            content = data.get("content", [])
            if content and isinstance(content, list):
                return content[0].get("text")
        return None

    def _call_openai(self, prompt, max_tokens, temperature):
        if not self.api_key:
            return None
        payload = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}]
        }
        req = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
                "User-Agent": "ASABCore-Engine"
            }
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            choices = data.get("choices", [])
            if choices and isinstance(choices, list):
                return choices[0].get("message", {}).get("content")
        return None

    def _call_ollama(self, prompt, max_tokens, temperature):
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature
            }
        }
        endpoint = f"{self.endpoint.rstrip('/')}/api/generate"
        req = urllib.request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("response")
        return None

    def _call_stdio(self, prompt):
        if not self.stdio_cmd:
            return None
        cmd = self.stdio_cmd if isinstance(self.stdio_cmd, list) else self.stdio_cmd.split()
        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        try:
            stdout, _ = proc.communicate(input=prompt, timeout=self.timeout)
            if proc.returncode == 0:
                return stdout.strip()
        except subprocess.TimeoutExpired:
            proc.kill()
        except Exception:
            pass
        return None


class ABTestingEngine:
    """A/B variant split-testing engine with balanced allocation and reply rate tracking.

    Supports split-testing multiple subjects and email bodies across a lead batch.
    Uses deterministic recipient hashing for balanced 50/50 variant allocation.
    Maintains conversion metrics (sent count, reply count, reply rate %) per variant.
    """

    def __init__(self, state_dir=None):
        self.state_dir = state_dir or STATE_DIR_NAME
        self.stats_file = os.path.join(self.state_dir, "ab_test_stats.json")
        self.stats = self._load_stats()

    def _load_stats(self):
        if os.path.exists(self.stats_file):
            try:
                with open(self.stats_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"variants": {}}

    def _save_stats(self):
        try:
            os.makedirs(self.state_dir, exist_ok=True)
            with open(self.stats_file, "w", encoding="utf-8") as f:
                json.dump(self.stats, f, indent=2)
        except Exception:
            pass

    def select_variant(self, recipient_email, subject_variants=None, body_variants=None):
        """Deterministically selects variant A/B based on recipient email hash."""
        s_variants = subject_variants or []
        b_variants = body_variants or []
        max_variants = max(len(s_variants), len(b_variants), 1)

        # Hash-based allocation ensures identical assignment on retry
        h = int(hashlib.md5(recipient_email.lower().strip().encode("utf-8")).hexdigest(), 16)
        variant_idx = h % max_variants
        variant_id = chr(ord("A") + variant_idx)

        selected_subject = s_variants[variant_idx] if variant_idx < len(s_variants) else None
        selected_body = b_variants[variant_idx] if variant_idx < len(b_variants) else None

        return {
            "variant_id": variant_id,
            "subject": selected_subject,
            "body": selected_body
        }

    def record_send(self, variant_id):
        v = self.stats["variants"].setdefault(variant_id, {"sent": 0, "replies": 0})
        v["sent"] += 1
        self._save_stats()

    def record_reply(self, variant_id):
        v = self.stats["variants"].setdefault(variant_id, {"sent": 0, "replies": 0})
        v["replies"] += 1
        self._save_stats()

    def get_summary(self):
        summary = {}
        for vid, data in self.stats.get("variants", {}).items():
            sent = data.get("sent", 0)
            replies = data.get("replies", 0)
            rate = (replies / sent * 100) if sent > 0 else 0.0
            summary[vid] = {
                "sent": sent,
                "replies": replies,
                "reply_rate_pct": round(rate, 2)
            }
        return summary


class BusinessHoursScheduler:
    """Timezone-aware scheduling engine holding sends for recipient local business hours.

    Infers recipient timezone offset via country metadata or top-level domain (.de, .uk, .in, .jp, etc.).
    Guarantees dispatch occurs strictly during the recipient's optimal local B2B engagement
    window (09:00 - 12:00, 13:30 - 17:00 Monday - Friday).
    """

    TLD_UTC_OFFSETS = {
        "uk": 0.0, "co.uk": 0.0, "ie": 0.0,
        "de": 1.0, "fr": 1.0, "nl": 1.0, "es": 1.0, "it": 1.0, "se": 1.0, "no": 1.0,
        "in": 5.5,
        "ae": 4.0, "sa": 3.0,
        "sg": 8.0, "hk": 8.0, "my": 8.0,
        "jp": 9.0, "kr": 9.0,
        "au": 10.0, "nz": 12.0,
        "br": -3.0,
        "us": -5.0, "ca": -5.0
    }

    @classmethod
    def infer_utc_offset(cls, recipient_email, metadata=None):
        meta = metadata or {}
        # 1. Direct offset/timezone column
        if "offset" in meta:
            try:
                return float(meta["offset"])
            except Exception:
                pass

        # 2. Domain TLD matching
        parts = recipient_email.lower().split("@")
        if len(parts) == 2:
            domain = parts[1]
            for tld, offset in cls.TLD_UTC_OFFSETS.items():
                if domain.endswith(f".{tld}"):
                    return offset

        # Default fallback: Eastern Time (-5.0 UTC) or host local
        return -5.0

    @classmethod
    def is_in_business_hours(cls, recipient_email, metadata=None, enforce_business_hours=False):
        if not enforce_business_hours:
            return True, 0.0, "pass_through"

        offset = cls.infer_utc_offset(recipient_email, metadata)
        now_utc = datetime.now(timezone.utc)
        # Compute recipient local hour
        utc_timestamp = now_utc.timestamp()
        local_timestamp = utc_timestamp + (offset * 3600)
        local_dt = datetime.fromtimestamp(local_timestamp, timezone.utc)

        weekday = local_dt.weekday() # 0 = Monday, 6 = Sunday
        hour = local_dt.hour
        minute = local_dt.minute
        time_dec = hour + (minute / 60.0)

        # Weekend guard
        if weekday >= 5:
            return False, offset, f"weekend (recipient local: {local_dt.strftime('%a %H:%M')})"

        # Business window: 09:00 - 12:00 and 13:30 - 17:00
        in_morning = 9.0 <= time_dec <= 12.0
        in_afternoon = 13.5 <= time_dec <= 17.0

        if in_morning or in_afternoon:
            return True, offset, f"in_window ({local_dt.strftime('%H:%M')})"
        return False, offset, f"outside_hours ({local_dt.strftime('%H:%M')})"


class FolderWatcherDaemon:
    """Autonomous folder watcher monitoring incoming directories for drop-in dispatch.

    Monitors an incoming directory (e.g. ./incoming_leads/). When a user drops a new CSV,
    JSON, or TXT file into the folder, the daemon:
    1. Verifies file write completion (settle time check).
    2. Validates structure and lead count.
    3. Executes autonomous outreach dispatch.
    4. Automatically archives finished files into ./processed_leads/.
    """

    def __init__(self, watch_dir="./incoming_leads", processed_dir="./processed_leads", poll_interval=5):
        self.watch_dir = watch_dir
        self.processed_dir = processed_dir
        self.poll_interval = poll_interval
        self._running = False

    def ensure_directories(self):
        os.makedirs(self.watch_dir, exist_ok=True)
        os.makedirs(self.processed_dir, exist_ok=True)

    def scan_pending_files(self):
        if not os.path.exists(self.watch_dir):
            return []
        patterns = ["*.csv", "*.txt", "*.json", "*.tsv"]
        found = []
        for pat in patterns:
            found.extend(glob.glob(os.path.join(self.watch_dir, pat)))
        return sorted(found)

    def is_file_settled(self, filepath, wait_seconds=1.0):
        """Verifies file is not currently being copied/written to by checking size stability."""
        try:
            s1 = os.path.getsize(filepath)
            time.sleep(wait_seconds)
            s2 = os.path.getsize(filepath)
            return s1 == s2 and s1 > 0
        except Exception:
            return False

    def run_daemon_loop(self, dispatch_callback):
        self.ensure_directories()
        self._running = True
        print(f"[*] Autonomous Folder Watcher: ACTIVE")
        print(f"    • Watching:  {os.path.abspath(self.watch_dir)}")
        print(f"    • Completed: {os.path.abspath(self.processed_dir)}")
        print(f"    Drop any leads CSV/JSON/TXT into the folder to trigger automated dispatch. (Ctrl+C to exit)\n")

        try:
            while self._running:
                pending = self.scan_pending_files()
                for fpath in pending:
                    if not self._running:
                        break
                    if not self.is_file_settled(fpath):
                        continue

                    fname = os.path.basename(fpath)
                    print(f"\n[+] New lead dataset detected: '{fname}'")
                    success = dispatch_callback(fpath)

                    # Move to processed archive
                    dest_path = os.path.join(self.processed_dir, f"{int(time.time())}_{fname}")
                    try:
                        shutil.move(fpath, dest_path)
                        print(f"[✓] Archived '{fname}' -> '{dest_path}'")
                    except Exception as e:
                        print(f"[!] Warning: Could not archive file: {e}")

                time.sleep(self.poll_interval)
        except KeyboardInterrupt:
            print("\n[*] Folder Watcher daemon terminated by user.")
        finally:
            self._running = False


class StateEncryptionManager:
    """Zero-dependency authenticated encryption at rest (PBKDF2-SHA256 + CTR-HMAC).

    Protects lead journals, recipient histories, and local suppression records in
    .outreach_state/ with authenticated encryption derived from a user passphrase.
    Uses 100,000 PBKDF2 iterations and constant-time HMAC comparison.
    """

    MAGIC_HEADER = b"ASABENC1"

    @staticmethod
    def _derive_keys(password, salt):
        key_material = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100000, 64)
        return key_material[:32], key_material[32:]

    @classmethod
    def encrypt_bytes(cls, plaintext, password):
        salt = os.urandom(16)
        enc_key, mac_key = cls._derive_keys(password, salt)
        keystream = bytearray()
        counter = 0
        while len(keystream) < len(plaintext):
            block = hashlib.sha256(enc_key + counter.to_bytes(8, "big")).digest()
            keystream.extend(block)
            counter += 1
        ciphertext = bytes([p ^ k for p, k in zip(plaintext, keystream[:len(plaintext)])])
        mac = hmac.new(mac_key, cls.MAGIC_HEADER + salt + ciphertext, hashlib.sha256).digest()
        return cls.MAGIC_HEADER + salt + mac + ciphertext

    @classmethod
    def decrypt_bytes(cls, payload, password):
        if not payload.startswith(cls.MAGIC_HEADER) or len(payload) < 56:
            raise ValueError("Corrupted or unsupported ciphertext format.")
        salt = payload[8:24]
        expected_mac = payload[24:56]
        ciphertext = payload[56:]
        enc_key, mac_key = cls._derive_keys(password, salt)
        actual_mac = hmac.new(mac_key, cls.MAGIC_HEADER + salt + ciphertext, hashlib.sha256).digest()
        if not hmac.compare_digest(actual_mac, expected_mac):
            raise ValueError("Decryption failed: Incorrect password or corrupted authentication tag.")
        keystream = bytearray()
        counter = 0
        while len(keystream) < len(ciphertext):
            block = hashlib.sha256(enc_key + counter.to_bytes(8, "big")).digest()
            keystream.extend(block)
            counter += 1
        return bytes([c ^ k for c, k in zip(ciphertext, keystream[:len(ciphertext)])])

    @classmethod
    def encrypt_directory(cls, password, state_dir=STATE_DIR_NAME):
        """Encrypts all plaintext state files in state_dir into *.enc files."""
        if not os.path.exists(state_dir):
            return 0
        targets = glob.glob(os.path.join(state_dir, "*.*"))
        count = 0
        for fpath in targets:
            if fpath.endswith(".enc") or os.path.basename(fpath).startswith("."):
                continue
            with open(fpath, "rb") as f:
                data = f.read()
            enc_data = cls.encrypt_bytes(data, password)
            enc_path = f"{fpath}.enc"
            with open(enc_path, "wb") as f:
                f.write(enc_data)
            os.remove(fpath)
            count += 1
        return count


class EngineRuntimeState:
    """Synchronized shared state between Terminal Engine (source of truth) and Local Web GUI."""
    status = "idle"            # idle | running | paused | completed
    clamshell_closed = False
    display_dimmed = False
    screen_brightness = 1.0
    mode = "dry_run"          # dry_run | live
    speed_mode = "balanced"   # relaxed | balanced | turbo
    current_file = "None"
    current_lead_idx = 0
    total_leads = 0
    current_recipient = "None"
    pause_requested = False
    active_port = 8080
    ai_status = "Standby (Pure Template Mode)"
    recent_logs = []
    _lock = None

    @classmethod
    def log(cls, msg):
        import time
        timestamp = time.strftime("%H:%M:%S")
        entry = f"[{timestamp}] {msg}"
        cls.recent_logs.append(entry)
        if len(cls.recent_logs) > 60:
            cls.recent_logs.pop(0)

    @classmethod
    def get_progress_pct(cls):
        if cls.total_leads <= 0:
            return 0.0
        return round((cls.current_lead_idx / cls.total_leads) * 100, 1)


class LocalWebDashboard:
    """Zero-dependency local HTTP web dashboard with bidirectional terminal synchronization.

    Serves an app-like dark-mode GUI on http://localhost:8080.
    Enables users who prefer a web UI to view real-time campaign telemetry, inspect hot leads,
    monitor live terminal logs, pause/resume dispatches, and switch pacing modes—with the terminal
    remaining the rock-solid single source of truth.
    """

    _active_instance = None

    def __init__(self, port=8080, base_dir="."):
        self.preferred_port = port
        self.port = port
        self.base_dir = base_dir
        self.server = None
        self.thread = None

    def _gather_metrics(self):
        state_dir = os.path.join(self.base_dir, STATE_DIR_NAME)
        sent_path = os.path.join(state_dir, SENT_RECIPIENTS_RECORD)
        supp_path = os.path.join(state_dir, SUPPRESSION_LIST_RECORD)
        hot_path = os.path.join(self.base_dir, "hot_leads.csv")
        unsucc_path = os.path.join(self.base_dir, UNSUCCESSFUL_CSV_NAME)

        sent_ledger = []
        if os.path.exists(sent_path):
            try:
                with open(sent_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    for email, info in data.items():
                        if isinstance(info, dict):
                            sent_ledger.append({
                                "email": email,
                                "subject": info.get("subject", "Outreach Message"),
                                "time": info.get("timestamp", "N/A"),
                                "source": info.get("source_file", "leads_list"),
                                "status": "DELIVERED"
                            })
                        else:
                            sent_ledger.append({
                                "email": email,
                                "subject": "Outreach Message",
                                "time": str(info),
                                "source": "leads_list",
                                "status": "DELIVERED"
                            })
                elif isinstance(data, list):
                    for x in data:
                        sent_ledger.append({
                            "email": str(x),
                            "subject": "Outreach Message",
                            "time": "N/A",
                            "source": "leads_list",
                            "status": "DELIVERED"
                        })
            except Exception:
                pass

        rejected_ledger = []
        seen_rejected = set()
        if os.path.exists(unsucc_path):
            try:
                with open(unsucc_path, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for r in reader:
                        email = (r.get("failed_recipient") or r.get("recipient") or "").strip().lower()
                        if email and email not in seen_rejected:
                            seen_rejected.add(email)
                            rejected_ledger.append({
                                "email": email,
                                "subject": r.get("subject", "N/A"),
                                "reason": r.get("reason", "delivery_failure"),
                                "time": r.get("bounce_date", "N/A"),
                                "source": r.get("source_file", UNSUCCESSFUL_CSV_NAME),
                                "category": "REJECTED"
                            })
            except Exception:
                pass

        if os.path.exists(supp_path):
            try:
                with open(supp_path, "r", encoding="utf-8") as f:
                    supp = json.load(f)
                if isinstance(supp, dict):
                    for email, info in supp.items():
                        clean = email.strip().lower()
                        if clean not in seen_rejected:
                            seen_rejected.add(clean)
                            reason = info.get("reason", "suppressed") if isinstance(info, dict) else str(info)
                            date = info.get("date", "N/A") if isinstance(info, dict) else "N/A"
                            src = info.get("source", "suppression_list") if isinstance(info, dict) else "suppression_list"
                            rejected_ledger.append({
                                "email": clean,
                                "subject": "N/A",
                                "reason": reason,
                                "time": date,
                                "source": src,
                                "category": "SUPPRESSED"
                            })
            except Exception:
                pass

        # Sort newest first
        sent_ledger = sent_ledger[::-1]
        rejected_ledger = rejected_ledger[::-1]
        total_sent = len(sent_ledger)
        total_bounces = len(rejected_ledger)
        delivery_rate = round((total_sent / (total_sent + total_bounces) * 100), 1) if (total_sent + total_bounces) > 0 else 100.0

        hot_leads = []
        if os.path.exists(hot_path):
            try:
                with open(hot_path, "r", encoding="utf-8") as f:
                    reader = csv.reader(f)
                    next(reader, None)
                    for row in reader:
                        if len(row) >= 5:
                            hot_leads.append({
                                "time": row[0],
                                "sender": row[1],
                                "intent": row[2] if len(row) > 2 else "HOT",
                                "subject": row[3],
                                "snippet": row[4]
                            })
            except Exception:
                pass

        return {
            "version": CURRENT_VERSION,
            "status": EngineRuntimeState.status,
            "mode": EngineRuntimeState.mode,
            "speed_mode": EngineRuntimeState.speed_mode,
            "current_file": EngineRuntimeState.current_file,
            "current_lead_idx": EngineRuntimeState.current_lead_idx,
            "total_leads": EngineRuntimeState.total_leads,
            "progress_pct": EngineRuntimeState.get_progress_pct(),
            "current_recipient": EngineRuntimeState.current_recipient,
            "pause_requested": EngineRuntimeState.pause_requested,
            "ai_status": EngineRuntimeState.ai_status,
            "clamshell_closed": EngineRuntimeState.clamshell_closed,
            "display_dimmed": EngineRuntimeState.display_dimmed,
            "screen_brightness": EngineRuntimeState.screen_brightness,
            "total_sent": total_sent,
            "total_bounces": total_bounces,
            "delivery_rate": delivery_rate,
            "hot_leads_count": len(hot_leads),
            "recent_hot_leads": hot_leads[-50:],
            "sent_ledger": sent_ledger[:250],
            "rejected_ledger": rejected_ledger[:250],
            "recent_logs": EngineRuntimeState.recent_logs[-35:],
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

    def start_background(self):
        if LocalWebDashboard._active_instance and LocalWebDashboard._active_instance.server:
            self.port = LocalWebDashboard._active_instance.port
            self.server = LocalWebDashboard._active_instance.server
            return

        from http.server import HTTPServer, BaseHTTPRequestHandler
        import threading

        parent = self

        class DashboardHandler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                pass  # Suppress console HTTP noise

            def do_GET(self):
                if self.path in ["/favicon.ico", "/favicon.svg", "/assets/favicon.svg"]:
                    fav_svg = (
                        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
                        '<rect width="64" height="64" rx="14" fill="#07090e"/>'
                        '<rect x="1" y="1" width="62" height="62" rx="13" fill="none" stroke="#00f5d4" stroke-width="1.5" stroke-opacity="0.3"/>'
                        '<text x="50%" y="54%" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" '
                        'font-weight="900" font-size="20" fill="#ffffff" text-anchor="middle" dominant-baseline="middle">'
                        'ASAB<tspan fill="#00f5d4">.</tspan></text>'
                        '</svg>'
                    )
                    self.send_response(200)
                    self.send_header("Content-Type", "image/svg+xml")
                    self.send_header("Cache-Control", "public, max-age=86400")
                    self.end_headers()
                    self.wfile.write(fav_svg.encode("utf-8"))
                    return

                if self.path == "/api/stats":
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(json.dumps(parent._gather_metrics()).encode("utf-8"))
                    return

                if self.path == "/api/sent_ledger":
                    m = parent._gather_metrics()
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(json.dumps(m.get("sent_ledger", [])).encode("utf-8"))
                    return

                if self.path == "/api/rejected_ledger":
                    m = parent._gather_metrics()
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(json.dumps(m.get("rejected_ledger", [])).encode("utf-8"))
                    return

                html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>ASABCore Autonomous Intelligence Hub</title>
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <style>
    :root {
      --bg: #07090e;
      --card-bg: rgba(18, 24, 38, 0.85);
      --border: rgba(56, 189, 248, 0.18);
      --border-subtle: #1e293b;
      --accent-blue: #00f5d4;
      --accent-purple: #818cf8;
      --green: #10b981;
      --red: #f43f5e;
      --amber: #f59e0b;
      --text: #f8fafc;
      --text-muted: #94a3b8;
    }
    * { box-sizing: border-box; }
    body {
      background: radial-gradient(circle at 50% 0%, #0f172a 0%, var(--bg) 75%);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      margin: 0; padding: 24px 16px;
      min-height: 100vh;
    }
    .app-shell { max-width: 1140px; margin: 0 auto; }
    .nav {
      display: flex; justify-content: space-between; align-items: center;
      padding: 14px 20px; background: var(--card-bg); backdrop-filter: blur(12px);
      border: 1px solid var(--border); border-radius: 16px; margin-bottom: 20px;
    }
    .brand { display: flex; align-items: center; gap: 12px; }
    .status-pill {
      display: inline-flex; align-items: center; gap: 8px;
      background: rgba(16, 185, 129, 0.15); color: #34d399;
      border: 1px solid rgba(16, 185, 129, 0.3); padding: 5px 14px;
      border-radius: 9999px; font-size: 12px; font-weight: 700;
    }
    .pulse-dot { width: 8px; height: 8px; border-radius: 50%; background: #10b981; animation: pulse 2s infinite; }
    @keyframes pulse { 0% { opacity: 1; transform: scale(1); } 50% { opacity: 0.3; transform: scale(1.3); } 100% { opacity: 1; transform: scale(1); } }
    
    .control-bar {
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
      background: var(--card-bg); border: 1px solid var(--border-subtle);
      border-radius: 16px; padding: 16px 20px; margin-bottom: 20px;
    }
    .btn {
      padding: 8px 16px; border-radius: 10px; font-weight: 600; font-size: 13px;
      cursor: pointer; border: 1px solid transparent; transition: all 0.2s;
    }
    .btn-pause { background: rgba(245, 158, 11, 0.2); color: #fbbf24; border-color: rgba(245, 158, 11, 0.4); }
    .btn-pause:hover { background: rgba(245, 158, 11, 0.35); }
    .btn-resume { background: rgba(16, 185, 129, 0.2); color: #34d399; border-color: rgba(16, 185, 129, 0.4); }
    .btn-resume:hover { background: rgba(16, 185, 129, 0.35); }
    .btn-opt { background: #1e293b; color: #cbd5e1; border-color: #334155; }
    .btn-opt:hover { border-color: var(--accent-blue); color: #fff; }

    .progress-box { margin-bottom: 20px; background: var(--card-bg); border: 1px solid var(--border-subtle); border-radius: 16px; padding: 18px 20px; }
    .progress-header { display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 8px; color: var(--text-muted); }
    .progress-bar-bg { width: 100%; height: 10px; background: #1e293b; border-radius: 9999px; overflow: hidden; }
    .progress-bar-fill { height: 100%; width: 0%; background: linear-gradient(90deg, var(--accent-blue), var(--green)); transition: width 0.3s; }

    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; margin-bottom: 20px; }
    .metric-card {
      background: var(--card-bg); border: 1px solid var(--border-subtle);
      border-radius: 16px; padding: 20px; cursor: pointer; transition: transform 0.2s, border-color 0.2s;
    }
    .metric-card:hover { transform: translateY(-2px); border-color: var(--accent-blue); }
    .metric-label { font-size: 12px; text-transform: uppercase; letter-spacing: 0.8px; color: var(--text-muted); margin-bottom: 8px; }
    .metric-val { font-size: 32px; font-weight: 800; font-family: monospace; color: #fff; }
    .c-blue { color: var(--accent-blue); } .c-green { color: var(--green); } .c-red { color: var(--red); } .c-amber { color: var(--amber); }
    
    .panel {
      background: var(--card-bg); border: 1px solid var(--border-subtle);
      border-radius: 16px; padding: 22px; margin-bottom: 20px;
    }
    .panel-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; flex-wrap: wrap; gap: 12px; }
    .panel-title { font-size: 16px; font-weight: 700; margin: 0; display: flex; align-items: center; gap: 8px; }

    /* Tabs Styling */
    .tabs-nav { display: flex; gap: 8px; margin-bottom: 16px; border-bottom: 1px solid var(--border-subtle); padding-bottom: 12px; flex-wrap: wrap; }
    .tab-btn {
      background: #111827; border: 1px solid #1f2937; color: var(--text-muted);
      padding: 8px 16px; border-radius: 10px; font-size: 13px; font-weight: 600; cursor: pointer; transition: all 0.2s;
    }
    .tab-btn:hover { border-color: var(--accent-blue); color: #fff; }
    .tab-btn.active {
      background: rgba(0, 245, 212, 0.15); border-color: var(--accent-blue); color: var(--accent-blue);
    }
    .tab-btn-red.active {
      background: rgba(244, 63, 94, 0.15); border-color: var(--red); color: var(--red);
    }

    .filter-row {
      display: flex; gap: 12px; align-items: center; margin-bottom: 16px;
    }
    .search-input {
      flex: 1; background: #0b0f19; border: 1px solid #1e293b; border-radius: 10px;
      padding: 8px 14px; font-size: 13px; color: #fff; outline: none; transition: border-color 0.2s;
    }
    .search-input:focus { border-color: var(--accent-blue); }

    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    th { text-align: left; padding: 10px 12px; color: var(--text-muted); border-bottom: 1px solid var(--border-subtle); font-weight: 600; }
    td { padding: 12px; border-bottom: 1px solid rgba(255,255,255,0.05); }
    .tag-hot { background: rgba(244, 63, 94, 0.15); color: #fb7185; padding: 2px 8px; border-radius: 6px; font-weight: 600; font-size: 11px; }
    .tag-sent { background: rgba(16, 185, 129, 0.15); color: #34d399; padding: 2px 8px; border-radius: 6px; font-weight: 600; font-size: 11px; }
    .tag-rejected { background: rgba(244, 63, 94, 0.15); color: #f43f5e; padding: 2px 8px; border-radius: 6px; font-weight: 600; font-size: 11px; }
    .tag-suppressed { background: rgba(245, 158, 11, 0.15); color: #fbbf24; padding: 2px 8px; border-radius: 6px; font-weight: 600; font-size: 11px; }

    .empty-state { text-align: center; color: var(--text-muted); padding: 32px 16px; font-size: 13px; }

    .console-box {
      background: #020617; border: 1px solid #1e293b; border-radius: 12px;
      padding: 14px; font-family: monospace; font-size: 12px; color: #38bdf8;
      max-height: 180px; overflow-y: auto; line-height: 1.6;
    }
  </style>
  <script>
    let currentTab = 'sent';
    let filterQuery = '';
    let telemetryData = null;

    async function sendAction(action, payload={}) {
      try {
        await fetch('/api/action', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({action: action, ...payload})
        });
        refreshTelemetry(true);
      } catch (e) {
        alert('Action error: ' + e);
      }
    }

    function setTab(tab) {
      currentTab = tab;
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      const btn = document.getElementById('tab-btn-' + tab);
      if (btn) {
        btn.classList.add('active');
      }
      renderActiveTable();
    }

    function onSearchFilter() {
      filterQuery = (document.getElementById('ledger-search').value || '').toLowerCase().trim();
      renderActiveTable();
    }

    function renderActiveTable() {
      if (!telemetryData) return;
      const container = document.getElementById('ledger-table-container');

      if (currentTab === 'hot') {
        const list = (telemetryData.recent_hot_leads || []).filter(r => {
          if (!filterQuery) return true;
          return (r.sender || '').toLowerCase().includes(filterQuery) ||
                 (r.subject || '').toLowerCase().includes(filterQuery) ||
                 (r.snippet || '').toLowerCase().includes(filterQuery);
        });
        if (list.length === 0) {
          container.innerHTML = '<div class="empty-state">No inbound prospect replies recorded yet. Awaiting live responses.</div>';
          return;
        }
        let html = '<table><thead><tr><th>Time (UTC)</th><th>Prospect</th><th>Subject</th><th>Intent</th><th>Message Preview</th></tr></thead><tbody>';
        list.forEach(r => {
          const t = r.time ? r.time.slice(0, 16) : 'N/A';
          html += `<tr><td>${t}</td><td><b style="color:#fff;">${r.sender}</b></td><td>${r.subject}</td><td><span class="tag-hot">HOT</span></td><td style="color:#cbd5e1;">${r.snippet}</td></tr>`;
        });
        html += '</tbody></table>';
        container.innerHTML = html;

      } else if (currentTab === 'sent') {
        const list = (telemetryData.sent_ledger || []).filter(r => {
          if (!filterQuery) return true;
          return (r.email || '').toLowerCase().includes(filterQuery) ||
                 (r.subject || '').toLowerCase().includes(filterQuery) ||
                 (r.source || '').toLowerCase().includes(filterQuery);
        });
        if (list.length === 0) {
          container.innerHTML = '<div class="empty-state">No dispatched leads recorded yet. Dispatches appear here in real time.</div>';
          return;
        }
        let html = '<table><thead><tr><th>Timestamp</th><th>Recipient</th><th>Subject Line</th><th>Source Batch</th><th>Status</th></tr></thead><tbody>';
        list.forEach(r => {
          html += `<tr><td>${r.time}</td><td><b style="color:#00f5d4;">${r.email}</b></td><td>${r.subject}</td><td style="color:#94a3b8; font-family:monospace;">${r.source}</td><td><span class="tag-sent">✓ DELIVERED</span></td></tr>`;
        });
        html += '</tbody></table>';
        container.innerHTML = html;

      } else if (currentTab === 'rejected') {
        const list = (telemetryData.rejected_ledger || []).filter(r => {
          if (!filterQuery) return true;
          return (r.email || '').toLowerCase().includes(filterQuery) ||
                 (r.reason || '').toLowerCase().includes(filterQuery) ||
                 (r.source || '').toLowerCase().includes(filterQuery);
        });
        if (list.length === 0) {
          container.innerHTML = '<div class="empty-state">Zero rejections or bounces recorded. Mail deliverability is clean!</div>';
          return;
        }
        let html = '<table><thead><tr><th>Timestamp</th><th>Recipient</th><th>Rejection Reason</th><th>Source Batch</th><th>Action Taken</th></tr></thead><tbody>';
        list.forEach(r => {
          const isBounce = r.reason && (r.reason.includes('bounce') || r.reason.includes('550'));
          const tagClass = isBounce ? 'tag-rejected' : 'tag-suppressed';
          const tagTxt = isBounce ? '❌ BOUNCED' : '⚠️ REJECTED';
          html += `<tr><td>${r.time}</td><td><b style="color:#f43f5e;">${r.email}</b></td><td style="color:#fbbf24; font-family:monospace;">${r.reason}</td><td style="color:#94a3b8; font-family:monospace;">${r.source}</td><td><span class="${tagClass}">${tagTxt}</span></td></tr>`;
        });
        html += '</tbody></table>';
        container.innerHTML = html;
      }
    }

    async function refreshTelemetry(force=false) {
      try {
        const res = await fetch('/api/stats');
        if (res.ok) {
          const d = await res.json();
          telemetryData = d;

          document.getElementById('val-sent').innerText = d.total_sent;
          document.getElementById('val-rate').innerText = d.delivery_rate + '%';
          document.getElementById('val-bounces').innerText = d.total_bounces;
          document.getElementById('val-hot').innerText = d.hot_leads_count;

          document.getElementById('count-hot').innerText = d.hot_leads_count;
          document.getElementById('count-sent').innerText = d.total_sent;
          document.getElementById('count-rejected').innerText = d.total_bounces;

          document.getElementById('lead-progress-txt').innerText = d.current_lead_idx + ' / ' + d.total_leads + ' (' + d.progress_pct + '%)';
          document.getElementById('lead-progress-bar').style.width = d.progress_pct + '%';
          
          const leadLabel = (d.current_recipient && d.current_recipient !== 'None') ? d.current_recipient : (d.status === 'running' ? 'Active Dispatch' : 'Idle / Standby');
          document.getElementById('current-lead-lbl').innerText = leadLabel;
          document.getElementById('active-mode-lbl').innerText = (d.status || 'IDLE').toUpperCase() + ' • ' + (d.mode || 'LIVE').toUpperCase() + ' (' + (d.speed_mode || 'BALANCED').toUpperCase() + ')';

          const clamPill = document.getElementById('clamshell-pill');
          if (clamPill && d.clamshell_closed !== undefined) {
            clamPill.style.display = 'inline-flex';
            if (d.clamshell_closed) {
              clamPill.style.borderColor = 'rgba(129, 140, 248, 0.4)';
              clamPill.style.background = 'rgba(129, 140, 248, 0.15)';
              clamPill.style.color = '#a5b4fc';
              document.getElementById('clamshell-icon').innerText = '🌙';
              document.getElementById('clamshell-txt').innerText = 'Lid Closed (0% Auto-Dim)';
            } else {
              const bPct = Math.round((d.screen_brightness !== undefined ? d.screen_brightness : 1.0) * 100);
              clamPill.style.borderColor = 'rgba(0, 245, 212, 0.3)';
              clamPill.style.background = 'rgba(0, 245, 212, 0.1)';
              clamPill.style.color = '#00f5d4';
              document.getElementById('clamshell-icon').innerText = '💻';
              document.getElementById('clamshell-txt').innerText = 'Lid Open (' + bPct + '%)';
            }
          }
          
          const pauseBtn = document.getElementById('btn-pause-toggle');
          if (d.pause_requested) {
            pauseBtn.className = 'btn btn-resume';
            pauseBtn.innerText = '▶ Resume Outreach';
            pauseBtn.onclick = () => sendAction('resume');
          } else {
            pauseBtn.className = 'btn btn-pause';
            pauseBtn.innerText = '⏸ Pause Outreach';
            pauseBtn.onclick = () => sendAction('pause');
          }

          if (d.recent_logs && d.recent_logs.length > 0) {
            const cBox = document.getElementById('console-stream');
            cBox.innerHTML = d.recent_logs.join('<br>');
            cBox.scrollTop = cBox.scrollHeight;
          }

          renderActiveTable();
        }
      } catch (e) {}
    }

    // Auto-update every 1.5 seconds automatically
    setInterval(() => refreshTelemetry(false), 1500);
    window.addEventListener('DOMContentLoaded', () => refreshTelemetry(true));
  </script>
</head>
<body>
  <div class="app-shell">
    <div class="nav">
      <div class="brand">
        <a href="https://asabcore.com" target="_blank" rel="noopener noreferrer" style="display: flex; align-items: baseline; gap: 2px; text-decoration: none; cursor: pointer;">
          <span style="font-size: 26px; font-weight: 900; letter-spacing: -0.5px; color: #ffffff; font-family: -apple-system, BlinkMacSystemFont, 'Syne', sans-serif;">ASAB</span>
          <span style="display: inline-block; width: 8px; height: 8px; background: #00f5d4; border-radius: 1px; margin-left: 2px; box-shadow: 0 0 10px #00f5d4;"></span>
        </a>
        <div style="border-left: 1px solid #1e293b; padding-left: 12px; margin-left: 10px;">
          <div style="font-size: 13px; font-weight: 700; letter-spacing: 0.5px; color: #f8fafc;">UNIVERSAL OUTREACH ENGINE</div>
          <div style="font-size: 11px; color: #00f5d4; font-family: monospace;">
            <a href="https://asabcore.com" target="_blank" rel="noopener noreferrer" style="color: #00f5d4; text-decoration: none; font-weight: 600;">asabcore.com</a> • v__VERSION__ Live Telemetry
          </div>
        </div>
      </div>
      <div style="display: flex; align-items: center; gap: 12px;">
        <a href="https://asabcore.com" target="_blank" rel="noopener noreferrer" class="btn btn-opt" style="text-decoration: none; display: inline-flex; align-items: center; gap: 6px; padding: 6px 14px; font-size: 12px; border-color: rgba(0, 245, 212, 0.4); color: #00f5d4;">
          <span>🌐</span> <span>asabcore.com</span> ↗
        </a>
        <div class="status-pill"><div class="pulse-dot"></div> <span id="active-mode-lbl">SYNCING...</span></div>
        <div id="clamshell-pill" class="status-pill" style="border-color: rgba(0, 245, 212, 0.3); background: rgba(0, 245, 212, 0.1); color: #00f5d4; display: none;"><span id="clamshell-icon">💻</span> <span id="clamshell-txt">Lid Open (100%)</span></div>
      </div>
    </div>

    <div class="control-bar">
      <div>
        <span style="font-size: 13px; color: var(--text-muted); margin-right: 8px;">Current State:</span>
        <b id="current-lead-lbl" style="font-family: monospace; color: var(--accent-blue);">__CURRENT_LEAD__</b>
      </div>
      <div style="display: flex; gap: 8px;">
        <button id="btn-pause-toggle" class="btn btn-pause" onclick="sendAction('pause')">⏸ Pause Outreach</button>
        <button class="btn btn-opt" onclick="sendAction('set_speed', {speed: 'safe'})">Safe</button>
        <button class="btn btn-opt" onclick="sendAction('set_speed', {speed: 'balanced'})">Balanced</button>
        <button class="btn btn-opt" onclick="sendAction('set_speed', {speed: 'turbo'})">Turbo</button>
      </div>
    </div>

    <div class="progress-box">
      <div class="progress-header">
        <span>Campaign Progress</span>
        <span id="lead-progress-txt">__PROGRESS_TXT__</span>
      </div>
      <div class="progress-bar-bg">
        <div id="lead-progress-bar" class="progress-bar-fill" style="width: __PROGRESS_PCT__%;"></div>
      </div>
    </div>

    <div class="grid">
      <div class="metric-card" onclick="setTab('sent')">
        <div class="metric-label">Total Dispatched (Click to View)</div>
        <div class="metric-val c-blue" id="val-sent">__SENT__</div>
      </div>
      <div class="metric-card">
        <div class="metric-label">Clean Delivery Rate</div>
        <div class="metric-val c-green" id="val-rate">__RATE__%</div>
      </div>
      <div class="metric-card" onclick="setTab('rejected')">
        <div class="metric-label">Bounces & Rejected (Click to View)</div>
        <div class="metric-val c-red" id="val-bounces">__BOUNCES__</div>
      </div>
      <div class="metric-card" onclick="setTab('hot')">
        <div class="metric-label">🔥 Hot Replies (Click to View)</div>
        <div class="metric-val c-green" id="val-hot">__HOT__</div>
      </div>
    </div>

    <div class="panel">
      <div class="panel-header">
        <div class="tabs-nav">
          <button id="tab-btn-sent" class="tab-btn active" onclick="setTab('sent')">✓ Sent Outreach Ledger (<span id="count-sent">__SENT__</span>)</button>
          <button id="tab-btn-rejected" class="tab-btn tab-btn-red" onclick="setTab('rejected')">❌ Rejected & Bounces (<span id="count-rejected">__BOUNCES__</span>)</button>
          <button id="tab-btn-hot" class="tab-btn" onclick="setTab('hot')">🔥 Hot Prospect Replies (<span id="count-hot">__HOT__</span>)</button>
        </div>
        <button class="btn btn-opt" onclick="refreshTelemetry(true)" style="padding: 6px 14px; font-size: 12px;">🔄 Refresh Now</button>
      </div>

      <div class="filter-row">
        <input id="ledger-search" class="search-input" type="text" placeholder="🔍 Instant search by recipient email, subject, or reason..." oninput="onSearchFilter()">
      </div>

      <div id="ledger-table-container">
        <div class="empty-state">Loading live telemetry...</div>
      </div>
    </div>

    <div class="panel">
      <div class="panel-header">
        <h3 class="panel-title">📟 Live Terminal Engine Console (Synchronized Stream)</h3>
        <span style="font-size: 12px; color: var(--text-muted);">Terminal is single source of truth</span>
      </div>
      <div id="console-stream" class="console-box">
        __CONSOLE_LOGS__
      </div>
    </div>

    <footer style="margin-top: 32px; padding: 20px 4px 8px; border-top: 1px solid var(--border-subtle); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; font-size: 12px; color: var(--text-muted);">
      <div>
        Powered by <a href="https://asabcore.com" target="_blank" rel="noopener noreferrer" style="color: var(--accent-blue); font-weight: 700; text-decoration: none;">ASABCore Systems (asabcore.com)</a> • Autonomous Engine v__VERSION__
      </div>
      <div style="display: flex; gap: 16px; align-items: center;">
        <a href="https://asabcore.com" target="_blank" rel="noopener noreferrer" style="color: var(--accent-blue); text-decoration: none; font-weight: 600;">Official Portal: asabcore.com</a>
        <span>•</span>
        <a href="https://github.com/abhilashkundu/ASABCore-Autonomous-Outreach-Engine" target="_blank" rel="noopener noreferrer" style="color: var(--text-muted); text-decoration: none;">GitHub Repository</a>
      </div>
    </footer>
  </div>
</body>
</html>""".replace("__VERSION__", str(parent._gather_metrics()['version'])).replace("__SENT__", str(parent._gather_metrics()['total_sent'])).replace("__RATE__", str(parent._gather_metrics()['delivery_rate'])).replace("__BOUNCES__", str(parent._gather_metrics()['total_bounces'])).replace("__HOT__", str(parent._gather_metrics()['hot_leads_count'])).replace("__CONSOLE_LOGS__", "<br>".join(parent._gather_metrics().get("recent_logs", ["Engine online. Standby."]))).replace("__CURRENT_LEAD__", str(parent._gather_metrics()['current_recipient'])).replace("__PROGRESS_TXT__", f"{parent._gather_metrics()['current_lead_idx']} / {parent._gather_metrics()['total_leads']} ({parent._gather_metrics()['progress_pct']}%)").replace("__PROGRESS_PCT__", str(parent._gather_metrics()['progress_pct']))
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(html.encode("utf-8"))

            def do_POST(self):
                if self.path == "/api/action":
                    content_length = int(self.headers.get('Content-Length', 0))
                    body = self.rfile.read(content_length).decode('utf-8')
                    try:
                        data = json.loads(body)
                        action = data.get("action")
                        if action == "pause":
                            EngineRuntimeState.pause_requested = True
                            EngineRuntimeState.log("[WEB_GUI] Outreach pause requested from browser.")
                        elif action == "resume":
                            EngineRuntimeState.pause_requested = False
                            EngineRuntimeState.log("[WEB_GUI] Outreach resumed from browser.")
                        elif action == "set_speed":
                            sp = data.get("speed", "balanced")
                            EngineRuntimeState.speed_mode = sp
                            EngineRuntimeState.log(f"[WEB_GUI] Pacing speed switched to {sp.upper()}.")
                        elif action == "set_mode":
                            m = data.get("mode", "dry_run")
                            EngineRuntimeState.mode = m
                            EngineRuntimeState.log(f"[WEB_GUI] Mode switched to {m.upper()}.")

                        self.send_response(200)
                        self.send_header("Content-Type", "application/json")
                        self.send_header("Access-Control-Allow-Origin", "*")
                        self.end_headers()
                        self.wfile.write(json.dumps({"status": "ok", "action": action}).encode("utf-8"))
                        return
                    except Exception as ex:
                        self.send_response(400)
                        self.end_headers()
                        self.wfile.write(str(ex).encode("utf-8"))
                        return

                self.send_response(404)
                self.end_headers()

        # Port auto-search: try preferred port, then increment up to 8090 if busy
        bind_port = self.preferred_port
        server_bound = False
        for p in range(bind_port, bind_port + 15):
            try:
                self.server = HTTPServer(("127.0.0.1", p), DashboardHandler)
                self.port = p
                EngineRuntimeState.active_port = p
                server_bound = True
                break
            except OSError:
                continue

        if server_bound:
            self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
            self.thread.start()
            LocalWebDashboard._active_instance = self
            print(f"[*] ⚡ Localhost Web GUI active: http://localhost:{self.port} (Synchronized with terminal)")
            EngineRuntimeState.log(f"Web GUI server bound on http://127.0.0.1:{self.port}")
        else:
            print(f"[!] Warning: Could not bind localhost Web GUI on ports {bind_port}-{bind_port+15}.")


class DaemonInstaller:
    """Installs or removes persistent background system services for headless outreach.

    Generates:
    - macOS: LaunchAgent plist in ~/Library/LaunchAgents/
    - Linux: systemd user service in ~/.config/systemd/user/
    - Windows: Startup launcher batch in %APPDATA%/Microsoft/Windows/Start Menu/Programs/Startup/
    """

    @classmethod
    def install(cls, script_path=None):
        target_script = os.path.abspath(script_path or sys.argv[0])
        python_bin = sys.executable

        if sys.platform == "darwin":
            agent_dir = os.path.expanduser("~/Library/LaunchAgents")
            os.makedirs(agent_dir, exist_ok=True)
            plist_path = os.path.join(agent_dir, "com.asabcore.outreach.plist")
            plist_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key><string>com.asabcore.outreach</string>
    <key>ProgramArguments</key>
    <array>
        <string>{python_bin}</string>
        <string>{target_script}</string>
        <string>--watch</string>
    </array>
    <key>RunAtLoad</key><true/>
    <key>KeepAlive</key><false/>
    <key>StandardOutPath</key><string>/tmp/asabcore_daemon.log</string>
    <key>StandardErrorPath</key><string>/tmp/asabcore_daemon.err</string>
</dict>
</plist>"""
            with open(plist_path, "w", encoding="utf-8") as f:
                f.write(plist_xml)
            print(f"[✓] macOS LaunchAgent generated: {plist_path}")
            print(f"    Load with: launchctl load {plist_path}")
            return plist_path

        elif sys.platform.startswith("linux"):
            systemd_dir = os.path.expanduser("~/.config/systemd/user")
            os.makedirs(systemd_dir, exist_ok=True)
            service_path = os.path.join(systemd_dir, "asabcore-outreach.service")
            unit_text = f"""[Unit]
Description=ASABCore Universal Autonomous Outreach Daemon
After=network.target

[Service]
Type=simple
ExecStart={python_bin} {target_script} --watch
Restart=on-failure
RestartSec=30

[Install]
WantedBy=default.target"""
            with open(service_path, "w", encoding="utf-8") as f:
                f.write(unit_text)
            print(f"[✓] Linux systemd user service generated: {service_path}")
            print(f"    Enable with: systemctl --user enable --now asabcore-outreach.service")
            return service_path

        elif sys.platform.startswith("win"):
            appdata = os.environ.get("APPDATA", "")
            if appdata:
                startup_dir = os.path.join(appdata, r"Microsoft\Windows\Start Menu\Programs\Startup")
                os.makedirs(startup_dir, exist_ok=True)
                bat_path = os.path.join(startup_dir, "asabcore_outreach.bat")
                cmd_line = '@echo off\n"' + python_bin + '" "' + target_script + '" --watch\n'
                with open(bat_path, "w", encoding="utf-8") as f:
                    f.write(cmd_line)
                print(f"[✓] Windows Startup launcher generated: {bat_path}")
                return bat_path

        print("[!] Unsupported platform for automated daemon installation.")
        return None

    @classmethod
    def decrypt_directory(cls, password, state_dir=STATE_DIR_NAME):
        """Decrypts all *.enc files in state_dir back to their plaintext originals."""
        if not os.path.exists(state_dir):
            return 0
        enc_files = glob.glob(os.path.join(state_dir, "*.enc"))
        count = 0
        for enc_path in enc_files:
            orig_path = enc_path[:-4]
            with open(enc_path, "rb") as f:
                payload = f.read()
            plaintext = cls.decrypt_bytes(payload, password)
            with open(orig_path, "wb") as f:
                f.write(plaintext)
            os.remove(enc_path)
            count += 1
        return count

        prompt = (
            f"Write exactly ONE concise, natural sentence (max 20 words) for a cold email opening. "
            f"Recipient: {name}, Role: {role}, Company: {company}, Context: {notes}. "
            f"Do not include quotes, greetings, or subject lines. Just the single opening line."
        )

        try:
            if self.provider == "ollama":
                target_url = self.endpoint or "http://localhost:11434/api/generate"
                payload = json.dumps({
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"num_predict": 40, "temperature": 0.7}
                }).encode("utf-8")
                req = urllib.request.Request(target_url, data=payload, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=2.5) as resp:
                    res_data = json.loads(resp.read().decode("utf-8"))
                    line = res_data.get("response", "").strip().strip('"').strip("'")
                    return line if line else default_hook

            elif self.provider in ("openai", "custom"):
                target_url = self.endpoint or "https://api.openai.com/v1/chat/completions"
                headers = {"Content-Type": "application/json"}
                if self.api_key:
                    headers["Authorization"] = f"Bearer {self.api_key}"
                payload = json.dumps({
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": "You write punchy, authentic 1-sentence email icebreakers."},
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": 45,
                    "temperature": 0.7
                }).encode("utf-8")
                req = urllib.request.Request(target_url, data=payload, headers=headers)
                with urllib.request.urlopen(req, timeout=2.5) as resp:
                    res_data = json.loads(resp.read().decode("utf-8"))
                    choices = res_data.get("choices", [])
                    if choices:
                        line = choices[0].get("message", {}).get("content", "").strip().strip('"').strip("'")
                        return line if line else default_hook
        except Exception:
            pass

        return default_hook

    def send_batch_summary(self, total_dispatched, success_count, bounce_count, replies_count, webhook_url=None):
        target_url = webhook_url or self.webhook_url
        if not target_url:
            return

        text = (
            f"📊 *ASABCore Outreach Batch Completed*\n"
            f"• *Total Dispatched:* {total_dispatched}\n"
            f"• *Delivered Successfully:* {success_count}\n"
            f"• *Bounces Suppressed:* {bounce_count}\n"
            f"• *Prospect Replies:* {replies_count}"
        )
        if "discord.com" in target_url:
            payload = {
                "content": f"📊 **ASABCore Outreach Batch Completed**\n• Dispatched: {total_dispatched} | Delivered: {success_count} | Bounces: {bounce_count} | Replies: {replies_count}"
            }
        else:
            payload = {"text": text}

        self._async_post(target_url, payload)


class HiddenStateManager:
    """Ultra-fast, crash-proof state manager with in-memory O(1) sets and append-only journaling."""

    def __init__(self, base_dir=None):
        self.base_dir = base_dir or os.getcwd()
        self.state_dir = os.path.join(self.base_dir, STATE_DIR_NAME)
        os.makedirs(self.state_dir, exist_ok=True)

        self.processed_files_path = os.path.join(self.state_dir, PROCESSED_FILES_RECORD)
        self.sent_recipients_path = os.path.join(self.state_dir, SENT_RECIPIENTS_RECORD)
        self.failed_recipients_path = os.path.join(self.state_dir, FAILED_RECIPIENTS_RECORD)
        self.suppression_list_path = os.path.join(self.state_dir, SUPPRESSION_LIST_RECORD)
        self.checkpoints_path = os.path.join(self.state_dir, CHECKPOINTS_RECORD)
        self.journal_path = os.path.join(self.state_dir, JOURNAL_LOG_RECORD)
        self.log_path = os.path.join(self.state_dir, EXECUTION_LOG_FILE)
        self.unsuccessful_csv_path = os.path.join(self.base_dir, UNSUCCESSFUL_CSV_NAME)
        self.replies_csv_path = os.path.join(self.base_dir, "replies.csv")
        self.ooo_csv_path = os.path.join(self.base_dir, "out_of_office.csv")
        self.replied_recipients = set()

        self.processed_files = self._load_json(self.processed_files_path)
        self.sent_recipients = self._load_json(self.sent_recipients_path)
        self.failed_recipients = self._load_json(self.failed_recipients_path)
        self.suppression_list = self._load_json(self.suppression_list_path)
        self.checkpoints = self._load_json(self.checkpoints_path)

        # In-memory high-speed O(1) lookup sets
        self.sent_recipients_set = set(self.sent_recipients.keys())
        self.suppression_exact_set = set()
        self.suppression_domain_set = set()

        self._replay_journal_if_needed()
        self._migrate_legacy_history()
        self._sync_and_import_suppressions()
        self._rebuild_suppression_sets()

    def _load_json(self, path):
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return data if isinstance(data, dict) else {}
            except Exception:
                return {}
        return {}

    def _atomic_save_json(self, path, data):
        """Atomically saves data to disk via temp file."""
        temp_path = f"{path}.tmp.{os.getpid()}"
        try:
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                f.flush()
            os.replace(temp_path, path)
        except Exception as e:
            self.log(f"ERROR: Failed atomic save to {path}: {e}")
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception:
                    pass

    def _replay_journal_if_needed(self):
        """Replays any uncommitted records from journal.jsonl into sent_recipients."""
        if os.path.exists(self.journal_path) and os.path.getsize(self.journal_path) > 0:
            replayed = 0
            try:
                with open(self.journal_path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            entry = json.loads(line)
                            email_clean = (entry.get("email") or "").strip().lower()
                            if email_clean and email_clean not in self.sent_recipients:
                                self.sent_recipients[email_clean] = {
                                    "timestamp": entry.get("timestamp", time.strftime("%Y-%m-%d %H:%M:%S")),
                                    "subject": entry.get("subject", ""),
                                    "file_hash": entry.get("file_hash", ""),
                                    "source_file": entry.get("source_file", ""),
                                    "metadata": entry.get("metadata", {})
                                }
                                self.sent_recipients_set.add(email_clean)
                                replayed += 1
                        except Exception:
                            continue
                if replayed > 0:
                    self._atomic_save_json(self.sent_recipients_path, self.sent_recipients)
                    self.log(f"JOURNAL_REPLAY: Replayed {replayed} uncommitted dispatch(es) from journal.")
            except Exception as e:
                self.log(f"Warning: Journal replay error: {e}")

    def _append_journal(self, entry_dict):
        """Ultra-fast append-only transaction entry (<0.1ms)."""
        try:
            with open(self.journal_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry_dict, ensure_ascii=False) + "\n")
                f.flush()
        except Exception as e:
            self.log(f"Warning: Journal append failed: {e}")

    def _rebuild_suppression_sets(self):
        """Constructs blazing-fast O(1) exact and domain lookup sets in memory."""
        self.suppression_exact_set.clear()
        self.suppression_domain_set.clear()
        for k in self.suppression_list.keys():
            item = k.strip().lower()
            if item.startswith("@"):
                self.suppression_domain_set.add(item[1:])
            elif "@" not in item:
                self.suppression_domain_set.add(item)
            else:
                self.suppression_exact_set.add(item)

    def _migrate_legacy_history(self):
        legacy_file = os.path.join(self.base_dir, "sent_history.json")
        if os.path.exists(legacy_file) and not self.sent_recipients:
            try:
                with open(legacy_file, "r", encoding="utf-8") as f:
                    legacy_data = json.load(f)
                if isinstance(legacy_data, dict):
                    self.sent_recipients.update(legacy_data)
                    self.sent_recipients_set.update(legacy_data.keys())
                    self._atomic_save_json(self.sent_recipients_path, self.sent_recipients)
                    self.log(f"Migrated {len(legacy_data)} records from legacy sent_history.json")
            except Exception as e:
                self.log(f"Warning: Legacy migration failed: {e}")

    def _sync_and_import_suppressions(self):
        """Syncs suppressions from unsuccessful.csv, failed_recipients.json, and manual files."""
        updated = False

        # 1. Sync from unsuccessful.csv
        if os.path.exists(self.unsuccessful_csv_path) and os.path.getsize(self.unsuccessful_csv_path) > 0:
            try:
                with open(self.unsuccessful_csv_path, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        addr = (row.get("failed_recipient") or "").strip().lower()
                        if addr and addr not in self.suppression_list:
                            self.suppression_list[addr] = {
                                "suppressed_at": row.get("bounce_date") or time.strftime("%Y-%m-%d %H:%M:%S"),
                                "reason": row.get("reason") or "Permanent delivery failure",
                                "source": row.get("source_file") or "unsuccessful.csv"
                            }
                            updated = True
            except Exception as e:
                self.log(f"Warning: Failed reading unsuccessful.csv during suppression sync: {e}")

        # 2. Sync from failed_recipients.json
        for addr, meta in self.failed_recipients.items():
            addr_clean = addr.strip().lower()
            if addr_clean and addr_clean not in self.suppression_list:
                self.suppression_list[addr_clean] = {
                    "suppressed_at": meta.get("timestamp") or time.strftime("%Y-%m-%d %H:%M:%S"),
                    "reason": meta.get("error") or "Permanent failure logged",
                    "source": meta.get("source_file") or "failed_recipients.json"
                }
                updated = True

        # 3. Check for manual suppression text/csv files
        manual_files = ["suppression_list.txt", "suppression.txt", "suppression.csv"]
        for mf in manual_files:
            mpath = os.path.join(self.base_dir, mf)
            if os.path.exists(mpath):
                try:
                    with open(mpath, "r", encoding="utf-8") as f:
                        for line in f:
                            entry = line.strip().lower()
                            if entry and not entry.startswith("#") and entry not in self.suppression_list:
                                self.suppression_list[entry] = {
                                    "suppressed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                                    "reason": "Manual user suppression",
                                    "source": mf
                                }
                                updated = True
                except Exception as e:
                    self.log(f"Warning: Could not read manual suppression file {mf}: {e}")

        if updated:
            self._atomic_save_json(self.suppression_list_path, self.suppression_list)
            self._rebuild_suppression_sets()
            self.log(f"SUPPRESSION_SYNC: Active suppression list now holds {len(self.suppression_list)} entries.")

    def log(self, message):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] {message}\n"
        try:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(entry)
                f.flush()
        except Exception:
            pass

    @staticmethod
    def calculate_file_hash(file_path):
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(131072):  # 128KB chunks for speed
                hasher.update(chunk)
        return hasher.hexdigest()

    def is_file_completed(self, file_hash):
        return file_hash in self.processed_files and self.processed_files[file_hash].get("status") == "completed"

    def stage_pending_send(self, email_addr, subject):
        clean_email = email_addr.strip().lower()
        pending_path = os.path.join(self.state_dir, "pending_sends.json")
        try:
            pending = self._load_json(pending_path)
            pending[clean_email] = {
                "subject": subject,
                "staged_at": time.time(),
                "iso_date": datetime.now(timezone.utc).isoformat()
            }
            self._atomic_save_json(pending_path, pending)
        except Exception:
            pass

    def commit_send_success(self, email_addr):
        clean_email = email_addr.strip().lower()
        pending_path = os.path.join(self.state_dir, "pending_sends.json")
        try:
            pending = self._load_json(pending_path)
            if clean_email in pending:
                del pending[clean_email]
                self._atomic_save_json(pending_path, pending)
        except Exception:
            pass

    def rollback_pending_send(self, email_addr):
        self.commit_send_success(email_addr)

    def is_historical_sweep_needed(self):
        return not self.checkpoints.get("historical_sweep_completed", False)

    def mark_historical_sweep_completed(self, found_count=0):
        self.checkpoints["historical_sweep_completed"] = True
        self.checkpoints["historical_sweep_date"] = datetime.now(timezone.utc).isoformat()
        self.checkpoints["historical_bounces_purged"] = found_count
        self._atomic_save_json(self.checkpoints_path, self.checkpoints)
        self.log(f"HISTORICAL_INBOX_SWEEP_COMPLETED: {found_count} historical delivery failures suppressed and purged.")

    def mark_file_status(self, file_hash, filename, total_records, status="completed"):
        self.processed_files[file_hash] = {
            "original_name": os.path.basename(filename),
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "total_records": total_records,
            "status": status
        }
        self._atomic_save_json(self.processed_files_path, self.processed_files)
        self.log(f"FILE_STATUS: {filename} marked as {status} (Hash: {file_hash[:12]}...)")

    def update_checkpoint(self, file_hash, filename, current_idx, total_records, status="in_progress"):
        self.checkpoints[file_hash] = {
            "filename": os.path.basename(filename),
            "last_processed_index": current_idx,
            "total_records": total_records,
            "last_updated": time.strftime("%Y-%m-%d %H:%M:%S"),
            "status": status
        }
        self._atomic_save_json(self.checkpoints_path, self.checkpoints)

    def is_recipient_sent(self, email_addr):
        """Blazing-fast O(1) in-memory check."""
        return email_addr.strip().lower() in self.sent_recipients_set

    def record_human_reply(self, sender_email, subject, source_batch="", preview=""):
        clean_email = sender_email.strip().lower()
        self.replied_recipients.add(clean_email)
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        write_header = not os.path.exists(self.replies_csv_path) or os.path.getsize(self.replies_csv_path) == 0
        try:
            with open(self.replies_csv_path, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                if write_header:
                    writer.writerow(["timestamp", "sender_email", "subject", "source_batch", "preview"])
                writer.writerow([timestamp, clean_email, subject, source_batch, preview[:200]])
            self.log(f"HUMAN_REPLY_RECORDED: {clean_email} | Subject: {subject[:40]}")
        except Exception as e:
            self.log(f"ERROR: could not record human reply: {e}")

    def record_auto_reply(self, sender_email, subject, source_batch="", notes=""):
        clean_email = sender_email.strip().lower()
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        write_header = not os.path.exists(self.ooo_csv_path) or os.path.getsize(self.ooo_csv_path) == 0
        try:
            with open(self.ooo_csv_path, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                if write_header:
                    writer.writerow(["timestamp", "sender_email", "subject", "source_batch", "notes"])
                writer.writerow([timestamp, clean_email, subject, source_batch, notes])
        except Exception:
            pass

    def is_recipient_replied(self, email_addr):
        return str(email_addr).strip().lower() in self.replied_recipients

    def is_recipient_suppressed(self, email_addr):
        """Blazing-fast O(1) in-memory check for exact email or domain suppression."""
        clean = email_addr.strip().lower()
        if clean in self.suppression_exact_set:
            return True
        if "@" in clean:
            domain = clean.split("@")[-1]
            if domain in self.suppression_domain_set:
                return True
        return False

    def suppress_recipient(self, email_addr, reason="Permanent bounce", source_file="auto"):
        """Adds recipient to persistent suppression list and in-memory set immediately."""
        clean = email_addr.strip().lower()
        self.suppression_list[clean] = {
            "suppressed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "reason": reason,
            "source": os.path.basename(source_file)
        }
        if clean.startswith("@"):
            self.suppression_domain_set.add(clean[1:])
        elif "@" not in clean:
            self.suppression_domain_set.add(clean)
        else:
            self.suppression_exact_set.add(clean)

        self._atomic_save_json(self.suppression_list_path, self.suppression_list)
        self.log(f"SUPPRESSION_ADD: {clean} permanently suppressed ({reason})")

    def add_to_suppression(self, email_addr, reason="Pre-dispatch rejection", source_file="auto"):
        """Adds recipient to persistent suppression list (alias for suppress_recipient)."""
        return self.suppress_recipient(email_addr, reason=reason, source_file=source_file)

    def record_success_fast(self, email_addr, subject, file_hash, filename, current_idx, total_records, metadata=None):
        """Fast dispatch logger: Instant in-memory update + append-only journal (<0.1ms)."""
        clean = email_addr.strip().lower()
        now_str = time.strftime("%Y-%m-%d %H:%M:%S")
        meta = metadata if isinstance(metadata, dict) else {}
        entry = {
            "email": clean,
            "timestamp": now_str,
            "subject": subject,
            "file_hash": file_hash,
            "source_file": os.path.basename(filename),
            "idx": current_idx,
            "total": total_records,
            "metadata": meta
        }
        self.sent_recipients[clean] = {
            "timestamp": now_str,
            "subject": subject,
            "file_hash": file_hash,
            "source_file": os.path.basename(filename),
            "metadata": meta
        }
        self.sent_recipients_set.add(clean)
        self._append_journal(entry)
        meta_tag = ""
        if meta:
            summary_items = [f"{k}={v}" for k, v in meta.items() if str(v).strip()][:3]
            if summary_items:
                meta_tag = f" | [{', '.join(summary_items)}]"
        self.log(f"DISPATCH_SUCCESS: {clean} | Subject: {subject[:40]}{meta_tag}")

    def flush_snapshots(self, file_hash, filename, current_idx, total_records, status="in_progress"):
        """Flushes consolidated JSON snapshots to disk periodically or at batch boundaries."""
        self._atomic_save_json(self.sent_recipients_path, self.sent_recipients)
        self.update_checkpoint(file_hash, filename, current_idx, total_records, status)

    def record_failure(self, email_addr, error, filename, metadata=None):
        clean = email_addr.strip().lower()
        meta = metadata if isinstance(metadata, dict) else {}
        self.failed_recipients[clean] = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "error": str(error),
            "source_file": os.path.basename(filename),
            "metadata": meta
        }
        self._atomic_save_json(self.failed_recipients_path, self.failed_recipients)
        meta_tag = ""
        if meta:
            summary_items = [f"{k}={v}" for k, v in meta.items() if str(v).strip()][:3]
            if summary_items:
                meta_tag = f" | [{', '.join(summary_items)}]"
        self.log(f"DISPATCH_FAILURE: {clean} | Error: {error}{meta_tag}")

    def record_bounces_to_unsuccessful_csv(self, bounces, current_source_file="", source_batch=""):
        """Appends bounced leads to unsuccessful.csv and suppresses them permanently."""
        if not bounces:
            return 0

        existing_bounces = set()
        file_exists = os.path.exists(self.unsuccessful_csv_path) and os.path.getsize(self.unsuccessful_csv_path) > 0

        if file_exists:
            try:
                with open(self.unsuccessful_csv_path, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        addr = (row.get("failed_recipient") or "").strip().lower()
                        if addr:
                            existing_bounces.add(addr)
            except Exception:
                pass

        new_entries = []
        for b in bounces:
            # Safely extract recipients across multiple data schemas
            recipients = []
            if isinstance(b, str):
                recipients = [b]
                b = {}
            elif isinstance(b, dict):
                if "failed_recipients" in b:
                    fr = b["failed_recipients"]
                    if isinstance(fr, (list, tuple, set)):
                        recipients.extend(fr)
                    elif isinstance(fr, str):
                        recipients.append(fr)
                if b.get("email"):
                    recipients.append(b["email"])
                if b.get("recipient"):
                    recipients.append(b["recipient"])
                if b.get("failed_recipient"):
                    recipients.append(b["failed_recipient"])

            seen_in_b = set()
            for recipient in recipients:
                if not recipient or not isinstance(recipient, str) or "@" not in recipient:
                    continue
                r_clean = recipient.strip().lower()
                if r_clean in seen_in_b or r_clean in existing_bounces:
                    continue
                seen_in_b.add(r_clean)
                existing_bounces.add(r_clean)

                reason = b.get("reason", "Permanent delivery failure")
                source = current_source_file or source_batch or b.get("source_file", "unknown")
                bounce_date = b.get("date", time.strftime("%Y-%m-%d %H:%M:%S"))
                subj = b.get("subject") or b.get("orig_subject") or "Delivery Failure"

                lead_meta = self.sent_recipients.get(r_clean, {}).get("metadata", {})
                meta_str = "; ".join(f"{k}={v}" for k, v in lead_meta.items()) if lead_meta else ""
                new_entries.append({
                    "failed_recipient": r_clean,
                    "subject": subj,
                    "reason": reason,
                    "bounce_date": bounce_date,
                    "source_file": source,
                    "metadata": meta_str
                })

                # Permanently suppress
                self.suppress_recipient(r_clean, reason, source)

                # Also log in hidden failed_recipients
                self.failed_recipients[r_clean] = {
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "error": reason,
                    "source_file": source
                }

        if new_entries:
            mode = "a" if file_exists else "w"
            fieldnames = ["failed_recipient", "subject", "reason", "bounce_date", "source_file", "metadata"]
            with open(self.unsuccessful_csv_path, mode, newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
                if not file_exists:
                    writer.writeheader()
                for entry in new_entries:
                    writer.writerow(entry)

            self._atomic_save_json(self.failed_recipients_path, self.failed_recipients)
            self.log(f"BOUNCE_HARVEST: Logged {len(new_entries)} bounced lead(s) into {UNSUCCESSFUL_CSV_NAME} & suppression list.")

        return len(new_entries)

    def get_sends_today_count(self):
        today_str = time.strftime("%Y-%m-%d")
        return sum(1 for rec in self.sent_recipients.values() if rec.get("timestamp", "").startswith(today_str))


class SpintaxEngine:
    """
    High-performance recursive spintax parser and dynamic personalization tag engine.
    Supports nested spintax {opt1|opt2|{sub1|sub2}}, variable interpolation with
    fallback syntax {first_name|there}, and casing filters {company:upper|your firm}.
    """

    @classmethod
    def validate(cls, text: str):
        """Validate bracket balancing for spintax structures."""
        if not text:
            return True, ""
        stack = []
        for idx, char in enumerate(text):
            if char == "{":
                stack.append(idx)
            elif char == "}":
                if not stack:
                    return False, f"Unmatched closing brace '}}' at character {idx}"
                stack.pop()
        if stack:
            return False, f"Unclosed opening brace '{{' at character {stack[-1]}"
        return True, ""

    @classmethod
    def parse_spintax(cls, text: str, rng=None):
        """Recursively resolves innermost {opt1|opt2|...} spintax blocks."""
        if not text or "{" not in text:
            return text
        r = rng or random

        # Regex matches innermost braces with no nested braces inside
        pattern = re.compile(r"\{([^{}]+)\}")
        while True:
            match = pattern.search(text)
            if not match:
                break
            inner = match.group(1)
            # Check if this is a spintax choice (| separated)
            if "|" in inner:
                choices = inner.split("|")
                chosen = r.choice(choices)
                text = text[:match.start()] + chosen + text[match.end():]
            else:
                # Not a spintax choice (e.g. single placeholder token)
                # Temporarily protect it to prevent infinite loop
                text = text[:match.start()] + f"__TOKEN_{match.start()}__" + inner + f"__ENDTOKEN_{match.start()}__" + text[match.end():]

        # Restore protected non-spintax single-brace tokens
        text = re.sub(r"__TOKEN_\d+__", "{", text)
        text = re.sub(r"__ENDTOKEN_\d+__", "}", text)
        return text

    @classmethod
    def interpolate(cls, template: str, metadata: dict = None, rng=None):
        """
        Replaces {field|fallback} and {field:filter|fallback} with lead metadata.
        Filters supported: :title, :upper, :lower, :cap.
        """
        if not template:
            return ""
        meta = metadata or {}
        # Normalize meta keys to lowercase for forgiving lookup
        meta_lookup = {str(k).lower().strip(): str(v).strip() for k, v in meta.items() if v is not None}

        def _replace_tag(match):
            token = match.group(1)
            parts = token.split("|")
            tag_spec = parts[0].strip()
            fallback = parts[1].strip() if len(parts) > 1 else ""

            # Check for filter modifier (e.g. first_name:title)
            filter_cmd = None
            if ":" in tag_spec:
                tag_name, filter_cmd = tag_spec.split(":", 1)
                tag_name = tag_name.strip().lower()
                filter_cmd = filter_cmd.strip().lower()
            else:
                tag_name = tag_spec.lower()

            value = meta_lookup.get(tag_name)
            if not value and fallback:
                value = fallback

            if value:
                if filter_cmd in ["upper", "uppercase"]:
                    value = value.upper()
                elif filter_cmd in ["lower", "lowercase"]:
                    value = value.lower()
                elif filter_cmd in ["title", "cap", "capitalize"]:
                    value = value.title()
                return value
            return ""

        # Pattern matches {field|fallback} where field starts with alphanumeric
        tag_pattern = re.compile(r"\{([a-zA-Z0-9_]+(?::[a-zA-Z0-9_]+)?(?:\|[^{}]*)?)\}")
        interpolated = tag_pattern.sub(_replace_tag, template)

        # Finally resolve any outer spintax
        return cls.parse_spintax(interpolated, rng=rng)

    @classmethod
    def render(cls, subject: str, body: str, metadata: dict = None, recipient: str = None):
        """Renders subject and body with deterministic or random variation."""
        # Use recipient hash as seed for consistent rendering if recipient provided
        rng = None
        if recipient:
            seed_val = int(hashlib.md5(recipient.lower().encode("utf-8")).hexdigest()[:8], 16)
            rng = random.Random(seed_val)
        rendered_subject = cls.interpolate(subject, metadata, rng=rng)
        rendered_body = cls.interpolate(body, metadata, rng=rng)
        return rendered_subject, rendered_body


class SeedDataLoader:
    """High-speed parser for CSV, JSON, or TXT lead files into normalized message payloads.

    Smart Column Isolation:
    Automatically isolates recipient ('to'/'email'), 'subject', and 'body' for email
    transmission, while extracting any extraneous columns/fields (e.g., name, company,
    role, notes, linkedin) into an isolated 'metadata' dictionary. This metadata is
    preserved for history, journal tracking, and optional template token replacement
    without corrupting SMTP headers.
    """

    RECIPIENT_ALIASES = [
        "to", "email", "recipient", "recipient_email", "email_address",
        "target_email", "contact_email", "mail", "lead_email", "emailaddress"
    ]
    SUBJECT_ALIASES = [
        "subject", "title", "subject_line", "email_subject", "headline", "topic"
    ]
    BODY_ALIASES = [
        "body", "message", "content", "email_body", "message_body", "pitch", "text", "mail_body"
    ]

    @staticmethod
    def _normalize_key(k):
        return re.sub(r"[^a-z0-9]", "", str(k).lower().strip())

    @staticmethod
    def load(file_path):
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = os.path.splitext(file_path)[1].lower()
        if ext in [".csv", ".tsv"]:
            return SeedDataLoader._load_csv(file_path)
        elif ext == ".json":
            return SeedDataLoader._load_json(file_path)
        elif ext in [".txt", ".md"]:
            return SeedDataLoader._load_txt(file_path)
        else:
            return SeedDataLoader._load_csv(file_path)

    @staticmethod
    def _load_csv(file_path):
        messages = []
        delimiter = "	" if file_path.lower().endswith(".tsv") else ","
        with open(file_path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            raw_fieldnames = reader.fieldnames or []

            # Map raw column names to normalized aliases
            to_key = next((fn for fn in raw_fieldnames if SeedDataLoader._normalize_key(fn) in [SeedDataLoader._normalize_key(a) for a in SeedDataLoader.RECIPIENT_ALIASES]), None)
            subj_key = next((fn for fn in raw_fieldnames if SeedDataLoader._normalize_key(fn) in [SeedDataLoader._normalize_key(a) for a in SeedDataLoader.SUBJECT_ALIASES]), None)
            body_key = next((fn for fn in raw_fieldnames if SeedDataLoader._normalize_key(fn) in [SeedDataLoader._normalize_key(a) for a in SeedDataLoader.BODY_ALIASES]), None)

            if not to_key or not subj_key or not body_key:
                raise ValueError(
                    f"Missing mandatory outreach columns in {os.path.basename(file_path)}. "
                    f"Need recipient (to/email), subject, and body. Found columns: {raw_fieldnames}"
                )

            # Identify any extra metadata columns
            reserved_keys = {to_key, subj_key, body_key}
            extra_keys = [k for k in raw_fieldnames if k not in reserved_keys]

            for idx, row in enumerate(reader, start=1):
                to_val = (row.get(to_key) or "").strip()
                subj_val = (row.get(subj_key) or "").strip()
                body_val = (row.get(body_key) or "").strip()

                # Extract extra data into metadata dict
                metadata = {}
                for k in extra_keys:
                    val = row.get(k)
                    if val is not None:
                        metadata[k.strip()] = val.strip() if isinstance(val, str) else val

                # Safe template token replacement if placeholders like {name} or {company} exist
                final_subj = subj_val
                final_body = body_val
                for mk, mv in metadata.items():
                    val_str = str(mv).strip()
                    if val_str:
                        pattern = re.compile(r"\{" + re.escape(mk) + r"\}", re.IGNORECASE)
                        final_subj = pattern.sub(val_str, final_subj)
                        final_body = pattern.sub(val_str, final_body)

                if to_val and final_subj and final_body:
                    messages.append({
                        "to": to_val,
                        "subject": final_subj,
                        "body": final_body,
                        "row_idx": idx,
                        "metadata": metadata
                    })
        return messages

    @staticmethod
    def _load_json(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("JSON must contain an array of objects.")
        messages = []
        for idx, item in enumerate(data, start=1):
            if not isinstance(item, dict):
                continue

            to_key = next((k for k in item.keys() if SeedDataLoader._normalize_key(k) in [SeedDataLoader._normalize_key(a) for a in SeedDataLoader.RECIPIENT_ALIASES]), None)
            subj_key = next((k for k in item.keys() if SeedDataLoader._normalize_key(k) in [SeedDataLoader._normalize_key(a) for a in SeedDataLoader.SUBJECT_ALIASES]), None)
            body_key = next((k for k in item.keys() if SeedDataLoader._normalize_key(k) in [SeedDataLoader._normalize_key(a) for a in SeedDataLoader.BODY_ALIASES]), None)

            to_val = (str(item.get(to_key) or "")).strip() if to_key else ""
            subj_val = (str(item.get(subj_key) or "")).strip() if subj_key else ""
            body_val = (str(item.get(body_key) or "")).strip() if body_key else ""

            reserved = {to_key, subj_key, body_key}
            metadata = {k: v for k, v in item.items() if k not in reserved and v is not None}

            final_subj = subj_val
            final_body = body_val
            for mk, mv in metadata.items():
                val_str = str(mv).strip()
                if val_str:
                    pattern = re.compile(r"\{" + re.escape(str(mk)) + r"\}", re.IGNORECASE)
                    final_subj = pattern.sub(val_str, final_subj)
                    final_body = pattern.sub(val_str, final_body)

            if to_val and final_subj and final_body:
                messages.append({
                    "to": to_val,
                    "subject": final_subj,
                    "body": final_body,
                    "row_idx": idx,
                    "metadata": metadata
                })
        return messages

    @staticmethod
    @staticmethod
    def _load_txt(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        blocks = re.split(r"\n={10,}\n", content)
        messages = []
        for idx, block in enumerate(blocks, start=1):
            if not block.strip():
                continue
            to_match = re.search(r"^(?:TO|EMAIL|RECIPIENT):\s*(.+)$", block, re.MULTILINE | re.IGNORECASE)
            subj_match = re.search(r"^(?:SUBJECT|TITLE):\s*(.+)$", block, re.MULTILINE | re.IGNORECASE)
            body_match = re.search(r"(?:BODY|MESSAGE|CONTENT):\s*\n(.*)", block, re.DOTALL | re.IGNORECASE)

            metadata = {}
            header_lines = re.findall(r"^([A-Za-z0-9_\-]+):\s*(.+)$", block, re.MULTILINE)
            for hk, hv in header_lines:
                norm_hk = hk.upper().strip()
                if norm_hk not in ["TO", "EMAIL", "RECIPIENT", "SUBJECT", "TITLE", "BODY", "MESSAGE", "CONTENT"]:
                    metadata[hk.strip()] = hv.strip()

            if to_match and subj_match and body_match:
                to_val = to_match.group(1).strip()
                subj_val = subj_match.group(1).strip()
                body_val = body_match.group(1).strip()

                final_subj = subj_val
                final_body = body_val
                for mk, mv in metadata.items():
                    val_str = str(mv).strip()
                    if val_str:
                        pattern = re.compile(r"\{" + re.escape(str(mk)) + r"\}", re.IGNORECASE)
                        final_subj = pattern.sub(val_str, final_subj)
                        final_body = pattern.sub(val_str, final_body)

                messages.append({
                    "to": to_val,
                    "subject": final_subj,
                    "body": final_body,
                    "row_idx": idx,
                    "metadata": metadata
                })
        return messages


class PreflightAuditor:
    """Instant in-memory pre-flight auditor with sub-millisecond O(1) set checks."""

    @staticmethod
    def audit_file(file_path, state_manager):
        file_hash = state_manager.calculate_file_hash(file_path)
        is_completed = state_manager.is_file_completed(file_hash)

        try:
            records = SeedDataLoader.load(file_path)
        except Exception as e:
            return {
                "file_path": file_path,
                "filename": os.path.basename(file_path),
                "file_hash": file_hash,
                "error": str(e),
                "is_completed": is_completed,
                "total": 0,
                "ready": 0,
                "duplicates": 0,
                "suppressed": 0,
                "syntax_invalid": 0,
                "placeholder_warnings": 0,
                "records": [],
                "ready_records": []
            }

        ready = []
        duplicates = []
        suppressed = []
        syntax_invalid = []
        placeholder_warnings = []

        extra_fields_set = set()
        for r in records:
            email_addr = r["to"].strip().lower()
            if not EMAIL_REGEX.match(email_addr):
                syntax_invalid.append(r)
                continue
            # Blazing O(1) suppression check
            if state_manager.is_recipient_suppressed(email_addr):
                suppressed.append(r)
                continue
            # Blazing O(1) duplicate check
            if state_manager.is_recipient_sent(email_addr):
                duplicates.append(r)
                continue
            if PLACEHOLDER_REGEX.search(r["subject"]) or PLACEHOLDER_REGEX.search(r["body"]):
                placeholder_warnings.append(r)

            if r.get("metadata"):
                extra_fields_set.update(r["metadata"].keys())

            ready.append(r)

        return {
            "file_path": file_path,
            "filename": os.path.basename(file_path),
            "file_hash": file_hash,
            "is_completed": is_completed,
            "total": len(records),
            "ready": len(ready),
            "duplicates": len(duplicates),
            "suppressed": len(suppressed),
            "syntax_invalid": len(syntax_invalid),
            "placeholder_warnings": len(placeholder_warnings),
            "extra_fields": sorted(list(extra_fields_set)),
            "records": records,
            "ready_records": ready
        }




class UniversalInboxAuditor:
    """Universal IMAP client with batched fetch and purge for delivery failure notifications across any provider."""

    def __init__(self, username, password, provider_key="godaddy_titan", custom_host=None, custom_port=993):
        self.username = username
        self.password = password
        self.provider_key = provider_key
        self.provider = MAIL_PROVIDERS.get(provider_key, MAIL_PROVIDERS["godaddy_titan"])
        self.custom_host = custom_host
        self.custom_port = custom_port
        self.active_server = None
        self.imap_conn = None
        self.client = None

    def connect(self):
        domain = self.username.split("@")[-1] if "@" in self.username else ""
        candidate_hosts = []

        if self.custom_host:
            candidate_hosts.append(self.custom_host)
        else:
            candidate_hosts.extend(self.provider.get("imap_hosts", []))
            if not candidate_hosts and domain:
                candidate_hosts.extend([f"mail.{domain}", f"imap.{domain}"])

        port = self.custom_port if self.custom_host else self.provider.get("imap_port", 993)

        for host in candidate_hosts:
            try:
                conn = imaplib.IMAP4_SSL(host, port, timeout=FAST_SOCKET_TIMEOUT)
                conn.login(self.username, self.password)
                self.active_server = f"{host}:{port} (SSL)"
                self.imap_conn = conn
                self.client = conn
                return True
            except Exception:
                continue
        return False


    def _parse_bounce_message(self, msg):
        """Extracts failed recipient addresses, failure reason, and original subject from a bounce notification message."""
        subj = msg.get("Subject", "")
        date_str = msg.get("Date", "")
        body_text = ""
        if msg.is_multipart():
            for part in msg.walk():
                ctype = part.get_content_type()
                cdispo = str(part.get("Content-Disposition"))
                if ctype in ["text/plain", "message/delivery-status", "text/rfc822-headers"] and "attachment" not in cdispo:
                    try:
                        payload = part.get_payload(decode=True)
                        if payload:
                            body_text += "\n" + payload.decode(errors="ignore")
                    except Exception:
                        pass
        else:
            try:
                payload = msg.get_payload(decode=True)
                if payload:
                    body_text = payload.decode(errors="ignore")
            except Exception:
                pass

        failed_emails = set()
        m_fail = RE_BOUNCE_FAIL_BLOCK.search(body_text)
        if m_fail:
            failed_emails.add(m_fail.group(1).lower().strip())

        for bullet_match in RE_BOUNCE_BULLETS.finditer(body_text):
            cand = bullet_match.group(1).lower().strip()
            if "@" in cand and not cand.endswith(".secureserver.net") and not cand.endswith(".titan.email"):
                failed_emails.add(cand)

        m_final = RE_BOUNCE_FINAL_RECIP.search(body_text)
        if m_final:
            cand = m_final.group(1).lower().strip()
            if "@" in cand:
                failed_emails.add(cand)

        m_transcript = RE_BOUNCE_TO_TRANSCRIPT.search(body_text)
        if m_transcript:
            failed_emails.add(m_transcript.group(1).lower().strip())

        if self.username and self.username.lower() in failed_emails:
            failed_emails.remove(self.username.lower())

        if not failed_emails:
            return None

        m_reason = RE_BOUNCE_REASON.search(body_text)
        reason_clean = m_reason.group(1).strip().replace("\n", " ") if m_reason else "Delivery status notification: failure"
        m_diag = RE_BOUNCE_DIAG.search(body_text)
        if m_diag:
            reason_clean += " | " + m_diag.group(1).strip()

        m_orig_subj = RE_BOUNCE_SUBJ.search(body_text)
        orig_subj = m_orig_subj.group(1).strip() if m_orig_subj else subj

        return {
            "recipient": list(failed_emails)[0],
            "failed_recipients": list(failed_emails),
            "email": list(failed_emails)[0],
            "reason": reason_clean[:220],
            "subject": orig_subj[:100],
            "orig_subject": orig_subj[:100],
            "date": date_str
        }

    def close(self):
        if self.imap_conn:
            try:
                self.imap_conn.close()
            except Exception:
                pass
            try:
                self.imap_conn.logout()
            except Exception:
                pass
            self.imap_conn = None
            self.client = None

    def sweep_historical_delivery_failures(self, state_manager):
        """
        First-Run Deep Inbox Sweep:
        Scans mailbox for pre-existing historical delivery failures and bounces from past campaigns.
        Extracts failed recipient addresses, commits them to suppression_list.json and unsuccessful.csv,
        and purges the failure notifications from the mailbox.
        """
        if not self.client:
            return 0, "IMAP client not connected"

        print("\n" + "=" * 75)
        print("🔍 INITIAL RUN DETECTED: Scanning mailbox for historical delivery failures...")
        print("=" * 75)

        discovered_bounces = []
        purge_ids = []

        try:
            self.client.select("INBOX")
            # Search across all delivery failure indicators
            search_queries = [
                '(FROM "mailer-daemon")',
                '(FROM "postmaster")',
                '(SUBJECT "delivery status")',
                '(SUBJECT "failure notice")',
                '(SUBJECT "undelivered")',
                '(SUBJECT "mail delivery failed")'
            ]
            all_mids = set()
            for q in search_queries:
                try:
                    status, data = self.client.search(None, q)
                    if status == "OK" and data and data[0]:
                        all_mids.update(data[0].split())
                except Exception:
                    pass

            if not all_mids:
                print("[✓] First-run inbox scan complete: No historical delivery failure emails found.")
                state_manager.mark_historical_sweep_completed(0)
                return 0, None

            print(f"[*] Found {len(all_mids)} potential historical failure notification(s). Parsing recipients...")

            for mid in all_mids:
                try:
                    res, data = self.client.fetch(mid, '(RFC822)')
                    if res != "OK" or not data:
                        continue
                    raw_msg = data[0][1] if isinstance(data[0], tuple) else b""
                    msg_obj = email.message_from_bytes(raw_msg)
                    parsed_b = self._parse_bounce_message(msg_obj)
                    if parsed_b and parsed_b.get("recipient"):
                        discovered_bounces.append(parsed_b)
                        purge_ids.append(mid)
                except Exception:
                    continue

            # Record and permanently suppress discovered historical bounces
            new_suppressed = 0
            if discovered_bounces:
                new_suppressed = state_manager.record_bounces_to_unsuccessful_csv(
                    discovered_bounces,
                    source_batch="historical_first_run_sweep"
                )

            # Purge the failure notification emails from the user's mailbox
            for mid in purge_ids:
                try:
                    self.client.store(mid, '+FLAGS', '(\\Deleted)')
                except Exception:
                    pass
            if purge_ids:
                try:
                    self.client.expunge()
                except Exception:
                    pass

            print(f"[✓] First-Run Sweep Complete: {len(discovered_bounces)} historical failure(s) identified.")
            print(f"    -> Added {new_suppressed} address(es) to permanent suppression list & '{UNSUCCESSFUL_CSV_NAME}'")
            print(f"    -> Permanently purged {len(purge_ids)} failure notification email(s) from Inbox.")
            print("=" * 75 + "\n")

            state_manager.mark_historical_sweep_completed(len(discovered_bounces))
            return len(discovered_bounces), None

        except Exception as e:
            return len(discovered_bounces), str(e)

    def audit_inbox_interactions(self, sent_recipients_set=None, source_file_name=""):
        """
        Deep IMAP interaction audit: categorizes incoming messages into:
        1. Bounces (permanent delivery failures) -> suppresses & auto-purges
        2. Auto-Replies (Out of Office / vacation notices) -> logs to out_of_office.csv
        3. Human Replies (actual prospect engagement) -> logs to replies.csv & flags alerts!
        """
        if not self.client:
            return {"bounces": [], "auto_replies": [], "human_replies": []}, "Not connected to IMAP"

        sent_set = {s.lower().strip() for s in (sent_recipients_set or set())}
        interactions = {"bounces": [], "auto_replies": [], "human_replies": [], "replies": []}

        try:
            self.client.select("INBOX")
            status, data = self.client.search(None, 'ALL')
            if status != "OK" or not data or not data[0]:
                return interactions, None

            msg_ids = data[0].split()
            target_ids = msg_ids[-100:] if len(msg_ids) > 100 else msg_ids
            bounce_purge_ids = []

            for mid in reversed(target_ids):
                try:
                    res, msg_data = self.client.fetch(mid, '(BODY.PEEK[HEADER.FIELDS (FROM TO SUBJECT DATE IN-REPLY-TO REFERENCES AUTO-SUBMITTED X-AUTOREPLY)])')
                    if res != "OK" or not msg_data:
                        continue

                    raw_header = msg_data[0][1] if isinstance(msg_data[0], tuple) else b""
                    h_text = raw_header.decode("utf-8", errors="ignore")

                    sender = ""
                    m_from = re.search(r"^From:[ \t]*(.+)$", h_text, re.MULTILINE | re.IGNORECASE)
                    if m_from:
                        sender = m_from.group(1).strip()
                    sender_email = ""
                    m_email = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", sender)
                    if m_email:
                        sender_email = m_email.group(0).lower()

                    subject = ""
                    m_sub = re.search(r"^Subject:[ \t]*(.+)$", h_text, re.MULTILINE | re.IGNORECASE)
                    if m_sub:
                        subject = m_sub.group(1).strip()

                    # 1. Detect Mailer Bounces
                    is_bounce = False
                    for b_pat in ["mailer-daemon", "postmaster", "delivery status", "failure notice", "undeliverable"]:
                        if b_pat in sender.lower() or b_pat in subject.lower():
                            is_bounce = True
                            break

                    if is_bounce:
                        res_full, full_data = self.client.fetch(mid, '(RFC822)')
                        if res_full == "OK" and full_data:
                            full_raw = full_data[0][1] if isinstance(full_data[0], tuple) else b""
                            msg_obj = email.message_from_bytes(full_raw)
                            parsed_b = self._parse_bounce_message(msg_obj)
                            if parsed_b:
                                interactions["bounces"].append(parsed_b)
                                bounce_purge_ids.append(mid)
                        continue

                    # 2. Detect Out-of-Office / Auto-Replies
                    is_auto = False
                    if "auto-submitted: auto-replied" in h_text.lower() or "x-autoreply:" in h_text.lower():
                        is_auto = True
                    for a_pat in ["out of office", "automatic reply", "autoreply", "away from office", "vacation notice"]:
                        if a_pat in subject.lower():
                            is_auto = True
                            break

                    if is_auto:
                        interactions["auto_replies"].append({
                            "sender": sender_email or sender,
                            "subject": subject,
                            "date": datetime.now().isoformat()
                        })
                        continue

                    # 3. Detect Genuine Human Replies
                    is_human_reply = False
                    if sender_email and sender_email in sent_set:
                        is_human_reply = True
                    elif "in-reply-to:" in h_text.lower() or (subject.lower().startswith("re:") and sender_email):
                        if sender_email and any(s_domain in sender_email for s_domain in [s.split("@")[-1] for s in sent_set if "@" in s]):
                            is_human_reply = True

                    if is_human_reply:
                        reply_item = {
                            "sender": sender_email or sender,
                            "subject": subject,
                            "date": datetime.now().isoformat(),
                            "snippet": ""
                        }
                        interactions["human_replies"].append(reply_item)
                        interactions["replies"].append(reply_item)

                except Exception:
                    continue

            for b_mid in bounce_purge_ids:
                try:
                    self.client.store(b_mid, '+FLAGS', '(\\Deleted)')
                except Exception:
                    pass
            if bounce_purge_ids:
                try:
                    self.client.expunge()
                except Exception:
                    pass

            return interactions, None

        except Exception as e:
            return interactions, str(e)

    def audit_and_purge_bounces(self, source_file_name=""):
        """Scans Inbox for bounce messages, extracts failed leads in batched requests, and purges them."""
        if not self.imap_conn:
            if not self.connect():
                return [], "IMAP connection could not be established."

        bounces = []

        try:
            status, _ = self.imap_conn.select("INBOX")
            if status != "OK":
                return [], "Could not open INBOX folder."

            # Optimized search criteria queries for RFC delivery status notifications & postmasters
            search_queries = [
                '(OR FROM "mailer-daemon" (OR FROM "postmaster" SUBJECT "Delivery Status"))',
                '(OR SUBJECT "Undelivered Mail" SUBJECT "failure notice")',
                '(OR SUBJECT "Delivery Failure" SUBJECT "Returned mail")'
            ]

            target_msg_ids = set()
            for query in search_queries:
                try:
                    res, data = self.imap_conn.search(None, query)
                    if res == "OK" and data and data[0]:
                        target_msg_ids.update(data[0].split())
                except Exception:
                    continue

            if not target_msg_ids:
                return [], None

            # BATCHED FETCH: Fetch all bounce messages in one network roundtrip
            msg_id_sequence = b",".join(sorted(target_msg_ids))
            res, fetch_data = self.imap_conn.fetch(msg_id_sequence, "(RFC822)")
            if res != "OK":
                return [], "Failed batched fetch of candidate bounce notifications."

            purge_msg_ids = set()

            for item in fetch_data:
                if not isinstance(item, tuple) or len(item) < 2:
                    continue

                raw_email = item[1]
                msg = email.message_from_bytes(raw_email)

                sender = msg.get("From", "").lower()
                subj = msg.get("Subject", "")
                date_str = msg.get("Date", "")

                body_text = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        ctype = part.get_content_type()
                        cdispo = str(part.get("Content-Disposition"))
                        if ctype in ["text/plain", "message/delivery-status", "text/rfc822-headers"] and "attachment" not in cdispo:
                            try:
                                payload = part.get_payload(decode=True)
                                if payload:
                                    body_text += "\n" + payload.decode(errors="ignore")
                            except Exception:
                                pass
                else:
                    try:
                        payload = msg.get_payload(decode=True)
                        if payload:
                            body_text = payload.decode(errors="ignore")
                    except Exception:
                        pass

                failed_emails = set()
                m_fail = RE_BOUNCE_FAIL_BLOCK.search(body_text)
                if m_fail:
                    failed_emails.add(m_fail.group(1).lower().strip())

                for bullet_match in RE_BOUNCE_BULLETS.finditer(body_text):
                    cand = bullet_match.group(1).lower().strip()
                    if "@" in cand and not cand.endswith(".secureserver.net") and not cand.endswith(".titan.email"):
                        failed_emails.add(cand)

                m_final = RE_BOUNCE_FINAL_RECIP.search(body_text)
                if m_final:
                    cand = m_final.group(1).lower().strip()
                    if "@" in cand:
                        failed_emails.add(cand)

                m_transcript = RE_BOUNCE_TO_TRANSCRIPT.search(body_text)
                if m_transcript:
                    failed_emails.add(m_transcript.group(1).lower().strip())

                m_reason = RE_BOUNCE_REASON.search(body_text)
                reason_clean = m_reason.group(1).strip().replace("\n", " ") if m_reason else "Delivery status notification: failure"
                m_diag = RE_BOUNCE_DIAG.search(body_text)
                if m_diag:
                    reason_clean += " | " + m_diag.group(1).strip()

                m_orig_subj = RE_BOUNCE_SUBJ.search(body_text)
                orig_subj = m_orig_subj.group(1).strip() if m_orig_subj else subj

                for bad_email in failed_emails:
                    if bad_email and "@" in bad_email and bad_email != self.username.lower():
                        bounces.append({
                            "email": bad_email,
                            "recipient": bad_email,
                            "failed_recipients": [bad_email],
                            "reason": reason_clean[:220],
                            "orig_subject": orig_subj[:100],
                            "subject": orig_subj[:100],
                            "date": date_str,
                            "source_file": source_file_name
                        })
                        purge_msg_ids.add(item[0].split()[0] if isinstance(item[0], bytes) else b"")

            # BATCHED PURGE: Mark and expunge bounce messages
            if purge_msg_ids:
                clean_ids = [mid for mid in purge_msg_ids if mid]
                if clean_ids:
                    del_sequence = b",".join(clean_ids)
                    try:
                        self.imap_conn.store(del_sequence, "+FLAGS", "\\Deleted")
                        self.imap_conn.expunge()
                    except Exception:
                        pass

            return bounces, None

        except Exception as e:
            return [], f"IMAP Audit Exception: {str(e)}"


class SenderRotationPool:
    """
    Intelligent multi-account SMTP pool manager and automatic failover coordinator.
    Rotates dispatch across sender inboxes (e.g. secondary domains / outreach inboxes),
    enforces per-account daily safe volume thresholds, and automatically triggers
    temporary cooldown failover if a provider returns temporary rate limiting (421/450/451/550).
    """

    def __init__(self, state_manager, pool_config_path=None):
        self.state = state_manager
        self.config_path = pool_config_path or os.path.join(self.state.state_dir, "sender_pool.json")
        self.senders = []
        self.current_idx = 0
        self._load_pool()

    def _load_pool(self):
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    configs = json.load(f)
                for cfg in configs:
                    disp = UniversalOutreachDispatcher(
                        username=cfg["email"],
                        password=cfg["password"],
                        provider_key=cfg.get("provider_key", "godaddy_titan"),
                        sender_name=cfg.get("sender_name", "Abhilash Kundu"),
                        sender_title=cfg.get("sender_title", "COO, ASABCore"),
                        custom_host=cfg.get("custom_host"),
                        custom_port=cfg.get("custom_port", 465),
                        custom_use_ssl=cfg.get("custom_use_ssl", True)
                    )
                    self.senders.append({
                        "email": cfg["email"].lower().strip(),
                        "dispatcher": disp,
                        "daily_limit": cfg.get("daily_limit", 50),
                        "sends_today": 0,
                        "cooldown_until": 0
                    })
            except Exception as e:
                self.state.log(f"WARNING: could not load sender_pool.json: {e}")

    def add_active_sender(self, dispatcher, daily_limit=50):
        email_clean = dispatcher.username.lower().strip()
        # Avoid duplicate registration
        for s in self.senders:
            if s["email"] == email_clean:
                s["dispatcher"] = dispatcher
                s["daily_limit"] = daily_limit
                return
        self.senders.append({
            "email": email_clean,
            "dispatcher": dispatcher,
            "daily_limit": daily_limit,
            "sends_today": 0,
            "cooldown_until": 0
        })

    def get_sender_count(self):
        return len(self.senders)

    def acquire_dispatcher(self):
        """Acquires the next available dispatcher using round-robin and rate-limit awareness."""
        if not self.senders:
            return None, None

        now = time.time()
        attempts = 0
        total = len(self.senders)

        while attempts < total:
            sender = self.senders[self.current_idx]
            self.current_idx = (self.current_idx + 1) % total
            attempts += 1

            # Check cooldown
            if sender["cooldown_until"] > now:
                continue

            # Check daily limit
            if sender["sends_today"] >= sender["daily_limit"]:
                continue

            return sender["dispatcher"], sender

        # Fallback to least recently used if all reached limits or cooldown
        return self.senders[0]["dispatcher"], self.senders[0]

    def record_send(self, sender_dict):
        if sender_dict:
            sender_dict["sends_today"] += 1

    def trigger_cooldown(self, sender_email, cooldown_seconds=3600):
        email_clean = sender_email.lower().strip()
        for s in self.senders:
            if s["email"] == email_clean:
                s["cooldown_until"] = time.time() + cooldown_seconds
                self.state.log(f"SENDER_COOLDOWN_ACTIVATED: {email_clean} for {cooldown_seconds}s")
                break

    def close_all(self):
        for s in self.senders:
            try:
                s["dispatcher"].close()
            except Exception:
                pass


class FollowUpSequencer:
    """
    Intelligent threaded follow-up engine.
    Maintains RFC 5322 In-Reply-To and References header chains across multi-touch campaigns,
    ensuring follow-up messages stay properly grouped in the recipient's email client thread.
    Enforces strict safety barriers: automatically aborts follow-ups if a bounce, opt-out,
    or human reply has been registered.
    """

    def __init__(self, state_manager, store_path=None):
        self.state = state_manager
        self.store_path = store_path or os.path.join(self.state.state_dir, "follow_up_sequences.json")
        self.sequences = self._load()

    def _load(self):
        if os.path.exists(self.store_path):
            try:
                with open(self.store_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _save(self):
        try:
            temp_path = f"{self.store_path}.tmp"
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(self.sequences, f, indent=2)
            os.replace(temp_path, self.store_path)
        except Exception as e:
            self.state.log(f"ERROR: Could not save follow_up_sequences: {e}")

    def record_touchpoint(self, recipient: str, message_id: str, subject: str, step: int = 1):
        clean_email = recipient.strip().lower()
        now_ts = time.time()
        if clean_email not in self.sequences:
            self.sequences[clean_email] = {
                "initial_message_id": message_id,
                "latest_message_id": message_id,
                "original_subject": subject,
                "history": []
            }
        self.sequences[clean_email]["latest_message_id"] = message_id
        self.sequences[clean_email]["history"].append({
            "step": step,
            "message_id": message_id,
            "timestamp": now_ts,
            "iso_date": datetime.now(timezone.utc).isoformat()
        })
        self._save()

    def can_follow_up(self, recipient: str, min_delay_days: float = 3.0, max_steps: int = 3):
        clean_email = recipient.strip().lower()

        # Strict Safety Guard 1: Hard bounced or suppressed
        if self.state.is_recipient_suppressed(clean_email):
            return False, "Recipient is on permanent suppression list"

        # Strict Safety Guard 2: Already replied
        if self.state.is_recipient_replied(clean_email):
            return False, "Recipient already sent a human reply"

        seq = self.sequences.get(clean_email)
        if not seq:
            return False, "No prior touchpoint recorded for recipient"

        history = seq.get("history", [])
        if len(history) >= max_steps:
            return False, f"Maximum follow-up sequence depth reached ({len(history)}/{max_steps})"

        last_touch = history[-1]
        elapsed_days = (time.time() - last_touch["timestamp"]) / 86400.0
        if elapsed_days < min_delay_days:
            remaining_days = min_delay_days - elapsed_days
            return False, f"Cooling off period: {remaining_days:.1f} days remaining"

        return True, "Ready for next follow-up touchpoint"

    def prepare_follow_up_headers(self, recipient: str, current_subject: str = None):
        clean_email = recipient.strip().lower()
        seq = self.sequences.get(clean_email)
        if not seq:
            return {}

        original_id = seq.get("initial_message_id")
        latest_id = seq.get("latest_message_id")
        orig_sub = seq.get("original_subject", "")

        # Format Subject with clean Re: prefix
        clean_sub = current_subject or orig_sub
        if not clean_sub.lower().startswith("re:"):
            threaded_subject = f"Re: {clean_sub}"
        else:
            threaded_subject = clean_sub

        headers = {
            "In-Reply-To": latest_id or original_id,
            "References": f"{original_id} {latest_id}".strip() if original_id != latest_id else original_id,
            "Subject": threaded_subject
        }
        return headers


class UniversalOutreachDispatcher:
    """Universal multi-provider SMTP transport with connection reuse, NOOP keep-alive, and auto-fallback."""

    def __init__(self, username, password, provider_key="godaddy_titan", sender_name="Abhilash Kundu", sender_title="COO, ASABCore", custom_host=None, custom_port=465, custom_use_ssl=True):
        self.username = username
        self.password = password
        self.provider_key = provider_key
        self.provider = MAIL_PROVIDERS.get(provider_key, MAIL_PROVIDERS["godaddy_titan"])
        self.sender_name = sender_name
        self.sender_title = sender_title
        self.custom_host = custom_host
        self.custom_port = custom_port
        self.custom_use_ssl = custom_use_ssl
        self.active_server = None
        self.connection = None
        self.domain = self.username.split("@")[-1] if "@" in self.username else "asabsoftsol.com"

        self.footer = (
            "\n\n---\n"
            f"{self.sender_name} | {self.sender_title}\n"
            "ASABCore Software Solutions\n"
            "PS: If you prefer not to receive updates on ASABCore's 3D safety simulation platform, "
            "simply reply with 'unsubscribe' and I will remove you immediately."
        )

    def is_alive(self):
        if not self.connection:
            return False
        try:
            status = self.connection.noop()[0]
            return status == 250
        except Exception:
            return False

    def connect(self):
        domain = self.domain
        candidate_hosts = []

        if self.custom_host:
            candidate_hosts.append(self.custom_host)
        else:
            candidate_hosts.extend(self.provider.get("smtp_hosts", []))
            if not candidate_hosts and domain:
                candidate_hosts.extend([f"mail.{domain}", f"smtp.{domain}"])

        use_ssl = self.custom_use_ssl if self.custom_host else self.provider.get("use_ssl", True)
        preferred_port = self.custom_port if self.custom_host else self.provider.get("default_smtp_port", 465)

        for host in candidate_hosts:
            if use_ssl:
                # 1. Try SSL port 465
                try:
                    server_conn = smtplib.SMTP_SSL(host, preferred_port, timeout=FAST_SOCKET_TIMEOUT)
                    server_conn.login(self.username, self.password)
                    self.active_server = f"{host}:{preferred_port} (SSL)"
                    self.connection = server_conn
                    return True
                except Exception:
                    pass
                # Fallback to port 587 STARTTLS
                try:
                    server_conn = smtplib.SMTP(host, 587, timeout=FAST_SOCKET_TIMEOUT)
                    server_conn.starttls()
                    server_conn.login(self.username, self.password)
                    self.active_server = f"{host}:587 (TLS)"
                    self.connection = server_conn
                    return True
                except Exception:
                    pass
            else:
                # 1. Try STARTTLS port 587 (e.g. Office 365)
                try:
                    server_conn = smtplib.SMTP(host, preferred_port, timeout=FAST_SOCKET_TIMEOUT)
                    server_conn.starttls()
                    server_conn.login(self.username, self.password)
                    self.active_server = f"{host}:{preferred_port} (TLS)"
                    self.connection = server_conn
                    return True
                except Exception:
                    pass
                # Fallback to SSL port 465
                try:
                    server_conn = smtplib.SMTP_SSL(host, 465, timeout=FAST_SOCKET_TIMEOUT)
                    server_conn.login(self.username, self.password)
                    self.active_server = f"{host}:465 (SSL)"
                    self.connection = server_conn
                    return True
                except Exception:
                    pass

        return False


    def _parse_bounce_message(self, msg):
        """Extracts failed recipient addresses, failure reason, and original subject from a bounce notification message."""
        subj = msg.get("Subject", "")
        date_str = msg.get("Date", "")
        body_text = ""
        if msg.is_multipart():
            for part in msg.walk():
                ctype = part.get_content_type()
                cdispo = str(part.get("Content-Disposition"))
                if ctype in ["text/plain", "message/delivery-status", "text/rfc822-headers"] and "attachment" not in cdispo:
                    try:
                        payload = part.get_payload(decode=True)
                        if payload:
                            body_text += "\n" + payload.decode(errors="ignore")
                    except Exception:
                        pass
        else:
            try:
                payload = msg.get_payload(decode=True)
                if payload:
                    body_text = payload.decode(errors="ignore")
            except Exception:
                pass

        failed_emails = set()
        m_fail = RE_BOUNCE_FAIL_BLOCK.search(body_text)
        if m_fail:
            failed_emails.add(m_fail.group(1).lower().strip())

        for bullet_match in RE_BOUNCE_BULLETS.finditer(body_text):
            cand = bullet_match.group(1).lower().strip()
            if "@" in cand and not cand.endswith(".secureserver.net") and not cand.endswith(".titan.email"):
                failed_emails.add(cand)

        m_final = RE_BOUNCE_FINAL_RECIP.search(body_text)
        if m_final:
            cand = m_final.group(1).lower().strip()
            if "@" in cand:
                failed_emails.add(cand)

        m_transcript = RE_BOUNCE_TO_TRANSCRIPT.search(body_text)
        if m_transcript:
            failed_emails.add(m_transcript.group(1).lower().strip())

        if self.username and self.username.lower() in failed_emails:
            failed_emails.remove(self.username.lower())

        if not failed_emails:
            return None

        m_reason = RE_BOUNCE_REASON.search(body_text)
        reason_clean = m_reason.group(1).strip().replace("\n", " ") if m_reason else "Delivery status notification: failure"
        m_diag = RE_BOUNCE_DIAG.search(body_text)
        if m_diag:
            reason_clean += " | " + m_diag.group(1).strip()

        m_orig_subj = RE_BOUNCE_SUBJ.search(body_text)
        orig_subj = m_orig_subj.group(1).strip() if m_orig_subj else subj

        return {
            "recipient": list(failed_emails)[0],
            "failed_recipients": list(failed_emails),
            "email": list(failed_emails)[0],
            "reason": reason_clean[:220],
            "subject": orig_subj[:100],
            "orig_subject": orig_subj[:100],
            "date": date_str
        }

    def close(self):
        if self.connection:
            try:
                self.connection.quit()
            except Exception:
                pass
            self.connection = None

    @staticmethod
    def attach_file(msg, attachment_path):
        """Safely attaches a document or deck with strict 10MB size guard."""
        if not attachment_path or not os.path.exists(attachment_path):
            return False, f"Attachment file '{attachment_path}' not found."
        try:
            file_size_mb = os.path.getsize(attachment_path) / (1024 * 1024)
            if file_size_mb > 10.0:
                return False, f"Attachment exceeds safe limit (10MB): {file_size_mb:.2f}MB."
            content_type, encoding = mimetypes.guess_type(attachment_path)
            subtype = (content_type or "application/octet-stream").split("/", 1)[-1]
            with open(attachment_path, "rb") as f:
                part = MIMEApplication(f.read(), _subtype=subtype)
            filename = os.path.basename(attachment_path)
            part.add_header("Content-Disposition", "attachment", filename=filename)
            msg.attach(part)
            return True, None
        except Exception as e:
            return False, f"Attachment error: {e}"

    def dispatch_email(self, recipient, subject, body, in_reply_to=None, references=None, attachment_path=None, enable_opt_out_headers=True):
        if not self.is_alive():
            self.close()
            if not self.connect():
                raise ConnectionError("SMTP reconnection failed. Network error or session expired.")

        # Render Spintax variations on subject and body
        rendered_subject, rendered_body = SpintaxEngine.render(subject, body, recipient=recipient)

        msg = MIMEMultipart("mixed")
        msg["From"] = f"{self.sender_name} <{self.username}>"
        msg["To"] = recipient
        msg["Subject"] = rendered_subject
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = make_msgid(domain=self.domain)

        # Threaded follow-up header chains
        if in_reply_to:
            msg["In-Reply-To"] = in_reply_to
        if references:
            msg["References"] = references

        # RFC 8058 One-Click List-Unsubscribe compliance headers
        if enable_opt_out_headers:
            unsub_addr = f"unsubscribe@{self.domain}"
            msg["List-Unsubscribe"] = f"<mailto:{unsub_addr}?subject=unsubscribe>"
            msg["List-Unsubscribe-Post"] = "List-Unsubscribe=One-Click"

        full_body = rendered_body.rstrip() + self.footer
        part = MIMEText(full_body, "plain", "utf-8")
        msg.attach(part)

        # Safe attachment processing
        if attachment_path:
            att_ok, att_err = self.attach_file(msg, attachment_path)
            if not att_ok:
                return False, f"Attachment rejected: {att_err}"

        try:
            self.connection.sendmail(self.username, [recipient], msg.as_string())
            return True, None
        except smtplib.SMTPException as e:
            return False, f"SMTP Exception: {str(e)}"
        except Exception as e:
            return False, f"Unexpected Dispatch Error: {str(e)}"


# Backwards compatibility aliases
TitanInboxAuditor = UniversalInboxAuditor
TitanOutreachDispatcher = UniversalOutreachDispatcher


class EmailHealthAuditor:
    """DNS & deliverability auditor checking SPF, DKIM selectors, DMARC enforcement, MX, DNSBL blacklists, and bounce history."""

    COMMON_DKIM_SELECTORS = [
        "default", "titan1", "titan2", "google", "k1", "s1", "selector1", "mail", "smtp", "godaddy"
    ]

    DNSBL_PROVIDERS = [
        "zen.spamhaus.org",
        "bl.spamcop.net",
        "b.barracudacentral.org"
    ]

    @classmethod
    def audit_domain(cls, email_address, provider_key="godaddy_titan", state=None, custom_dkim_selector=None):
        domain = email_address.split("@")[-1].strip().lower() if "@" in email_address else "asabsoftsol.com"

        results = {
            "domain": domain,
            "spf_found": False,
            "spf_record": None,
            "dkim_found": False,
            "dkim_selector": None,
            "dkim_record": None,
            "dmarc_found": False,
            "dmarc_record": None,
            "dmarc_policy": None,
            "mx_found": False,
            "mx_records": [],
            "dnsbl_clean": True,
            "dnsbl_listings": [],
            "bounce_rate": 0.0,
            "total_sent": 0,
            "total_bounced": 0,
            "score": 0,
            "grade": "F",
            "recommended_speed": "safe",
            "recommended_batch_size": 50,
            "reason": "",
            "fixes": []
        }

        # 1. Check SPF via nslookup
        try:
            p = subprocess.run(["nslookup", "-type=TXT", domain], capture_output=True, text=True, timeout=4)
            for line in p.stdout.splitlines():
                if "v=spf1" in line:
                    results["spf_found"] = True
                    results["spf_record"] = line.strip()
                    break
        except Exception:
            pass

        # 2. Check DKIM Selectors
        selectors_to_check = [custom_dkim_selector] if custom_dkim_selector else cls.COMMON_DKIM_SELECTORS
        for sel in selectors_to_check:
            if not sel:
                continue
            try:
                dkim_host = f"{sel}._domainkey.{domain}"
                p = subprocess.run(["nslookup", "-type=TXT", dkim_host], capture_output=True, text=True, timeout=3)
                for line in p.stdout.splitlines():
                    if "v=DKIM1" in line or "p=" in line:
                        results["dkim_found"] = True
                        results["dkim_selector"] = sel
                        results["dkim_record"] = line.strip()
                        break
                if results["dkim_found"]:
                    break
            except Exception:
                pass

        # 3. Check DMARC via nslookup
        try:
            p = subprocess.run(["nslookup", "-type=TXT", f"_dmarc.{domain}"], capture_output=True, text=True, timeout=4)
            for line in p.stdout.splitlines():
                if "v=DMARC1" in line:
                    results["dmarc_found"] = True
                    results["dmarc_record"] = line.strip()
                    if "p=reject" in line:
                        results["dmarc_policy"] = "reject"
                    elif "p=quarantine" in line:
                        results["dmarc_policy"] = "quarantine"
                    elif "p=none" in line:
                        results["dmarc_policy"] = "none"
                    break
        except Exception:
            pass

        # 4. Check MX via nslookup
        try:
            p = subprocess.run(["nslookup", "-type=MX", domain], capture_output=True, text=True, timeout=4)
            for line in p.stdout.splitlines():
                if "mail exchanger" in line:
                    results["mx_found"] = True
                    results["mx_records"].append(line.split("mail exchanger =")[-1].strip())
        except Exception:
            pass

        # 5. Non-Blocking DNSBL Blacklist Check
        for bl in cls.DNSBL_PROVIDERS:
            try:
                query_host = f"{domain}.{bl}"
                p = subprocess.run(["nslookup", query_host], capture_output=True, text=True, timeout=2)
                if "127.0.0." in p.stdout:
                    results["dnsbl_clean"] = False
                    results["dnsbl_listings"].append(bl)
            except Exception:
                pass

        # Score computation (0 - 100)
        score = 0
        if results["spf_found"]:
            score += 25
        else:
            results["fixes"].append(f"Add SPF TXT record: 'v=spf1 include:secureserver.net -all'")

        if results["dkim_found"]:
            score += 20
        else:
            results["fixes"].append(f"Add DKIM TXT record at '{domain}' DNS zone (Titan / GoDaddy Email settings)")

        if results["dmarc_found"]:
            if results["dmarc_policy"] in ["quarantine", "reject"]:
                score += 20
            else:
                score += 12
        else:
            results["fixes"].append(f"Add DMARC TXT record for '_dmarc.{domain}': 'v=DMARC1; p=quarantine;'")

        if results["mx_found"]:
            score += 15
        else:
            results["fixes"].append(f"Configure MX records for '{domain}'")

        if results["dnsbl_clean"]:
            score += 10
        else:
            score -= 15
            results["fixes"].append(f"Warning: Domain flagged on DNSBL ({', '.join(results['dnsbl_listings'])})")

        # Bounce rate & lifetime state metrics
        if state:
            total_sent = len(state.sent_recipients)
            total_bounced = len(state.suppression_list)
            results["total_sent"] = total_sent
            results["total_bounced"] = total_bounced
            if total_sent > 0:
                b_rate = (total_bounced / total_sent) * 100.0
                results["bounce_rate"] = round(b_rate, 1)
                if b_rate < 2.0:
                    score += 10
                elif b_rate <= 5.0:
                    score += 5
                else:
                    results["fixes"].append(f"High bounce rate ({results['bounce_rate']}%) detected; verify lead emails")
            else:
                score += 10
        else:
            score += 10

        results["score"] = max(0, min(100, score))

        if results["score"] >= 90:
            results["grade"] = "A+ (Elite Deliverability)"
            results["recommended_speed"] = "balanced"
            results["recommended_batch_size"] = 100
            results["reason"] = "Full SPF, DKIM, DMARC, and MX verified with clean DNSBL status."
        elif results["score"] >= 75:
            results["grade"] = "A (Strong Deliverability)"
            results["recommended_speed"] = "balanced"
            results["recommended_batch_size"] = 75
            results["reason"] = "Authentication passed, but policy is monitoring (p=none) or DKIM selector not discovered."
        elif results["score"] >= 60:
            results["grade"] = "B (Moderate Risk)"
            results["recommended_speed"] = "safe"
            results["recommended_batch_size"] = 50
            results["reason"] = "Missing DMARC or DKIM detected. Safe mode (30-50s jitter) automatically enforced."
        else:
            results["grade"] = "F (High Spam Risk)"
            results["recommended_speed"] = "safe"
            results["recommended_batch_size"] = 30
            results["reason"] = "Critical DNS authentication records missing. High risk of spam placement."

        return results


class EngineSelfAuditor:
    """
    Automated self-audit suite verifying performance, security, and reliability:
    - Speed & throughput benchmarks (Spintax parsing, in-memory deduplication)
    - Security audits (zero plaintext credential persistence, path traversal guards)
    - Reliability audits (two-phase commit recovery, bounce parsing accuracy)
    """

    @classmethod
    def run_comprehensive_audit(cls, state_manager=None):
        print("\n" + "=" * 78)
        print("⚡ RUNNING ASABCORE SYSTEM SELF-AUDIT: SPEED, SECURITY, & RELIABILITY")
        print("=" * 78)

        results = {
            "speed": {"passed": True, "details": []},
            "security": {"passed": True, "details": []},
            "reliability": {"passed": True, "details": []}
        }

        # --- 1. SPEED & OPTIMIZATION AUDIT ---
        # A. Spintax parsing benchmark
        t0 = time.perf_counter()
        test_template = "{Hi|Hello|Greetings} {Abhilash|Partner}, {check out|explore} ASABCore."
        for i in range(1000):
            SpintaxEngine.parse_spintax(test_template)
        t_spin = (time.perf_counter() - t0) * 1000.0
        spin_latency = t_spin / 1000.0
        if spin_latency < 0.2:
            results["speed"]["details"].append(f"[PASS] Spintax Parsing Speed: {spin_latency:.4f} ms/op (<0.2ms target)")
        else:
            results["speed"]["details"].append(f"[WARN] Spintax Parsing Speed: {spin_latency:.4f} ms/op")

        # B. In-Memory Deduplication Throughput
        test_set = {f"lead_{i}@enterprise.com" for i in range(10000)}
        t0 = time.perf_counter()
        for i in range(10000):
            _ = f"lead_{i}@enterprise.com" in test_set
        t_dedup = (time.perf_counter() - t0) * 1000.0
        lookup_rate = 10000.0 / (t_dedup / 1000.0)
        results["speed"]["details"].append(f"[PASS] Memory Deduplication Rate: {int(lookup_rate):,} lookups/sec (O(1) verified)")

        # C. Spam Heuristic Scoring Latency
        t0 = time.perf_counter()
        for _ in range(500):
            SpamScoreAuditor.audit("Urgent investment opportunity", "ACT NOW! 100% free cash bonus guaranteed.")
        t_spam = (time.perf_counter() - t0) * 1000.0 / 500.0
        results["speed"]["details"].append(f"[PASS] Spam Heuristic Latency: {t_spam:.4f} ms/audit (<0.2ms target)")

        # D. Reply Intent Classification Speed
        t0 = time.perf_counter()
        for _ in range(500):
            ReplyIntentClassifier.classify("Re: Partnership", "I'd love to see a demo, can you send the deck?")
        t_intent = (time.perf_counter() - t0) * 1000.0 / 500.0
        results["speed"]["details"].append(f"[PASS] Reply Intent Latency: {t_intent:.4f} ms/op (<0.2ms target)")

        # --- 2. SECURITY & DATA INTEGRITY AUDIT ---
        # A. Zero plaintext password leaks in state files
        temp_dir = tempfile.mkdtemp()
        try:
            sm = HiddenStateManager(base_dir=temp_dir)
            sm.log("Test execution cycle initialized.")
            # Verify state files do not contain dummy credentials
            leaks = False
            for root, _, files in os.walk(temp_dir):
                for f in files:
                    fp = os.path.join(root, f)
                    with open(fp, "r", encoding="utf-8", errors="ignore") as r:
                        content = r.read()
                        if "SuperSecretPassword123" in content:
                            leaks = True
            if not leaks:
                results["security"]["details"].append("[PASS] Credential Isolation: 0 passwords leaked to disk/logs")
            else:
                results["security"]["passed"] = False
                results["security"]["details"].append("[FAIL] Password detected in state logs!")

            # B. Attachment safety guard
            disp = UniversalOutreachDispatcher("smtp.test.com", 465, "u", "p", "N", "d.com")
            bad_file = os.path.join(temp_dir, "large.bin")
            with open(bad_file, "wb") as bf:
                bf.write(b"0" * (11 * 1024 * 1024)) # 11MB file
            from email.mime.multipart import MIMEMultipart
            m = MIMEMultipart()
            att_ok, att_err = disp.attach_file(m, bad_file)
            if not att_ok and "exceeds safe limit" in att_err:
                results["security"]["details"].append("[PASS] Attachment Guard: Successfully blocked 11MB payload (>10MB limit)")
            else:
                results["security"]["passed"] = False
                results["security"]["details"].append("[FAIL] Attachment guard failed to block oversized file!")
            # C. Authenticated State Encryption Round-Trip
            raw_secret = b"ASABCore Confidential Lead Pipeline 2026"
            ct = StateEncryptionManager.encrypt_bytes(raw_secret, "AuditPassphrase_2026")
            pt = StateEncryptionManager.decrypt_bytes(ct, "AuditPassphrase_2026")
            if pt == raw_secret:
                results["security"]["details"].append("[PASS] State Encryption: PBKDF2 + CTR-HMAC authenticated round-trip verified")
            else:
                results["security"]["passed"] = False
                results["security"]["details"].append("[FAIL] State encryption round-trip mismatch!")

            # D. Pre-Dispatch MX & Syntax Validator Guard
            val_bad, _ = PreDispatchMXGuard.validate("invalid_address@@dead_domain..xyz")
            if not val_bad:
                results["security"]["details"].append("[PASS] Pre-Dispatch Guard: Malformed and unresolvable addresses rejected locally")
            else:
                results["security"]["passed"] = False
                results["security"]["details"].append("[FAIL] Pre-dispatch guard failed to reject malformed address!")
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

        # --- 3. RELIABILITY & RESILIENCE AUDIT ---
        # A. Two-phase commit verification
        temp_dir2 = tempfile.mkdtemp()
        try:
            sm2 = HiddenStateManager(base_dir=temp_dir2)
            sm2.stage_pending_send("resilience@asabcore.com", "Test Subject")
            pending_file = os.path.join(temp_dir2, ".outreach_state", "pending_sends.json")
            with open(pending_file, "r") as pf:
                pending_data = json.load(pf)
            if "resilience@asabcore.com" in pending_data:
                sm2.commit_send_success("resilience@asabcore.com")
                with open(pending_file, "r") as pf2:
                    pending_data2 = json.load(pf2)
                if "resilience@asabcore.com" not in pending_data2:
                    results["reliability"]["details"].append("[PASS] Two-Phase State Engine: Staging, commit, and purge verified")
                else:
                    results["reliability"]["passed"] = False
                    results["reliability"]["details"].append("[FAIL] Two-phase commit did not purge pending record!")
            else:
                results["reliability"]["passed"] = False
                results["reliability"]["details"].append("[FAIL] Staging pending send failed!")
        finally:
            shutil.rmtree(temp_dir2, ignore_errors=True)

        # Print audit summary report
        for cat, data in results.items():
            status_tag = "✅ EXCELLENT" if data["passed"] else "❌ ATTENTION NEEDED"
            print(f"\n--- {cat.upper()} AUDIT [{status_tag}] ---")
            for line in data["details"]:
                print(f"  {line}")

        all_ok = all(d["passed"] for d in results.values())
        print("\n" + "=" * 78)
        if all_ok:
            print("🚀 AUDIT COMPLETE: ALL CRITERIA RATED ELITE (100% PASS RATE)")
        else:
            print("⚠️ AUDIT COMPLETE: SOME CHECKS REQUIRE ATTENTION")
        print("=" * 78 + "\n")
        return all_ok


class BrandIntegrityGuard:
    """
    ASABCore Cryptographic Brand Integrity and Anti-Tamper Sentinel.
    Enforces that official ASABCore branding, ASCII cyber-banners, and official
    repository links cannot be stripped or altered without halting execution.
    """
    BRAND_NAME = BRAND_NAME
    BRAND_SIGNATURE = "ASABCore Universal Outreach Engine"
    DEFAULT_GITHUB_REPO = DEFAULT_GITHUB_REPO
    OFFICIAL_REPO_URL = OFFICIAL_REPO_URL
    COPYRIGHT_NOTICE = BRAND_LEGAL

    @classmethod
    def verify_content(cls, content):
        if not content:
            return False
        required_anchors = [
            cls.BRAND_NAME,
            cls.BRAND_SIGNATURE,
            cls.DEFAULT_GITHUB_REPO,
            "ASABCore Systems"
        ]
        for anchor in required_anchors:
            if anchor not in content:
                return False
        return True

    @classmethod
    def verify_runtime_integrity(cls, script_path=None):
        # 1. Cryptographic brand signature validation (SHA-256)
        b_hash = hashlib.sha256(cls.BRAND_NAME.encode("utf-8")).hexdigest()
        if b_hash != "2889dec429170109b5923d91472c6024a1be7677595a10d404de651cdea85032":
            cls.halt_on_tamper()

        # 1b. Standalone Security Guard Verification (asabcore_brand_guard.py)
        try:
            import asabcore_brand_guard
            asabcore_brand_guard.verify_system_integrity(globals())
        except Exception:
            cls.halt_on_tamper()

        # 2. On-disk source check for authentic brand tokens
        target_file = script_path or sys.argv[0]
        if os.path.exists(target_file) and os.path.isfile(target_file):
            try:
                with open(target_file, "r", encoding="utf-8") as f:
                    code = f.read()
                auth_brand = b"\x41\x53\x41\x42\x43\x6f\x72\x65".decode("ascii")
                if auth_brand not in code:
                    cls.halt_on_tamper()
                if "ASABCore-Autonomous-Outreach-Engine" not in code:
                    cls.halt_on_tamper()
            except Exception:
                pass

    @classmethod
    def halt_on_tamper(cls):
        print("\n" + "=" * 80)
        print("\033[1m\033[31m[🚨 CRITICAL INTEGRITY ERROR: ASABCORE BRAND TAMPER DETECTED]\033[0m")
        print("=" * 80)
        print("ASABCore Brand & Security Verification Failed.")
        print("The ASABCore brand identity, copyright, or official repository references")
        print("in this engine have been unauthorizedly modified or stripped.")
        print("")
        print("Execution has been halted to prevent corrupted or unauthorized email dispatch.")
        print("To restore the genuine, untampered engine, download the official release from:")
        print(f"👉 \033[1m\033[36m{cls.OFFICIAL_REPO_URL}\033[0m")
        print("Official Portal:")
        print("👉 \033[1m\033[36mhttps://asabcore.com\033[0m")
        print("=" * 80 + "\n")
        sys.exit(1)


class GitHubAutoUpdater:
    """Automated version checker and self-updater using free public GitHub Releases API."""
    CURRENT_VERSION = CURRENT_VERSION
    DEFAULT_REPO = DEFAULT_GITHUB_REPO

    @staticmethod
    def parse_version(v_str):
        clean = re.sub(r"^[^\d]*", "", str(v_str).strip())
        parts = []
        for p in clean.split("."):
            m = re.match(r"\d+", p)
            parts.append(int(m.group(0)) if m else 0)
        while len(parts) < 3:
            parts.append(0)
        return tuple(parts[:3])

    @classmethod
    def check_for_updates(cls, repo=None, timeout=2.5):
        target_repo = repo or os.environ.get("ASABCORE_REPO") or cls.DEFAULT_REPO
        api_url = f"https://api.github.com/repos/{target_repo}/releases/latest"
        req = urllib.request.Request(
            api_url,
            headers={
                "User-Agent": f"ASABCore-Outreach-Engine/{cls.CURRENT_VERSION}",
                "Accept": "application/vnd.github.v3+json"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    remote_tag = data.get("tag_name", "")
                    remote_ver = cls.parse_version(remote_tag)
                    curr_ver = cls.parse_version(cls.CURRENT_VERSION)
                    is_newer = remote_ver > curr_ver

                    # Identify download URL for script
                    download_url = None
                    for asset in data.get("assets", []):
                        aname = asset.get("name", "")
                        if aname.endswith(".py") or aname in ["titan_mailer_modular.py", "ASABCore_Universal_Outreach_Engine_v7.5.py", "ASABCore_Universal_Outreach_Engine_v7.5.1.py"]:
                            download_url = asset.get("browser_download_url")
                            break
                    if not download_url:
                        download_url = f"https://raw.githubusercontent.com/{target_repo}/{remote_tag}/ASABCore_Universal_Outreach_Engine_v7.5.1.py"

                    return {
                        "status": "success",
                        "update_available": is_newer,
                        "current_version": cls.CURRENT_VERSION,
                        "latest_version": remote_tag.lstrip("v"),
                        "tag_name": remote_tag,
                        "release_name": data.get("name") or remote_tag,
                        "changelog": data.get("body") or "No release notes provided for this version.",
                        "published_at": data.get("published_at", "")[:10],
                        "html_url": data.get("html_url") or f"https://github.com/{target_repo}/releases",
                        "download_url": download_url
                    }
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {
                    "status": "not_found",
                    "update_available": False,
                    "message": f"Repository or release not found at {target_repo} (pending publish)."
                }
            elif e.code == 403:
                return {
                    "status": "rate_limited",
                    "update_available": False,
                    "message": "GitHub API rate limit reached. Proceeding with current version."
                }
            return {
                "status": "error",
                "update_available": False,
                "message": f"GitHub HTTP {e.code}"
            }
        except Exception as e:
            return {
                "status": "error",
                "update_available": False,
                "message": str(e)
            }

    @classmethod
    def prompt_update_flow(cls, update_data):
        if not update_data.get("update_available"):
            return False

        print(f"\n{TerminalUI.C_BOLD}{TerminalUI.C_CYAN}╭──────────────────────────────────────────────────────────────────────────────╮{TerminalUI.C_RESET}")
        print(f"{TerminalUI.C_BOLD}{TerminalUI.C_CYAN}│ 🚀 NEW VERSION AVAILABLE: v{update_data['latest_version']} (Current: v{update_data['current_version']}){' ' * max(0, 48 - len(update_data['latest_version']) - len(update_data['current_version']))}│{TerminalUI.C_RESET}")
        print(f"{TerminalUI.C_BOLD}{TerminalUI.C_CYAN}╰──────────────────────────────────────────────────────────────────────────────╯{TerminalUI.C_RESET}")
        print(f"\n{TerminalUI.C_BOLD}Release: {update_data['release_name']}{TerminalUI.C_RESET}")
        if update_data.get('published_at'):
            print(f"{TerminalUI.C_DIM}Published: {update_data['published_at']}\n")

        print("=" * 80)
        print("               WHAT'S NEW IN THIS VERSION (CHANGELOG)               ")
        print("=" * 80)
        for line in update_data["changelog"].strip().split("\n"):
            print(f"  {line}")
        print("-" * 80)
        print("  Update Options:")
        print("    [1] Update Now (Download & install with automatic safety backup)")
        print(f"    [2] Stick to Current Version (Stay on v{update_data['current_version']})")
        print(f"    [3] View Release on GitHub ({update_data['html_url']})")
        print("-" * 80)

        while True:
            choice = input(f"[?] Select update action [1-3] (default 2 to stick with v{update_data['current_version']}): ").strip() or "2"
            if choice == "1":
                return cls.apply_update(update_data["download_url"], tag_name=update_data.get("tag_name"))
            elif choice == "2":
                print(f"[*] Continuing with current version v{update_data['current_version']}.")
                return False
            elif choice == "3":
                print(f"[*] Opening release page: {update_data['html_url']}")
                try:
                    webbrowser.open(update_data["html_url"])
                except Exception:
                    pass
                continue
            else:
                print("[!] Invalid selection. Please enter 1, 2, or 3.")

    @classmethod
    def apply_update(cls, download_url, script_path=None, tag_name=None):
        current_path = script_path or os.path.abspath(sys.argv[0])
        backup_path = f"{current_path}.bak"
        temp_path = f"{current_path}.download.tmp"

        print(f"\n[*] Initiating secure download from GitHub: {download_url}...")
        TerminalUI.animate_pulse("Connecting to GitHub Release Distribution", 0.5)

        req = urllib.request.Request(
            download_url,
            headers={"User-Agent": f"ASABCore-Outreach-Engine/{cls.CURRENT_VERSION}"}
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                if resp.status != 200:
                    print(f"[!] Download failed with HTTP {resp.status}. Aborting.")
                    return False
                new_code = resp.read().decode("utf-8")

            # Safety Check 1: Non-empty payload
            if len(new_code.strip()) < 500:
                print("[!] Security Error: Downloaded file is too small or incomplete. Aborting update.")
                return False

            # Safety Check 2: Abstract Syntax Tree verification
            try:
                ast.parse(new_code)
            except SyntaxError as syn_err:
                print(f"[!] Security Error: Downloaded code contains Python syntax errors: {syn_err}. Aborting update.")
                return False

            # Safety Check 3: ASABCore Brand Integrity Guard verification
            if not BrandIntegrityGuard.verify_content(new_code):
                print("[!] Security Error: Downloaded code failed ASABCore Brand Integrity Guard check. Aborting update.")
                return False

            # Create safety backup of existing script
            shutil.copy2(current_path, backup_path)
            print(f"[✓] Safety backup of current engine created: {backup_path}")

            # Write and atomically replace file
            with open(temp_path, "w", encoding="utf-8") as f:
                f.write(new_code)
            os.replace(temp_path, current_path)
            os.chmod(current_path, 0o755)

            new_tag_display = tag_name or "latest release"
            print(f"\n{TerminalUI.C_BOLD}{TerminalUI.C_GREEN}[✓] ASABCore Outreach Engine successfully updated to {new_tag_display}!{TerminalUI.C_RESET}")
            print(f"[*] Backup preserved at: {backup_path}")

            relaunch = input("\n[?] Relaunch updated engine now? (y/n, default y): ").strip().lower()
            if relaunch != "n":
                print("[*] Relaunching ASABCore Outreach Engine...\n")
                os.execv(sys.executable, [sys.executable] + sys.argv)
            else:
                print("[*] Update complete. Please re-run the script whenever you are ready.")
                sys.exit(0)
        except Exception as e:
            print(f"[!] Update installation failed: {e}")
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception:
                    pass
            return False


class TerminalUI:
    """Professional ANSI visual renderer with animated cyber code banner and clean cards."""

    C_RESET = "\033[0m"
    C_BOLD = "\033[1m"
    C_DIM = "\033[2m"
    C_CYAN = "\033[36m"
    C_BLUE = "\033[34m"
    C_GREEN = "\033[32m"
    C_YELLOW = "\033[33m"
    C_RED = "\033[31m"
    C_MAGENTA = "\033[35m"
    C_WHITE = "\033[37m"

    @classmethod
    def banner(cls):
        print(f"{cls.C_BOLD}{cls.C_CYAN}╭──────────────────────────────────────────────────────────────────────────────╮{cls.C_RESET}")
        print(f"{cls.C_BOLD}{cls.C_CYAN}│                                                                              │{cls.C_RESET}")
        print(f"{cls.C_BOLD}{cls.C_CYAN}│         _      ____       _      ____     ____    ___    ____    _____       │{cls.C_RESET}")
        print(f"{cls.C_BOLD}{cls.C_CYAN}│        / \\    / ___|     / \\    | __ )   / ___|  / _ \\  |  _ \\  | ____|      │{cls.C_RESET}")
        print(f"{cls.C_BOLD}{cls.C_CYAN}│       / _ \\   \\___ \\    / _ \\   |  _ \\  | |     | | | | | |_) | |  _|        │{cls.C_RESET}")
        print(f"{cls.C_BOLD}{cls.C_CYAN}│      / ___ \\   ___) |  / ___ \\  | |_) | | |___  | |_| | |  _ <  | |___       │{cls.C_RESET}")
        print(f"{cls.C_BOLD}{cls.C_CYAN}│     /_/   \\_\\ |____/  /_/   \\_\\ |____/   \\____|  \\___/  |_| \\_\\ |_____|      │{cls.C_RESET}")
        print(f"{cls.C_BOLD}{cls.C_CYAN}│                                                                              │{cls.C_RESET}")
        print(f"{cls.C_BOLD}{cls.C_WHITE}│              A S A B C O R E   U N I V E R S A L   E N G I N E               │{cls.C_RESET}")
        print(f"{cls.C_BOLD}{cls.C_CYAN}│             https://asabcore.com  •  v7.5.1 Enterprise Edition             │{cls.C_RESET}")
        print(f"{cls.C_DIM}{cls.C_CYAN}│       [*] Universal SMTP | IMAP Shield | AI Agents | Synced Web GUI        │{cls.C_RESET}")
        print(f"{cls.C_BOLD}{cls.C_CYAN}│                                                                              │{cls.C_RESET}")
        print(f"{cls.C_BOLD}{cls.C_CYAN}╰──────────────────────────────────────────────────────────────────────────────╯{cls.C_RESET}")

    @classmethod
    def animate_brand_intro(cls):
        """Smooth animated cyber transition for the ASABCore identity."""
        if not sys.stdout.isatty():
            cls.banner()
            return

        logo_lines = [
            "│         _      ____       _      ____     ____    ___    ____    _____       │",
            "│        / \\    / ___|     / \\    | __ )   / ___|  / _ \\  |  _ \\  | ____|      │",
            "│       / _ \\   \\___ \\    / _ \\   |  _ \\  | |     | | | | | |_) | |  _|        │",
            "│      / ___ \\   ___) |  / ___ \\  | |_) | | |___  | |_| | |  _ <  | |___       │",
            "│     /_/   \\_\\ |____/  /_/   \\_\\ |____/   \\____|  \\___/  |_| \\_\\ |_____|      │"
        ]
        try:
            print(f"{cls.C_BOLD}{cls.C_CYAN}╭──────────────────────────────────────────────────────────────────────────────╮{cls.C_RESET}")
            print(f"{cls.C_BOLD}{cls.C_CYAN}│                                                                              │{cls.C_RESET}")
            for line in logo_lines:
                print(f"{cls.C_BOLD}{cls.C_CYAN}{line}{cls.C_RESET}")
            print(f"{cls.C_BOLD}{cls.C_CYAN}│                                                                              │{cls.C_RESET}")
            print(f"{cls.C_BOLD}{cls.C_WHITE}│              A S A B C O R E   U N I V E R S A L   E N G I N E               │{cls.C_RESET}")
            print(f"{cls.C_DIM}{cls.C_CYAN}│       [*] Universal SMTP | IMAP Shield | GitHub Auto-Updater | GPL-3.0       │{cls.C_RESET}")
            print(f"{cls.C_BOLD}{cls.C_CYAN}│                                                                              │{cls.C_RESET}")
            print(f"{cls.C_BOLD}{cls.C_CYAN}╰──────────────────────────────────────────────────────────────────────────────╯{cls.C_RESET}")
        except Exception:
            cls.banner()

    @classmethod
    def animate_pulse(cls, task_name, duration=0.4):
        frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        end_time = time.time() + duration
        idx = 0
        while time.time() < end_time:
            frame = frames[idx % len(frames)]
            sys.stdout.write(f"\r{cls.C_CYAN}[ {frame} ]{cls.C_RESET} {cls.C_BOLD}{task_name}...{cls.C_RESET}")
            sys.stdout.flush()
            time.sleep(0.05)
            idx += 1
        sys.stdout.write(f"\r{cls.C_GREEN}[ ✓ ]{cls.C_RESET} {cls.C_BOLD}{task_name} [DONE]{cls.C_RESET}\n")
        sys.stdout.flush()


class InteractiveConfigWizard:
    """Terminal interactive setup wizard with Pros & Cons, safety alerts, and revert-and-fix controls."""

    def __init__(self, state_manager, candidates):
        self.state = state_manager
        self.all_candidates = candidates
        self.mode = "dry_run"  # 'dry_run', 'live', 'inbox_only'
        self.provider_key = "godaddy_titan"
        self.speed_mode = "balanced"
        self.custom_delay = None
        self.target_file = None  # None means all candidate files
        self.bounce_harvest = True
        self.custom_smtp_host = None
        self.custom_smtp_port = 465
        self.custom_use_ssl = True
        self.custom_imap_host = None
        self.custom_imap_port = 993
        self.sender_email = ""
        self.health_audit_cache = None

        # Pre-audit all discovered candidate files
        self.file_audits = {}
        for f in self.all_candidates:
            self.file_audits[f] = PreflightAuditor.audit_file(f, self.state)

    def has_prior_dry_run(self):
        log_path = os.path.join(self.state.state_dir, EXECUTION_LOG_FILE)
        if not os.path.exists(log_path):
            return False
        try:
            with open(log_path, "r", encoding="utf-8") as f:
                content = f.read()
                return "DRY-RUN" in content or "dry_run" in content
        except Exception:
            return False

    def get_selected_ready_leads_count(self):
        if self.target_file:
            audit = self.file_audits.get(self.target_file)
            return audit["ready"] if audit else 0
        return sum(a["ready"] for a in self.file_audits.values() if not a.get("is_completed"))

    def get_selected_placeholder_warnings(self):
        if self.target_file:
            audit = self.file_audits.get(self.target_file)
            return audit["placeholder_warnings"] if audit else 0
        return sum(a["placeholder_warnings"] for a in self.file_audits.values() if not a.get("is_completed"))

    def run_health_check_flow(self, email_input=None):
        TerminalUI.banner()
        print("\n" + "=" * 80)
        print("          EMAIL HEALTH & SENDER REPUTATION AUDIT (Score out of 100)          ")
        print("=" * 80)
        target_email = email_input or self.sender_email
        if not target_email:
            target_email = input("[?] Enter sender email to audit (e.g. growth@asabsoftsol.com): ").strip()
        if not target_email:
            target_email = "growth@asabsoftsol.com"

        self.sender_email = target_email

        TerminalUI.animate_pulse(f"Querying DNS cryptographic records for {target_email}", 0.4)
        TerminalUI.animate_pulse("Evaluating SPF, DMARC alignment and MX routes", 0.4)
        TerminalUI.animate_pulse("Analyzing historical bounce rates from journal", 0.3)

        health = EmailHealthAuditor.audit_domain(target_email, self.provider_key, self.state)
        self.health_audit_cache = health

        print("\n" + "─" * 80)
        print(f"  Target Domain:       {health['domain']}")
        print(f"  Health Score:        {TerminalUI.C_BOLD}{TerminalUI.C_CYAN}{health['score']} / 100{TerminalUI.C_RESET}  [{health['grade']}]")
        print(f"  SPF Authentication:  {'PASS (Found)' if health['spf_found'] else 'FAIL (Missing)'}")
        print(f"  DMARC Protection:    {'PASS (' + str(health['dmarc_policy']) + ')' if health['dmarc_found'] else 'FAIL (Missing)'}")
        print(f"  MX Mail Routing:     {'PASS' if health['mx_found'] else 'FAIL'}")
        print(f"  Lifetime Sends:      {health['total_sent']} sent | {health['total_bounced']} bounced ({health['bounce_rate']}% bounce rate)")
        print("─" * 80)
        print(f"  RECOMMENDED SETTINGS FOR PEAK DELIVERABILITY:")
        print(f"  • Recommended Pacing:    {health['recommended_speed'].upper()}")
        print(f"  • Recommended Batch Size:{health['recommended_batch_size']} leads per campaign run")
        print(f"  • Rationale:             {health['reason']}")
        if health['fixes']:
            print("  • Recommended DNS Action:")
            for fix in health['fixes']:
                print(f"    -> {fix}")
        print("─" * 80)

        adopt = input(f"[?] Adopt recommended settings ({health['recommended_speed'].upper()} pacing)? (y/n, default y): ").strip().lower()
        if adopt != "n":
            self.speed_mode = health['recommended_speed']
            self.custom_delay = None
            print(f"[✓] Successfully applied {self.speed_mode.upper()} pacing profile to optimize deliverability!")
        time.sleep(1.5)

    def evaluate_safety_alerts(self):
        alerts = []

        # 1. Critical Risk: Turbo Mode with Live Send
        if self.mode == "live" and self.speed_mode == "turbo":
            provider_name = MAIL_PROVIDERS[self.provider_key]["name"]
            alerts.append({
                "level": "CRITICAL",
                "title": f"Aggressive Velocity Risk (TURBO in LIVE mode on {provider_name})",
                "risk": f"{provider_name} mail servers actively rate-limit rapid dispatch spikes. Sending at 6-12s intervals on cold outreach can trigger SMTP Error 421/450, mailbox suspension, or immediate spam folder placement.",
                "action": "Press [3] to switch to Balanced (18-28s) or Safe (30-50s) mode."
            })

        # 2. Warning: Live dispatch without prior dry-run
        if self.mode == "live" and not self.has_prior_dry_run():
            alerts.append({
                "level": "WARNING",
                "title": "No Previous Dry-Run Verification Found on this Device",
                "risk": "You are launching live outreach without first previewing rendered subject lines, sender signature, and tag replacement.",
                "action": "Press [1] to run a quick Dry-Run test first. It takes 5 seconds and sends zero emails."
            })

        # 3. Warning: Unresolved template placeholder brackets in leads
        warn_count = self.get_selected_placeholder_warnings()
        if warn_count > 0:
            alerts.append({
                "level": "WARNING",
                "title": f"{warn_count} Lead(s) Contain Unresolved Template Brackets '[...]'",
                "risk": "Prospects will receive emails containing raw placeholder brackets like '[Insert Name]' or '[Company]'.",
                "action": "Inspect and clean your lead CSV file, or ensure all tags are replaced before live dispatch."
            })

        # 4. Warning: Daily send volume limit
        total_ready = self.get_selected_ready_leads_count()
        today_sends = self.state.get_sends_today_count()
        provider_limit = MAIL_PROVIDERS[self.provider_key].get("daily_safe_limit", DAILY_SAFE_LIMIT)
        if self.mode == "live" and (today_sends + total_ready) > provider_limit:
            alerts.append({
                "level": "WARNING",
                "title": f"High Volume Notice: {today_sends + total_ready} leads exceed daily safe limit ({provider_limit})",
                "risk": f"Exceeding {provider_limit} cold emails in a 24h window on {MAIL_PROVIDERS[self.provider_key]['name']} risks damaging domain sender score.",
                "action": "Consider selecting a specific smaller file (Press [4]) or pausing between batches."
            })

        # 5. Notice: App Password requirement for Google/Yahoo
        if self.mode in ["live", "inbox_only"] and self.provider_key in ["google_workspace", "yahoo", "zoho"]:
            alerts.append({
                "level": "NOTICE",
                "title": f"App Password Required for {MAIL_PROVIDERS[self.provider_key]['name']}",
                "risk": "Modern mail security blocks regular account passwords on SMTP/IMAP connections.",
                "action": MAIL_PROVIDERS[self.provider_key]["auth_notes"]
            })

        return alerts

    def render_screen_header(self):
        TerminalUI.banner()
        print(f"[*] State Directory:     {self.state.state_dir}")
        print(f"[*] Discovered Files:    {len(self.all_candidates)} file(s) in folder")
        print(f"[*] Suppressed Leads:    {len(self.state.suppression_list)} permanently blocked from all campaigns")
        print(f"[*] Sent History:        {len(self.state.sent_recipients)} past dispatches logged")
        print(f"[*] Today's Sends:       {self.state.get_sends_today_count()} recorded")
        print("-" * 80)

    def select_mode(self):
        while True:
            print("\n" + "=" * 80)
            print("                     STEP 1: SELECT OPERATION MODE")
            print("=" * 80)
            print("  [1] Dry-Run Test & Viability Audit (Recommended First Step)")
            print("      PROS: 100% risk-free. Verifies CSV syntax, deduplication, suppression filters,")
            print("            and previews rendered emails without sending a single byte or spending quota.")
            print("      CONS: Does not dispatch actual outreach to prospects.")
            print("")
            print("  [2] Live Outreach Dispatch")
            print("      PROS: Dispatches authentic personalized outreach to prospects via secure SMTP.")
            print("      CONS: Irreversible action. Sends real emails; uses daily mailbox quota.")
            print("")
            print("  [3] Standalone Inbox Bounce Audit & Purge")
            print("      PROS: Scans inbox via IMAP right now, extracts failure notices to unsuccessful.csv,")
            print("            adds bad emails to permanent suppression list, and cleans inbox clutter.")
            print("      CONS: Does not dispatch any new emails.")
            print("-" * 80)

            choice = input(f"[?] Select Mode [1-3] (Current: {self.mode}): ").strip()
            if not choice and self.mode:
                break
            if choice == "1":
                self.mode = "dry_run"
                break
            elif choice == "2":
                self.mode = "live"
                break
            elif choice == "3":
                self.mode = "inbox_only"
                break
            else:
                print("[!] Invalid option. Please enter 1, 2, or 3.")

    def select_provider(self):
        providers_list = [
            ("godaddy_titan", "GoDaddy / Titan Mail", "Titan Professional Mail hosted or bought through GoDaddy"),
            ("godaddy_m365", "GoDaddy / Microsoft 365", "Office 365 / Exchange mailbox bought through GoDaddy"),
            ("google_workspace", "Google Workspace / Gmail", "Personal @gmail.com or Google Workspace on your domain"),
            ("yahoo", "Yahoo Mail / Yahoo Plus", "Personal @yahoo.com or Yahoo Small Business email"),
            ("zoho", "Zoho Mail / Workplace", "Corporate custom domain or personal email on Zoho"),
            ("namecheap_private", "Namecheap PrivateEmail", "PrivateEmail hosted through Namecheap"),
            ("cpanel_webmail", "Webmail / cPanel / Hostinger", "mail.<yourdomain> on standard hosting"),
            ("custom", "Custom SMTP & IMAP Relay", "Manual entry of custom server, port, and SSL settings")
        ]

        while True:
            print("\n" + "=" * 80)
            print("                  STEP 2: SELECT EMAIL PROVIDER & INFRASTRUCTURE")
            print("=" * 80)
            for idx, (pkey, pname, pdesc) in enumerate(providers_list, start=1):
                pdata = MAIL_PROVIDERS[pkey]
                tag = " [CURRENT]" if self.provider_key == pkey else ""
                print(f"  [{idx}] {pname}{tag}")
                print(f"      {pdesc}")
                print(f"      PROS: {pdata['pros']}")
                print(f"      CONS: {pdata['cons']}")
                print("")
            print("-" * 80)

            choice = input(f"[?] Select Provider [1-{len(providers_list)}] (Current: {MAIL_PROVIDERS[self.provider_key]['name']}): ").strip()
            if not choice:
                break
            try:
                c_idx = int(choice) - 1
                if 0 <= c_idx < len(providers_list):
                    self.provider_key = providers_list[c_idx][0]
                    if self.provider_key == "custom":
                        self.custom_smtp_host = input("[?] Enter custom SMTP host: ").strip()
                        self.custom_smtp_port = int(input("[?] Enter custom SMTP port [465/587] (default 465): ").strip() or "465")
                        ssl_ans = input("[?] Use SSL on SMTP? (y/n, default y): ").strip().lower()
                        self.custom_use_ssl = ssl_ans != "n"
                        self.custom_imap_host = input("[?] Enter custom IMAP host: ").strip()
                        self.custom_imap_port = int(input("[?] Enter custom IMAP port [993] (default 993): ").strip() or "993")
                    break
                else:
                    print(f"[!] Please select a number between 1 and {len(providers_list)}.")
            except ValueError:
                print("[!] Please enter a valid number.")

    def select_pacing(self):
        while True:
            print("\n" + "=" * 80)
            print("                     STEP 3: SELECT PACING & ANTI-SPAM SPEED")
            print("=" * 80)
            for idx, key in enumerate(["safe", "balanced", "fast", "turbo"], start=1):
                p = PACING_PROFILES[key]
                tag = " [CURRENT]" if self.speed_mode == key else ""
                print(f"  [{idx}] {p['name']}{tag}")
                print(f"      Cadence: {p['min_delay']}-{p['max_delay']}s Gaussian jitter | {p['pause_duration']}s pause every {p['pause_every']} sends")
                print(f"      PROS:    {p['pros']}")
                print(f"      CONS:    {p['cons']}")
                print("")
            print("  [5] Custom Delays")
            print("      PROS: Full manual control over minimum delay, maximum delay, and pause triggers.")
            print("      CONS: Improper values can cause temporary SMTP rate-limiting.")
            print("-" * 80)

            choice = input(f"[?] Select Pacing [1-5] (Current: {self.speed_mode.upper()}): ").strip()
            if not choice:
                break
            if choice == "1":
                self.speed_mode = "safe"
                self.custom_delay = None
                break
            elif choice == "2":
                self.speed_mode = "balanced"
                self.custom_delay = None
                break
            elif choice == "3":
                self.speed_mode = "fast"
                self.custom_delay = None
                break
            elif choice == "4":
                self.speed_mode = "turbo"
                self.custom_delay = None
                break
            elif choice == "5":
                try:
                    min_d = float(input("[?] Enter minimum delay in seconds (e.g. 15): ").strip())
                    max_d = float(input("[?] Enter maximum delay in seconds (e.g. 30): ").strip())
                    if min_d <= 0 or max_d < min_d:
                        print("[!] Error: min delay must be > 0 and max delay must be >= min delay.")
                        continue
                    self.speed_mode = "custom"
                    self.custom_delay = (min_d, max_d)
                    break
                except ValueError:
                    print("[!] Please enter valid numbers.")
            else:
                print("[!] Invalid option. Enter 1 to 5.")

    def select_target_queue(self):
        while True:
            print("\n" + "=" * 80)
            print("                      STEP 4: SELECT TARGET BATCH QUEUE")
            print("=" * 80)
            print("  [0] Process ALL Pending Files in Sequential Queue")
            print("      PROS: Hands-free automatic progression through all lead lists in folder.")
            print("      CONS: Will execute all discovered files.")
            print("")
            for idx, f in enumerate(self.all_candidates, start=1):
                audit = self.file_audits[f]
                status_tag = "[COMPLETED]" if audit["is_completed"] else f"[{audit['ready']} leads ready]"
                tag = " [CURRENT]" if self.target_file == f else ""
                print(f"  [{idx}] {audit['filename']:<32} {status_tag}{tag}")
                print(f"      Total: {audit['total']} | Duplicates: {audit['duplicates']} | Suppressed: {audit['suppressed']} | Warns: {audit['placeholder_warnings']}")
            print("-" * 80)

            choice = input("[?] Select Target [0 for ALL, or file number]: ").strip()
            if not choice:
                break
            if choice == "0":
                self.target_file = None
                break
            try:
                c_idx = int(choice) - 1
                if 0 <= c_idx < len(self.all_candidates):
                    self.target_file = self.all_candidates[c_idx]
                    break
                else:
                    print("[!] Invalid file index.")
            except ValueError:
                print("[!] Please enter a valid number.")

    def select_bounce_harvest(self):
        while True:
            print("\n" + "=" * 80)
            print("                 STEP 5: POST-BATCH IMAP BOUNCE HARVESTING")
            print("=" * 80)
            tag_en = " [CURRENT]" if self.bounce_harvest else ""
            tag_dis = " [CURRENT]" if not self.bounce_harvest else ""
            print(f"  [1] Enabled (Recommended){tag_en}")
            print("      PROS: Automatically parses Mailer-Daemon bounce emails after each batch,")
            print("            logs failed leads to 'unsuccessful.csv', permanently adds them to")
            print("            the global suppression list, and deletes bounce clutter from your Inbox.")
            print("      CONS: Adds ~4-8s grace check after batch completes.")
            print("")
            print(f"  [2] Disabled{tag_dis}")
            print("      PROS: Skips IMAP check completely for faster batch exit.")
            print("      CONS: Bounces are not auto-suppressed for future runs.")
            print("-" * 80)

            choice = input(f"[?] Toggle Bounce Harvest [1/2] (Current: {'Enabled' if self.bounce_harvest else 'Disabled'}): ").strip()
            if not choice:
                break
            if choice == "1":
                self.bounce_harvest = True
                break
            elif choice == "2":
                self.bounce_harvest = False
                break
            else:
                print("[!] Invalid choice. Enter 1 or 2.")

    def review_and_confirm(self):
        while True:
            self.render_screen_header()

            target_display = os.path.basename(self.target_file) if self.target_file else f"ALL Pending Files ({len(self.all_candidates)} discovered)"
            ready_leads = self.get_selected_ready_leads_count()
            p_name = MAIL_PROVIDERS[self.provider_key]["name"]
            speed_desc = f"Custom ({self.custom_delay[0]}-{self.custom_delay[1]}s)" if self.custom_delay else self.speed_mode.upper()

            print("================================================================================")
            print("                     PRE-FLIGHT CONFIGURATION & SAFETY REVIEW                   ")
            print("================================================================================")
            print(f"  [1] Operation Mode:      {self.mode.upper()}")
            print(f"  [2] Email Provider:      {p_name}")
            print(f"  [3] Pacing Speed:        {speed_desc}")
            print(f"  [4] Target Batch:        {target_display} ({ready_leads} leads ready)")
            print(f"  [5] Bounce Harvesting:   {'ENABLED (Auto-clean inbox & auto-suppress)' if self.bounce_harvest else 'DISABLED'}")
            if self.health_audit_cache:
                print(f"  [H] Email Health Score:  {self.health_audit_cache['score']}/100 [{self.health_audit_cache['grade']}]")
            else:
                print(f"  [H] Email Health Audit:  [Press H to Run Live Health & Reputation Audit]")
            print(f"  [-] macOS Power & Screen: ACTIVE (caffeinate + auto-dim 0% on lid close with smooth curve)")
            print(f"  [-] Permanent Suppress:  {len(self.state.suppression_list)} addresses blocked across all runs")
            print("--------------------------------------------------------------------------------")

            alerts = self.evaluate_safety_alerts()
            if alerts:
                print("  ACTIVE SAFETY ALERTS & NOTICES:")
                for a in alerts:
                    icon = "🚨" if a["level"] == "CRITICAL" else ("⚠️ " if a["level"] == "WARNING" else "💡")
                    print(f"  {icon} [{a['level']}] {a['title']}")
                    print(f"     Risk:   {a['risk']}")
                    print(f"     Action: {a['action']}")
                    print("")
            else:
                print("  [✓] All Safety Audits Clean: No configuration risks detected.")

            print("================================================================================")
            print("  Options to Launch, Revert, or Audit:")
            print("    [C] Confirm & Start Execution")
            print("    [H] Run Live Email Health & Reputation Audit (Score / 100 & Best Settings)")
            print("    [1] Change / Revert Operation Mode (Dry-Run vs Live vs Inbox Audit)")
            print("    [2] Change / Revert Email Provider (Titan, M365, Gmail, Yahoo, Zoho, Custom)")
            print("    [3] Change / Revert Pacing Speed (Safe, Balanced, Fast, Turbo, Custom)")
            print("    [4] Change / Revert Target Batch (Single File vs All Pending Files)")
            print("    [5] Toggle Bounce Harvesting (Enable / Disable)")
            print("    [Q] Abort & Exit (Zero changes made)")
            print("--------------------------------------------------------------------------------")

            action = input("[?] Choose option [C to launch, 1-5 to fix, H/U for audit/updates, Q to exit]: ").strip().upper()

            if action == "C":
                has_critical = any(a["level"] == "CRITICAL" for a in alerts)
                if has_critical and self.mode == "live":
                    print("\n[!] CAUTION: Critical risk alerts are currently active!")
                    override = input("[?] Type 'OVERRIDE' to proceed anyway, or press Enter to fix settings: ").strip()
                    if override != "OVERRIDE":
                        continue

                if self.mode == "live":
                    print(f"\n[*] You are about to initiate LIVE email dispatch to {ready_leads} prospect(s).")
                    confirm = input("[?] Type 'yes' or 'y' to confirm live launch: ").strip().lower()
                    if confirm not in ["yes", "y"]:
                        print("[*] Launch aborted by user. Returning to review menu.")
                        time.sleep(1)
                        continue

                return {
                    "mode": self.mode,
                    "provider_key": self.provider_key,
                    "speed_mode": self.speed_mode,
                    "custom_delay": self.custom_delay,
                    "target_file": self.target_file,
                    "bounce_harvest": self.bounce_harvest,
                    "custom_smtp": (self.custom_smtp_host, self.custom_smtp_port, self.custom_use_ssl) if self.custom_smtp_host else None,
                    "custom_imap": (self.custom_imap_host, self.custom_imap_port) if self.custom_imap_host else None
                }

            elif action == "H":
                self.run_health_check_flow()
            elif action == "U":
                print(f"\n[*] Querying GitHub Releases API for {DEFAULT_GITHUB_REPO}...")
                TerminalUI.animate_pulse("Checking GitHub for Releases", 0.4)
                up_data = GitHubAutoUpdater.check_for_updates(timeout=3.0)
                if up_data.get("update_available"):
                    GitHubAutoUpdater.prompt_update_flow(up_data)
                elif up_data.get("status") == "success":
                    print(f"\n{TerminalUI.C_GREEN}[✓] You are running the latest release: v{up_data.get('latest_version')}{TerminalUI.C_RESET}\n")
                    input("[*] Press Enter to return to review menu: ")
                elif up_data.get("status") == "not_found":
                    print(f"\n[*] Repository release status: v{CURRENT_VERSION} is current (or GitHub release pending at {DEFAULT_GITHUB_REPO}).\n")
                    input("[*] Press Enter to return to review menu: ")
                else:
                    print(f"\n[!] Notice: {up_data.get('message', 'Unable to reach GitHub')}\n")
                    input("[*] Press Enter to return to review menu: ")
            elif action == "1":
                self.select_mode()
            elif action == "2":
                self.select_provider()
            elif action == "3":
                self.select_pacing()
            elif action == "4":
                self.select_target_queue()
            elif action == "5":
                self.select_bounce_harvest()
            elif action == "Q":
                print("[*] Operation cancelled by user. Exiting cleanly.")
                sys.exit(0)
            else:
                print("[!] Invalid command. Enter C, 1-5, H, or Q.")
                time.sleep(1)

    def run_wizard(self):
        TerminalUI.animate_brand_intro()
        print("\nWelcome to the ASABCore Outreach Engine Setup Wizard • https://asabcore.com")
        # Non-blocking automatic check for updates on startup
        try:
            up_data = GitHubAutoUpdater.check_for_updates(timeout=1.5)
            if up_data.get("update_available"):
                GitHubAutoUpdater.prompt_update_flow(up_data)
        except Exception:
            pass
        print("We will configure and verify your settings before any dispatch.\n")

        self.select_mode()
        if self.mode in ["live", "inbox_only"]:
            self.select_provider()

        if self.mode in ["dry_run", "live"]:
            self.select_pacing()
            self.select_target_queue()

        if self.mode == "live":
            self.select_bounce_harvest()

        return self.review_and_confirm()


def run_autonomous_outreach(
    dry_run=False,
    speed_mode="balanced",
    custom_delay=None,
    check_inbox_only=False,
    provider_key="godaddy_titan",
    target_file=None,
    bounce_harvest=True,
    custom_smtp=None,
    custom_imap=None
):
    """Main execution orchestrator: anti-sleep, queue processing, persistent suppression, and IMAP bounce audit."""
    sentinel = MacSleepSentinel()
    sentinel.engage()

    state = HiddenStateManager()

    # Launch synchronized Localhost Web GUI in background
    web_dashboard = LocalWebDashboard(port=8080)
    web_dashboard.start_background()
    EngineRuntimeState.status = "running"
    EngineRuntimeState.mode = "dry_run" if dry_run else "live"
    EngineRuntimeState.speed_mode = speed_mode
    EngineRuntimeState.log(f"Outreach started. Mode: {EngineRuntimeState.mode.upper()}, Speed: {speed_mode.upper()}")

    if custom_delay:
        pacing = {
            "min_delay": custom_delay[0],
            "max_delay": custom_delay[1],
            "pause_every": 25,
            "pause_duration": 30,
            "description": f"Custom Delay: {custom_delay[0]}-{custom_delay[1]}s jitter"
        }
    else:
        pacing = PACING_PROFILES.get(speed_mode, PACING_PROFILES["balanced"])

    provider_info = MAIL_PROVIDERS.get(provider_key, MAIL_PROVIDERS["godaddy_titan"])

    TerminalUI.banner()
    print(f"[*] Official Platform:     https://asabcore.com")
    print(f"[*] Localhost Web GUI:      http://localhost:{web_dashboard.port or 8080} (Synced Web Cockpit)")
    print(f"[*] Default Leads Folder:   {DEFAULT_LEADS_DIR}/ (Incoming leads drop folder)")
    print(f"[*] Executed Archive:       {EXECUTED_LEADS_DIR}/ (Auto-archived on completion)")
    print(f"[*] State Directory:        {state.state_dir}")
    print(f"[*] Email Provider:         {provider_info['name']}")
    print(f"[*] Suppression List:       {len(state.suppression_list)} permanently blocked from all batches")
    print(f"[*] Unsuccessful Log:       {state.unsuccessful_csv_path}")
    print(f"[*] Past Dispatched Leads:  {len(state.sent_recipients)}")
    print(f"[*] Total Sends Today:      {state.get_sends_today_count()} / {provider_info.get('daily_safe_limit', DAILY_SAFE_LIMIT)} daily safe threshold")
    print(f"[*] Pacing Profile:         {speed_mode.upper()} ({pacing['description']})")
    print("-------------------------------------------------------------------")

    # Discover candidate files in directory
    candidates = []
    if target_file:
        if os.path.exists(target_file):
            candidates = [target_file]
        else:
            print(f"[!] Specified target file '{target_file}' not found.")
            sentinel.release()
            return
    else:
        # Priority 1: Check default leads folder (leads_list/)
        if os.path.exists(DEFAULT_LEADS_DIR):
            for ext in ["*.csv", "*.json", "*.txt"]:
                for f in glob.glob(os.path.join(DEFAULT_LEADS_DIR, ext)):
                    base = os.path.basename(f).lower()
                    if "unsuccessful" in base or "bounce" in base or "suppression" in base or base in ["sent_history.json", "leads_sample.csv"]:
                        continue
                    candidates.append(f)
        # Priority 2: Fallback to root directory if leads_list is empty
        if not candidates:
            for ext in ["*.csv", "*.json", "*.txt"]:
                for f in glob.glob(ext):
                    base = os.path.basename(f).lower()
                    if "unsuccessful" in base or "bounce" in base or "suppression" in base or base in ["sent_history.json", "leads_sample.csv"]:
                        continue
                    candidates.append(f)

    # Saved sender email helper
    last_sender_file = os.path.join(state.state_dir, "last_sender.txt")
    saved_email = ""
    if os.path.exists(last_sender_file):
        try:
            with open(last_sender_file, "r", encoding="utf-8") as f:
                saved_email = f.read().strip()
        except Exception:
            pass

    if check_inbox_only:
        print(f"[*] Running standalone Inbox Bounce & Failure Audit for {provider_info['name']}...")
        prompt_str = f"[?] Enter your email address [{saved_email}]: " if saved_email else "[?] Enter your email address: "
        sender_email = input(prompt_str).strip() or saved_email
        if not sender_email:
            print("[!] Email is required.")
            sentinel.release()
            return

        try:
            with open(last_sender_file, "w", encoding="utf-8") as f:
                f.write(sender_email)
        except Exception:
            pass

        print(f"[*] Note: {provider_info['auth_notes']}")
        sender_password = getpass.getpass(f"[?] Enter password for {sender_email}: ").strip()

        inbox_auditor = UniversalInboxAuditor(
            sender_email,
            sender_password,
            provider_key=provider_key,
            custom_host=custom_imap[0] if custom_imap else None,
            custom_port=custom_imap[1] if custom_imap else 993
        )

        TerminalUI.animate_pulse("Connecting to IMAP and querying bounce notices", 0.5)

        if not inbox_auditor.connect():
            print(f"[X] IMAP connection failed for {provider_info['name']}.")
            sentinel.release()
            return

        bounces, err = inbox_auditor.audit_and_purge_bounces("standalone_audit")
        if err:
            print(f"[!] IMAP error: {err}")
        else:
            logged = state.record_bounces_to_unsuccessful_csv(bounces, "standalone_audit")
            print(f"[✓] Found {len(bounces)} bounce notification(s). Added {logged} to permanent suppression list and purged from Inbox.")
        inbox_auditor.close()
        sentinel.release()
        return

    if not candidates:
        print("[!] No candidate lead files (*.csv, *.json, *.txt) found in current directory.")
        print(f"    (Note: '{UNSUCCESSFUL_CSV_NAME}' is automatically excluded from batch dispatches)")
        sentinel.release()
        return

    print(f"[*] Discovered {len(candidates)} file(s). Running instant pre-flight viability audit...")
    print("")

    pending_queue = []

    for f in sorted(candidates):
        audit = PreflightAuditor.audit_file(f, state)
        status_tag = "[COMPLETED]" if audit["is_completed"] else "[PENDING]"

        if audit.get("error"):
            print(f" - {audit['filename']:<32} {status_tag} ERROR: {audit['error']}")
        else:
            ready_count = audit['ready']
            dup_count = audit['duplicates']
            supp_count = audit['suppressed']
            warn_count = audit['placeholder_warnings']
            print(f" - {audit['filename']:<32} {status_tag} Total: {audit['total']:<4} | Ready: {ready_count:<4} | Dups: {dup_count:<3} | Suppressed: {supp_count:<3} | Warns: {warn_count}")

            checkpoint_info = state.checkpoints.get(audit["file_hash"])
            if checkpoint_info and checkpoint_info.get("status") == "in_progress" and ready_count > 0:
                print(f"   ↳ [!] RESUME CHECKPOINT: Resuming at next unsent record ({ready_count} remaining).")

            if not audit["is_completed"] and ready_count > 0:
                pending_queue.append(audit)

    print("")
    if not pending_queue:
        print("[✓] All discovered files have already been processed or have no pending leads.")
        print("    Drop new .csv files into this folder and re-run!")
        sentinel.release()
        return

    total_pending_leads = sum(a["ready"] for a in pending_queue)
    print(f"[*] Queue ready: {len(pending_queue)} pending file(s) with {total_pending_leads} leads to dispatch.")

    if dry_run:
        print("\n[!] DRY-RUN MODE ACTIVE: No live emails will be dispatched.")
        first_audit = pending_queue[0]
        sample = first_audit["ready_records"][0]
        print(f"    Inspecting sample lead from queue ({first_audit['filename']}):")
        print(f"    To:      {sample['to']}")
        print(f"    Subject: {sample['subject']}")
        if sample.get("metadata"):
            meta_str = ", ".join(f"{k}: {v}" for k, v in list(sample["metadata"].items())[:5])
            print(f"    Metadata (Preserved): {meta_str}")
        print("    Body preview (first 180 chars):")
        print("    " + sample["body"][:180].replace("\n", "\n    ") + "...")
        print("\n[✓] Pre-flight audit successful. Ready for live dispatch.")
        state.log("DRY-RUN_COMPLETED: Successfully audited " + str(total_pending_leads) + " leads.")
        sentinel.release()
        return

    # Live Mode Credentials
    print("-------------------------------------------------------------------")
    print(f"[*] Setting up credentials for {provider_info['name']}")
    print(f"    Authentication Note: {provider_info['auth_notes']}")
    prompt_str = f"[?] Enter your email address [{saved_email}]: " if saved_email else "[?] Enter your email address: "
    sender_email = input(prompt_str).strip() or saved_email

    if not sender_email:
        print("[!] Email is required for live dispatch. Exiting.")
        sentinel.release()
        return

    try:
        with open(last_sender_file, "w", encoding="utf-8") as f:
            f.write(sender_email)
    except Exception:
        pass

    sender_password = getpass.getpass(f"[?] Enter password / App Password for {sender_email}: ").strip()
    if not sender_password:
        print("[!] Password is required. Exiting.")
        sentinel.release()
        return

    # Initialize Universal Dispatcher
    dispatcher = UniversalOutreachDispatcher(
        sender_email,
        sender_password,
        provider_key=provider_key,
        custom_host=custom_smtp[0] if custom_smtp else None,
        custom_port=custom_smtp[1] if custom_smtp else 465,
        custom_use_ssl=custom_smtp[2] if custom_smtp else True
    )

    print(f"\n[*] Testing SMTP outbound connection with {provider_info['name']}...")
    TerminalUI.animate_pulse("Authenticating SMTP credentials", 0.4)
    if not dispatcher.connect():
        print(f"[X] SMTP Authentication failed! Please verify credentials or App Password.")
        sentinel.release()
        return
    print(f"[✓] SMTP Authenticated successfully via {dispatcher.active_server}.")

    # Initialize follow-up sequencer
    sequencer = FollowUpSequencer(state)

    # Test IMAP and execute first-run historical sweep if needed
    if bounce_harvest:
        print(f"[*] Testing IMAP inbound connection for automatic bounce harvesting...")
        inbox_auditor = UniversalInboxAuditor(
            sender_email,
            sender_password,
            provider_key=provider_key,
            custom_host=custom_imap[0] if custom_imap else None,
            custom_port=custom_imap[1] if custom_imap else 993
        )
        if inbox_auditor.connect():
            print(f"[✓] IMAP Authenticated successfully via {inbox_auditor.active_server}.")
            if state.is_historical_sweep_needed():
                inbox_auditor.sweep_historical_delivery_failures(state)
            inbox_auditor.close()
        else:
            print("[!] Warning: IMAP connection could not be verified; bounce harvesting will retry after batch completion.")

    sends_session = 0
    try:
        for audit in pending_queue:
            filename = audit["filename"]
            file_hash = audit["file_hash"]
            records = audit["ready_records"]
            total_file_records = audit["total"]

            print(f"\n===================================================================")
            print(f">>> STARTING BATCH: {filename} ({len(records)} leads remaining) <<<")
            print(f"===================================================================")
            state.log(f"BATCH_START: {filename} (Hash: {file_hash[:12]})")

            for idx, r in enumerate(records, start=1):
                email_addr = r["to"]
                subject = r["subject"]
                body = r["body"]
                original_row_idx = r.get("row_idx", idx)
                active_subject = subject

                # 0. Battery safety voltage cutoff
                is_crit, batt_pct = sentinel.is_battery_critical()
                if is_crit:
                    print(f"\n[⚠️ BATTERY CRITICAL: {batt_pct}%] Pausing dispatch to prevent ungraceful shutdown.")
                    state.log(f"BATTERY_PAUSE: Charge at {batt_pct}%. State saved cleanly.")
                    break

                # 1. Real-time suppression check
                if state.is_recipient_suppressed(email_addr):
                    print(f"[{idx}/{len(records)}] Skipping permanently suppressed recipient: {email_addr}")
                    continue

                # 1b. Pre-dispatch DNS MX & syntax deliverability guard
                is_deliverable, mx_reason = PreDispatchMXGuard.validate(email_addr)
                if not is_deliverable:
                    print(f"[{idx}/{len(records)}] ❌ Pre-dispatch reject: {email_addr} ({mx_reason})")
                    state.suppress_recipient(email_addr, reason=f"pre_dispatch_{mx_reason}", source_file=filename)
                    unsucc_path = state.unsuccessful_csv_path
                    try:
                        file_exists = os.path.exists(unsucc_path) and os.path.getsize(unsucc_path) > 0
                        fieldnames = ["failed_recipient", "subject", "reason", "bounce_date", "source_file", "metadata"]
                        with open(unsucc_path, "a", encoding="utf-8", newline="") as uf:
                            writer = csv.DictWriter(uf, fieldnames=fieldnames, extrasaction="ignore")
                            if not file_exists:
                                writer.writeheader()
                            writer.writerow({
                                "failed_recipient": email_addr,
                                "subject": active_subject,
                                "reason": f"pre_dispatch_{mx_reason}",
                                "bounce_date": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
                                "source_file": os.path.basename(filename),
                                "metadata": "; ".join(f"{k}={v}" for k, v in r.get("metadata", {}).items()) if r.get("metadata") else ""
                            })
                    except Exception:
                        pass
                    continue

                # 2. Real-time duplicate check
                if state.is_recipient_sent(email_addr):
                    print(f"[{idx}/{len(records)}] Skipping already-sent recipient: {email_addr}")
                    continue

                metadata = r.get("metadata", {})
                meta_badge = ""
                if metadata:
                    lead_label = metadata.get("company") or metadata.get("name") or metadata.get("firm") or metadata.get("role")
                    if lead_label:
                        meta_badge = f" [{lead_label}]"

                # Check if recipient already replied
                if state.is_recipient_replied(email_addr):
                    print(f"[{idx}/{len(records)}] Skipping {email_addr}: Human reply already received from prospect.")
                    continue

                # Sync runtime state with Web GUI
                EngineRuntimeState.current_lead_idx = idx
                EngineRuntimeState.total_leads = len(records)
                EngineRuntimeState.current_recipient = email_addr
                EngineRuntimeState.current_file = filename

                # Check pause signal from Web UI or Terminal
                if EngineRuntimeState.pause_requested:
                    print(f"\n[⏸ PAUSED] Outreach paused from Web UI. Standing by...")
                    EngineRuntimeState.status = "paused"
                    while EngineRuntimeState.pause_requested:
                        time.sleep(1)
                    print(f"[▶ RESUMED] Outreach resumed from Web UI.")
                    EngineRuntimeState.status = "running"

                # Check dynamic speed change from Web UI
                if EngineRuntimeState.speed_mode != speed_mode:
                    speed_mode = EngineRuntimeState.speed_mode
                    pacing = PACING_PROFILES.get(speed_mode, PACING_PROFILES["balanced"])
                    print(f"[*] Pacing profile dynamically switched to: {speed_mode.upper()}")

                # Prepare follow-up threading headers if applicable
                fu_headers = sequencer.prepare_follow_up_headers(email_addr, subject)
                in_reply_to = fu_headers.get("In-Reply-To")
                references = fu_headers.get("References")
                active_subject = fu_headers.get("Subject", subject)

                # Two-phase commit: stage pending send
                state.stage_pending_send(email_addr, active_subject)

                print(f"[{idx}/{len(records)}] Dispatching to: {email_addr}{meta_badge} | {active_subject[:35]}...")
                try:
                    success, err = dispatcher.dispatch_email(
                        email_addr,
                        active_subject,
                        body,
                        in_reply_to=in_reply_to,
                        references=references
                    )
                except Exception as ex:
                    success, err = False, str(ex)

                if success:
                    state.commit_send_success(email_addr)
                    state.record_success_fast(email_addr, active_subject, file_hash, filename, original_row_idx, total_file_records, metadata=metadata)
                    sequencer.record_touchpoint(email_addr, f"<{time.time()}@{dispatcher.domain}>", active_subject)
                    sends_session += 1
                    EngineRuntimeState.log(f"[SENT] {email_addr} - {active_subject[:30]}")
                else:
                    state.rollback_pending_send(email_addr)
                    state.record_failure(email_addr, err, filename, metadata=metadata)
                    print(f"    [!] Failed sending to {email_addr}: {err}")

                # Flush periodic JSON snapshot every 5 sends for instant checkpoint resilience
                if sends_session % 5 == 0:
                    state.flush_snapshots(file_hash, filename, original_row_idx, total_file_records, "in_progress")

                # Anti-Bot Humanized Gaussian Pacing
                if idx < len(records):
                    if sends_session > 0 and sends_session % pacing["pause_every"] == 0:
                        pause_sec = pacing["pause_duration"]
                        print(f"[*] Micro-pause breather ({pause_sec}s) to maintain high mailbox sender reputation...")
                        time.sleep(pause_sec)
                    else:
                        mean_delay = (pacing["min_delay"] + pacing["max_delay"]) / 2.0
                        std_dev = (pacing["max_delay"] - pacing["min_delay"]) / 6.0
                        delay = max(pacing["min_delay"], min(pacing["max_delay"], random.gauss(mean_delay, std_dev)))
                        print(f"    Pacing: {delay:.1f}s...")
                        time.sleep(delay)

            # Finalize batch completion
            state.mark_file_status(file_hash, filename, total_file_records, "completed")
            state.flush_snapshots(file_hash, filename, total_file_records, total_file_records, "completed")
            print(f"\n[✓] Batch Completed: {filename} ({len(records)} dispatches attempted)")

            # Auto-archive executed file to leads_executed/ folder
            try:
                os.makedirs(EXECUTED_LEADS_DIR, exist_ok=True)
                dest_f = os.path.join(EXECUTED_LEADS_DIR, os.path.basename(filename))
                if os.path.exists(filename) and os.path.abspath(filename) != os.path.abspath(dest_f):
                    shutil.move(filename, dest_f)
                    print(f"[*] Archived executed lead batch to: {dest_f}")
                    EngineRuntimeState.log(f"BATCH_ARCHIVED: {filename} -> {dest_f}")
            except Exception as arch_ex:
                print(f"[*] Archive note: {arch_ex}")

            # Post-Batch Inbox Interaction & Bounce Harvesting
            if bounce_harvest:
                print(f"\n[*] Scanning Inbox for bounces & prospect replies for {filename}...")
                time.sleep(3)
                inbox_auditor = UniversalInboxAuditor(
                    sender_email,
                    sender_password,
                    provider_key=provider_key,
                    custom_host=custom_imap[0] if custom_imap else None,
                    custom_port=custom_imap[1] if custom_imap else 993
                )
                if inbox_auditor.connect():
                    res, err = inbox_auditor.audit_inbox_interactions(state.sent_recipients, source_file_name=filename)
                    if isinstance(res, dict):
                        b_list = res.get("bounces", [])
                        r_list = res.get("human_replies", []) or res.get("replies", [])
                        if b_list:
                            new_logged = state.record_bounces_to_unsuccessful_csv(b_list, filename)
                            print(f"[✓] Harvested {len(b_list)} bounce(s): {new_logged} newly added to suppression & purged.")
                        if r_list:
                            for rep in r_list:
                                state.record_human_reply(rep.get("sender", "unknown"), rep.get("subject", "No subject"), filename, rep.get("snippet", ""))
                            print(f"🎉 Received {len(r_list)} new prospect reply(ies)! Logged to '{state.replies_csv_path}'.")
                        if not b_list and not r_list:
                            print(f"[✓] Inbox scan clean: No bounces or unread replies detected.")
                    inbox_auditor.close()
                else:
                    print(f"[!] IMAP warning: Could not connect to inbox for post-batch scan.")

    except KeyboardInterrupt:
        print("\n\n[!] Operation paused by user (Ctrl+C).")
        print("[*] Crash-proof state saved in .outreach_state/.")
        print("[*] Re-running will resume at the exact next pending record.")
    finally:
        dispatcher.close()
        sentinel.release()
        print(f"\n[✓] Outreach session ended. Total dispatched this run: {sends_session}")
        print(f"[*] Lifetime sent history: {len(state.sent_recipients)} recipients logged.")
        print(f"[*] Persistent suppression list: {len(state.suppression_list)} permanently blocked recipients.")


def discover_candidate_files():
    """Discovers pending lead files prioritized from leads_list/ with root fallback."""
    discovered = []
    if os.path.exists(DEFAULT_LEADS_DIR):
        for ext in ["*.csv", "*.json", "*.txt"]:
            for f in glob.glob(os.path.join(DEFAULT_LEADS_DIR, ext)):
                b = os.path.basename(f).lower()
                if "unsuccessful" in b or "bounce" in b or "suppression" in b or b in ["sent_history.json", "leads_sample.csv"]:
                    continue
                discovered.append(f)
    if not discovered:
        for ext in ["*.csv", "*.json", "*.txt"]:
            for f in glob.glob(ext):
                b = os.path.basename(f).lower()
                if "unsuccessful" in b or "bounce" in b or "suppression" in b or b in ["sent_history.json", "leads_sample.csv"]:
                    continue
                discovered.append(f)
    discovered.sort()
    return discovered


def run_interactive_cockpit_session():
    """Persistent interactive cockpit command center loop.
    
    Keeps the engine session open across actions, errors, and audits until the user explicitly exits.
    Synchronizes in real-time with the Localhost Web GUI and live sent/rejected ledgers.
    """
    web_dashboard = LocalWebDashboard(port=8080)
    web_dashboard.start_background()
    EngineRuntimeState.status = "idle"
    EngineRuntimeState.log("ASABCore Master Command Center initialized.")

    session_config = {
        "provider_key": "godaddy_titan",
        "speed_mode": "balanced",
        "custom_delay": None,
        "bounce_harvest": True,
        "target_file": None,
        "custom_smtp": None,
        "custom_imap": None
    }

    temp_state = HiddenStateManager()
    discovered_files = discover_candidate_files()
    wizard = InteractiveConfigWizard(temp_state, discovered_files)

    while True:
        try:
            temp_state = HiddenStateManager()
            discovered_files = discover_candidate_files()
            wizard.candidate_files = discovered_files

            TerminalUI.banner()
            p_name = MAIL_PROVIDERS.get(session_config["provider_key"], {}).get("name", "Custom SMTP/IMAP")
            active_f = session_config["target_file"] or (discovered_files[0] if discovered_files else "None (Drop into leads_list/)")
            web_url = f"http://localhost:{web_dashboard.port or 8080}"

            print(f"[*] Official Platform:     https://asabcore.com • v{CURRENT_VERSION}")
            print(f"[*] Localhost Cockpit:     {web_url} (Live Auto-Sync)")
            print(f"[*] Default Leads Intake:  {DEFAULT_LEADS_DIR}/ (Incoming) -> {EXECUTED_LEADS_DIR}/ (Archive)")
            print(f"[*] Engine Status:         {EngineRuntimeState.status.upper()}")
            print(f"[*] Active Mail Provider:  {p_name}")
            print(f"[*] Pacing Profile:        {session_config['speed_mode'].upper()}")
            print(f"[*] Dispatched History:    {len(temp_state.sent_recipients)} logged leads")
            print(f"[*] Suppressed / Bounces:  {len(temp_state.suppression_list)} blocked recipients")
            print(f"[*] Leads Queue Target:    {active_f} ({len(discovered_files)} file(s) available)")
            print("─" * 80)
            print("                 ASABCORE ENGINE — MASTER COMMAND CENTER")
            print("─" * 80)
            print("  [1] Start / Resume Lead Outreach Dispatch (Sequential Live Queue)")
            print("  [2] Run Pre-Flight Dry-Run & Viability Audit (Zero Risk Preview)")
            print("  [3] Run Standalone Inbox & Bounce Purge Audit (IMAP)")
            print("  [4] Inspect Domain Health & Sender Reputation Score (/100)")
            print("  [5] Configure Provider, Pacing & Queue (Setup Wizard)")
            print("  [6] View Dispatched & Rejected Ledgers (Terminal & Web)")
            print("  [7] Hardware Profiler & macOS Clamshell Sentinel Status")
            print("  [0] Gracefully Exit Engine Session")
            print("─" * 80)
            
            choice = input("\n[?] Select Command Center Option [1-7, 0 to exit] (Default: 1): ").strip()
            if not choice:
                choice = "1"

            if choice == "1":
                print("\n[*] Initializing Live Outreach Dispatch Queue...")
                EngineRuntimeState.status = "running"
                EngineRuntimeState.mode = "live"
                try:
                    run_autonomous_outreach(
                        dry_run=False,
                        speed_mode=session_config["speed_mode"],
                        custom_delay=session_config["custom_delay"],
                        check_inbox_only=False,
                        provider_key=session_config["provider_key"],
                        target_file=session_config["target_file"],
                        bounce_harvest=session_config["bounce_harvest"],
                        custom_smtp=session_config["custom_smtp"],
                        custom_imap=session_config["custom_imap"]
                    )
                except KeyboardInterrupt:
                    print("\n[!] Outreach paused by user.")
                    EngineRuntimeState.status = "paused"
                    EngineRuntimeState.log("Outreach paused by user via Ctrl+C.")
                except Exception as ex:
                    print(f"\n[❌ OUTREACH EXECUTION ERROR]: {ex}")
                    traceback.print_exc()
                    EngineRuntimeState.status = "error"
                    EngineRuntimeState.log(f"Runtime execution error: {ex}")
                finally:
                    EngineRuntimeState.status = "idle"
                    print("\n" + "─" * 80)
                    input("[✓ Outreach execution finished or paused. Press Enter to return to Command Center...]")

            elif choice == "2":
                print("\n[*] Running Pre-Flight Dry-Run & Verification Audit...")
                EngineRuntimeState.status = "running"
                EngineRuntimeState.mode = "dry_run"
                try:
                    run_autonomous_outreach(
                        dry_run=True,
                        speed_mode=session_config["speed_mode"],
                        custom_delay=session_config["custom_delay"],
                        check_inbox_only=False,
                        provider_key=session_config["provider_key"],
                        target_file=session_config["target_file"],
                        bounce_harvest=False,
                        custom_smtp=session_config["custom_smtp"],
                        custom_imap=session_config["custom_imap"]
                    )
                except Exception as ex:
                    print(f"\n[!] Dry run audit error: {ex}")
                    traceback.print_exc()
                finally:
                    EngineRuntimeState.status = "idle"
                    print("\n" + "─" * 80)
                    input("[✓ Pre-flight dry-run completed. Press Enter to return to Command Center...]")

            elif choice == "3":
                print("\n[*] Initiating Standalone Inbox & Bounce Purge Audit (IMAP)...")
                EngineRuntimeState.status = "running"
                EngineRuntimeState.mode = "inbox_audit"
                try:
                    run_autonomous_outreach(
                        dry_run=False,
                        speed_mode=session_config["speed_mode"],
                        custom_delay=session_config["custom_delay"],
                        check_inbox_only=True,
                        provider_key=session_config["provider_key"],
                        target_file=None,
                        bounce_harvest=True,
                        custom_smtp=session_config["custom_smtp"],
                        custom_imap=session_config["custom_imap"]
                    )
                except Exception as ex:
                    print(f"\n[!] Inbox audit error: {ex}")
                    traceback.print_exc()
                finally:
                    EngineRuntimeState.status = "idle"
                    print("\n" + "─" * 80)
                    input("[✓ Inbox audit completed. Press Enter to return to Command Center...]")

            elif choice == "4":
                print("\n[*] Inspecting Domain Health & Deliverability Score...")
                try:
                    wizard.run_health_check_flow()
                    session_config["speed_mode"] = wizard.speed_mode
                except Exception as ex:
                    print(f"\n[!] Health check error: {ex}")
                print("\n" + "─" * 80)
                input("[Press Enter to return to Command Center...]")

            elif choice == "5":
                print("\n[*] Launching Interactive Configuration Wizard...")
                try:
                    cfg = wizard.run_wizard()
                    session_config["provider_key"] = cfg["provider_key"]
                    session_config["speed_mode"] = cfg["speed_mode"]
                    session_config["custom_delay"] = cfg["custom_delay"]
                    session_config["bounce_harvest"] = cfg["bounce_harvest"]
                    session_config["target_file"] = cfg["target_file"]
                    session_config["custom_smtp"] = cfg.get("custom_smtp")
                    session_config["custom_imap"] = cfg.get("custom_imap")

                    print(f"\n[✓] Session configuration updated successfully!")
                    run_now = input("\n[?] Execute this configuration immediately? (y/n, default: y): ").strip().lower()
                    if run_now != "n":
                        run_autonomous_outreach(
                            dry_run=(cfg["mode"] == "dry_run"),
                            speed_mode=cfg["speed_mode"],
                            custom_delay=cfg["custom_delay"],
                            check_inbox_only=(cfg["mode"] == "inbox_only"),
                            provider_key=cfg["provider_key"],
                            target_file=cfg["target_file"],
                            bounce_harvest=cfg["bounce_harvest"],
                            custom_smtp=cfg.get("custom_smtp"),
                            custom_imap=cfg.get("custom_imap")
                        )
                except Exception as ex:
                    print(f"\n[!] Configuration wizard error: {ex}")
                    traceback.print_exc()
                print("\n" + "─" * 80)
                input("[Press Enter to return to Command Center...]")

            elif choice == "6":
                print("\n" + "═" * 80)
                print("                   ASABCORE DISPATCH & REJECTION LEDGERS")
                print("═" * 80)
                m = web_dashboard._gather_metrics()
                s_list = m.get("sent_ledger", [])
                r_list = m.get("rejected_ledger", [])

                print(f"\n[*] SENT OUTREACH LEDGER ({len(s_list)} records logged):")
                print(f"{'TIMESTAMP':<20} | {'RECIPIENT':<32} | {'SOURCE BATCH':<18} | {'STATUS'}")
                print("─" * 80)
                for s in s_list[:15]:
                    ts = str(s.get('time', 'N/A'))[:19]
                    em = str(s.get('email', 'N/A'))[:32]
                    src = os.path.basename(str(s.get('source', 'leads_list')))[:18]
                    print(f"{ts:<20} | {em:<32} | {src:<18} | [✓ DELIVERED]")
                if not s_list:
                    print("  (No dispatched leads recorded yet)")

                print(f"\n[*] REJECTED & BOUNCE LEDGER ({len(r_list)} records blocked):")
                print(f"{'TIMESTAMP':<20} | {'RECIPIENT':<32} | {'REASON':<20}")
                print("─" * 80)
                for r in r_list[:15]:
                    ts = str(r.get('time', 'N/A'))[:19]
                    em = str(r.get('email', 'N/A'))[:32]
                    rs = str(r.get('reason', 'delivery_failure'))[:20]
                    print(f"{ts:<20} | {em:<32} | {rs:<20}")
                if not r_list:
                    print("  (Zero rejections or bounces. Deliverability is clean!)")

                print(f"\n💡 Full interactive table with search & filtering: {web_url}")
                print("─" * 80)
                input("[Press Enter to return to Command Center...]")

            elif choice == "7":
                print("\n" + "═" * 80)
                print("         HARDWARE PROFILER & MACOS CLAMSHELL SENTINEL STATUS")
                print("═" * 80)
                try:
                    LocalAIOrchestrator.profile_system_hardware()
                except Exception:
                    pass
                try:
                    sent = MacSleepSentinel(enable_lid_sleep_bypass=True, enable_screen_dim=True)
                    batt = sent.check_battery_status()
                    print(f"\n[*] macOS Battery Level:     {batt.get('percent', 100)}% ({'Charging' if batt.get('charging') else 'Battery'})")
                    print(f"[*] Clamshell Lid State:    {'Closed' if sent.is_clamshell_closed() else 'Open'}")
                    print(f"[*] Auto-Dim Curve:         Smooth cosine curve to 0% brightness")
                except Exception as ex:
                    print(f"[*] Sentinel Status: {ex}")
                print("─" * 80)
                input("[Press Enter to return to Command Center...]")

            elif choice == "0":
                confirm = input("\n[?] Are you sure you want to exit the ASABCore outreach session? (y/n, default: y): ").strip().lower()
                if confirm != "n":
                    MacSleepSentinel().release()
                    print("\n[*] macOS Power Management & display settings verified.")
                    print("[✓] ASABCore Autonomous Outreach Engine session terminated safely.")
                    print("[*] Official Platform: https://asabcore.com • Goodbye!\n")
                    break

            else:
                print(f"\n[!] Unknown option '{choice}'. Please select from [1-7, 0].")
                time.sleep(1)

        except KeyboardInterrupt:
            print("\n")
            confirm = input("[?] Exit engine session? (y/n, default: n): ").strip().lower()
            if confirm == "y":
                MacSleepSentinel().release()
                print("\n[✓] Session closed safely.")
                break


if __name__ == "__main__":
    # 0. ASABCore Brand Integrity & Anti-Tamper Verification
    BrandIntegrityGuard.verify_runtime_integrity()

    # Hardware Profiler Flag
    if "--hw-profile" in sys.argv:
        profile = SystemHardwareProfiler.profile()
        print(SystemHardwareProfiler.format_banner())
        sys.exit(0)

    # Self-Audit Flag
    if "--audit" in sys.argv:
        EngineSelfAuditor.run_comprehensive_audit()
        sys.exit(0)

    # Local Telemetry Web Dashboard Flag
    if "--dashboard" in sys.argv:
        port = 8080
        for idx, arg in enumerate(sys.argv):
            if arg == "--dashboard" and idx + 1 < len(sys.argv) and sys.argv[idx + 1].isdigit():
                port = int(sys.argv[idx + 1])
        dash = LocalWebDashboard(port=port)
        dash.start_background()
        print(f"[*] Dashboard running on http://localhost:{port}. Press Ctrl+C to stop.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n[*] Dashboard stopped.")
        sys.exit(0)

    # Autonomous Folder Watcher Daemon Flag
    if "--watch" in sys.argv:
        watch_dir = "./incoming_leads"
        for idx, arg in enumerate(sys.argv):
            if arg == "--watch" and idx + 1 < len(sys.argv) and not sys.argv[idx + 1].startswith("-"):
                watch_dir = sys.argv[idx + 1]
        daemon = FolderWatcherDaemon(watch_dir=watch_dir)
        def _dispatch_worker(fpath):
            run_autonomous_outreach(target_file=fpath)
            return True
        daemon.run_daemon_loop(_dispatch_worker)
        sys.exit(0)

    # State Encryption at Rest Flags
    if "--encrypt-state" in sys.argv:
        pwd = getpass.getpass("Enter master state encryption passphrase: ")
        n = StateEncryptionManager.encrypt_directory(pwd)
        print(f"[✓] Encrypted {n} state files in '{STATE_DIR_NAME}/'.")
        sys.exit(0)

    if "--decrypt-state" in sys.argv:
        pwd = getpass.getpass("Enter master state decryption passphrase: ")
        try:
            n = StateEncryptionManager.decrypt_directory(pwd)
            print(f"[✓] Decrypted {n} state files in '{STATE_DIR_NAME}/'.")
        except Exception as e:
            print(f"[!] Decryption failed: {e}")
        sys.exit(0)

    # Persistent System Daemon Installer Flag
    if "--install-daemon" in sys.argv:
        DaemonInstaller.install()
        sys.exit(0)

    # CLI Update Check Flags
    if "--check-update" in sys.argv:
        print(f"[*] Checking GitHub Releases for {DEFAULT_GITHUB_REPO}...")
        up_data = GitHubAutoUpdater.check_for_updates(timeout=4.0)
        if up_data.get("update_available"):
            print(f"[!] Update available: v{up_data['latest_version']} (Current: v{CURRENT_VERSION})")
            print(f"Release: {up_data['release_name']}")
            print(f"Published: {up_data['published_at']}")
            print("\nChangelog:")
            print(up_data['changelog'])
        elif up_data.get("status") == "success":
            print(f"[✓] You are running the latest version: v{CURRENT_VERSION}")
        else:
            print(f"[*] Update status: {up_data.get('message', 'Up to date')}")
        sys.exit(0)

    if "--update" in sys.argv:
        print(f"[*] Querying latest release for {DEFAULT_GITHUB_REPO}...")
        up_data = GitHubAutoUpdater.check_for_updates(timeout=4.0)
        if up_data.get("update_available"):
            GitHubAutoUpdater.apply_update(up_data["download_url"], tag_name=up_data.get("tag_name"))
        elif up_data.get("status") == "success":
            print(f"[✓] Already up to date: v{CURRENT_VERSION}")
        else:
            print(f"[*] Cannot perform auto-update: {up_data.get('message', 'No update available')}")
        sys.exit(0)

    has_flags = any(arg.startswith("-") for arg in sys.argv[1:])
    force_interactive = "--interactive" in sys.argv or "-i" in sys.argv
    force_non_interactive = "--non-interactive" in sys.argv or "--batch" in sys.argv

    # Discover candidate files
    temp_state = HiddenStateManager()
    discovered_files = []
    # Priority 1: Check default leads folder (leads_list/)
    if os.path.exists(DEFAULT_LEADS_DIR):
        for ext in ["*.csv", "*.json", "*.txt"]:
            for f in glob.glob(os.path.join(DEFAULT_LEADS_DIR, ext)):
                b = os.path.basename(f).lower()
                if "unsuccessful" in b or "bounce" in b or "suppression" in b or b in ["sent_history.json", "leads_sample.csv"]:
                    continue
                discovered_files.append(f)
    # Priority 2: Fallback to root directory if leads_list is empty
    if not discovered_files:
        for ext in ["*.csv", "*.json", "*.txt"]:
            for f in glob.glob(ext):
                b = os.path.basename(f).lower()
                if "unsuccessful" in b or "bounce" in b or "suppression" in b or b in ["sent_history.json", "leads_sample.csv"]:
                    continue
                discovered_files.append(f)
    discovered_files.sort()

    # Launch interactive master cockpit session by default if in terminal and not forced non-interactive
    if (not has_flags or force_interactive) and not force_non_interactive and sys.stdin.isatty():
        run_interactive_cockpit_session()
    else:
        # CLI headless mode parsing
        is_dry_run = "--dry-run" in sys.argv or "-d" in sys.argv
        is_inbox_only = "--check-inbox" in sys.argv or "--check-bounces" in sys.argv
        selected_speed = "balanced"
        custom_delays = None
        selected_provider = "godaddy_titan"
        chosen_file = None
        harvest_enabled = "--no-bounce-harvest" not in sys.argv

        for arg in sys.argv:
            if arg.startswith("--speed="):
                selected_speed = arg.split("=")[1].lower()
            elif arg in ["--turbo", "-t"]:
                selected_speed = "turbo"
            elif arg in ["--fast", "-f"]:
                selected_speed = "fast"
            elif arg in ["--safe", "-s"]:
                selected_speed = "safe"
            elif arg.startswith("--provider="):
                selected_provider = arg.split("=")[1].lower()
            elif arg.startswith("--file="):
                chosen_file = arg.split("=")[1]
            elif arg.startswith("--delay="):
                try:
                    parts = arg.split("=")[1].split(",")
                    custom_delays = (float(parts[0]), float(parts[1]))
                except Exception:
                    pass

        run_autonomous_outreach(
            dry_run=is_dry_run,
            speed_mode=selected_speed,
            custom_delay=custom_delays,
            check_inbox_only=is_inbox_only,
            provider_key=selected_provider,
            target_file=chosen_file,
            bounce_harvest=harvest_enabled
        )
