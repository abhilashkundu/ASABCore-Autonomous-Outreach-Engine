# ASABCore Universal Outreach Engine — Permissions & Security Architecture

This document details all system, network, and operational permissions requested by the **ASABCore Universal Outreach Engine (v7.0.0)** across macOS, Windows, and Linux.

---

## 1. Operating System Capabilities & Rationale

| Operating System | Permission / Subsystem | Privilege Level | Trigger / Purpose | Graceful Fallback if Denied |
| :--- | :--- | :--- | :--- | :--- |
| **macOS** | `caffeinate -dimsu` | Standard User | Prevents display and system sleep while outreach batch is actively executing. | Ignored; script runs normally (Mac may sleep if idle timeout expires). |
| **macOS** | `sudo pmset -a disablesleep 1` | Administrator (`sudo`) | **Opt-in only**: Allows MacBook to run closed-lid on pure battery power when charger is disconnected. Automatically reverts to `disablesleep 0` on exit. | If sudo is cancelled or denied, engine falls back to native `caffeinate`. |
| **macOS** | `osascript` (AppleScript) | Standard User | Fires native macOS Notification Center banners and audio alerts when hot prospect replies arrive. | Silently falls back to terminal banner output. |
| **macOS** | `~/Library/LaunchAgents/` | Standard User | `--install-daemon`: Generates persistent user LaunchAgent plist for automated background execution. | No background daemon; user runs script manually. |
| **Windows** | `SetThreadExecutionState` | Standard User | Invokes Windows Kernel32 API (`ES_CONTINUOUS \| ES_SYSTEM_REQUIRED \| ES_AWAYMODE_REQUIRED`) to prevent Windows suspension. | Ignored; Windows executes without custom execution state. |
| **Windows** | `powershell.exe` | Standard User | Displays Windows Balloon / Toast notifications on prospect reply. | Falls back to terminal output. |
| **Windows** | `%APPDATA%\...\Startup` | Standard User | `--install-daemon`: Creates startup `.bat` runner for background monitoring. | Manual user invocation only. |
| **Linux** | `systemd --user` | Standard User | `--install-daemon`: Creates systemd user service unit for headless server environments. | Manual execution or custom crontab. |
| **Linux** | `notify-send` | Standard User | Sends desktop notification via libnotify daemon. | Falls back to terminal output. |
| **Linux** | `/sys/class/power_supply/` | Standard User (Read) | Reads battery percentage and AC status to trigger automatic battery cutoff below 15%. | Cutoff defaults to safe pass-through if battery files are absent. |

---

## 2. Network & Socket Permissions

1. **Loopback Web Telemetry Server (`127.0.0.1:8080`)**:
   - The `--dashboard` flag launches an internal HTTP monitoring server.
   - **Security Guarantee**: Binds **strictly to loopback `127.0.0.1`**. It never binds to `0.0.0.0` or public network interfaces. External WAN traffic cannot reach this port.
   - Uses zero external dependencies (Python built-in `http.server`).

2. **Outbound SMTP (`TCP 465` SSL / `TCP 587` STARTTLS)**:
   - Connects directly to the user's configured mail provider (Titan, Google Workspace, Microsoft 365, Zoho, Yahoo, cPanel).
   - Only transmits emails to recipients present in the user-provided CSV/JSON/TXT datasets.

3. **Inbound IMAP (`TCP 993` SSL)**:
   - Connects directly to user's mailbox over TLS.
   - Audits recent messages for delivery failure notices (`mailer-daemon`, `postmaster`) and prospect replies.
   - Deletes verified bounce failure notices only when explicitly enabled by user configuration.

4. **DNS MX Pre-flight Guard (`UDP/TCP 53 / 25`)**:
   - Verifies target recipient domain has active mail exchanger records before sending.
   - Prevents outbound connections to dead or non-existent domains.

5. **GitHub Releases API (`HTTPS 443`)**:
   - `api.github.com` is queried with a strict read-only timeout (4.0s) when checking for updates via `--check-update` or interactive menu.
   - No personal data, email addresses, or system telemetry are transmitted to GitHub.

---

## 3. Storage & Cryptographic Architecture

- **State Directory (`.outreach_state/`)**:
  - Located in the working directory.
  - Stores deduplication records (`sent_recipients.json`), delivery failure suppression lists (`suppression_list.json`), file transaction logs, and session journal (`journal.jsonl`).
- **Encrypted State at Rest (`--encrypt-state`)**:
  - Optional enterprise feature: encrypts all `.outreach_state/` files using PBKDF2 key derivation (100,000 iterations) with stream encryption and HMAC-SHA256 authentication.
  - Requires user master passphrase. Unencrypted files are securely purged after encryption.
- **Zero Plaintext Credential Leakage**:
  - Passwords and App Passwords are input via `getpass` (silent terminal entry) and kept exclusively in volatile memory.
  - Passwords are **never written to disk, state files, logs, or command-line histories**.

---

## 4. Brand Integrity & Anti-Tamper Policy

The engine includes `asabcore_brand_guard.py` and `BrandIntegrityGuard` in the root directory. These guardrails ensure:
- Official ASABCore branding, license acknowledgments, and repository links remain intact.
- The software cannot be silently repurposed or repackaged with malicious modifications while impersonating ASABCore Systems.
- If tampering is detected, execution halts immediately with guidance to download the untampered source from the official GitHub repository.
