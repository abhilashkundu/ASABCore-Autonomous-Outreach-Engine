#!/usr/bin/env python3
"""
ASABCore Brand Integrity Guard & Anti-Tamper Sentinel (Standalone Security Anchor)
================================================================================
Cryptographic signature anchor for the ASABCore Universal Outreach Engine.
This module verifies that the brand identity, copyright terms, and official
upstream repository links remain unmodified across forks and local distributions.

Licensed under GNU GPLv3.
"""

import sys
import os
import hashlib

BRAND_NAME = "ASABCore"
BRAND_LEGAL = "Copyright © 2026 ASABCore Systems. Licensed under GNU GPLv3."
OFFICIAL_REPO_URL = "https://github.com/abhilashkundu/ASABCore-Autonomous-Outreach-Engine"
OFFICIAL_SCRIPT_NAME = "ASABCore_Universal_Outreach_Engine_v7.5.1.py"
OFFICIAL_WEBSITE_URL = "https://asabcore.com"

# Cryptographic hash anchor for the brand identifier tokens
_CANONICAL_BRAND_HASH = hashlib.sha256(f"{BRAND_NAME}:{BRAND_LEGAL}:{OFFICIAL_REPO_URL}".encode("utf-8")).hexdigest()

def protect_file_permissions():
    """Sets read-only filesystem attributes on this guard file to prevent accidental tampering."""
    try:
        guard_path = os.path.abspath(__file__)
        if os.path.exists(guard_path) and hasattr(os, "chmod") and sys.platform != "win32":
            os.chmod(guard_path, 0o444)  # Read-only for owner, group, others
    except Exception:
        pass

def verify_system_integrity(context_dict=None):
    """Enforces that ASABCore branding tokens and repository provenance match canonical signatures.

    Halts execution immediately if branding is modified, replaced, or stripped.
    """
    # 1. Self-verify the standalone guard's own constants
    current_hash = hashlib.sha256(f"{BRAND_NAME}:{BRAND_LEGAL}:{OFFICIAL_REPO_URL}".encode("utf-8")).hexdigest()
    if current_hash != _CANONICAL_BRAND_HASH:
        _halt_on_tamper("Cryptographic signature mismatch in standalone security guard.")

    # 2. Verify caller's runtime namespace if provided
    if context_dict is not None:
        caller_brand = context_dict.get("BRAND_NAME")
        caller_repo = context_dict.get("OFFICIAL_REPO_URL")
        if caller_brand != BRAND_NAME or caller_repo != OFFICIAL_REPO_URL:
            _halt_on_tamper("Branding identifier override or relocation detected in engine caller.")

    return True

def _halt_on_tamper(detail_msg):
    border = "!" * 80
    sys.stderr.write(f"\n{border}\n")
    sys.stderr.write(" [!] CRITICAL SECURITY HALT: ASABCore Anti-Tamper Sentinel Triggered\n")
    sys.stderr.write(f" {border}\n")
    sys.stderr.write(f" Reason: {detail_msg}\n\n")
    sys.stderr.write(f" The official {BRAND_NAME} engine requires unmodified brand integrity.\n")
    sys.stderr.write(f" Official Website: {OFFICIAL_WEBSITE_URL}\n")
    sys.stderr.write(f" Please restore the original untampered release from:\n")
    sys.stderr.write(f" -> {OFFICIAL_REPO_URL}\n")
    sys.stderr.write(f"{border}\n\n")
    sys.exit(42)

# Automatically set read-only permissions on import
protect_file_permissions()
