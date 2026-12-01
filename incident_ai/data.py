"""Generate synthetic incident records for demos and tests."""

from __future__ import annotations

import csv
import random
from pathlib import Path
from typing import Any

CATEGORIES: dict[str, dict[str, Any]] = {
    "network": {"group": "Network Operations", "symptoms": ["VPN connection unavailable", "office Wi-Fi keeps disconnecting", "DNS lookup is failing", "high packet loss on the branch link"], "causes": ["degraded network path", "misconfigured DNS resolver", "VPN gateway saturation"], "fixes": ["Check gateway and link health, then validate DNS and VPN configuration.", "Review network monitoring and recent routing changes."]},
    "access": {"group": "Identity and Access Management", "symptoms": ["user cannot sign in", "account is locked after login attempts", "multi-factor authentication prompt fails", "new employee needs application access"], "causes": ["expired credentials", "identity provider policy mismatch", "account lockout"], "fixes": ["Verify identity and account status, then follow the approved access recovery process.", "Review identity-provider logs and group membership."]},
    "hardware": {"group": "End User Computing", "symptoms": ["laptop will not start", "docking station is not detected", "workstation is overheating", "keyboard has intermittent failures"], "causes": ["device component failure", "outdated device firmware", "power or peripheral connection fault"], "fixes": ["Check power, connections, and device diagnostics; arrange approved repair if needed.", "Review device health and warranty status."]},
    "software": {"group": "Application Support", "symptoms": ["application crashes during startup", "desktop software update is stuck", "browser displays a blank page", "user sees an application error"], "causes": ["incompatible application version", "corrupted local cache", "recent software deployment regression"], "fixes": ["Capture the error and version, then check known issues and recent deployments.", "Validate application health before recommending a reinstall."]},
    "database": {"group": "Database Operations", "symptoms": ["database query is timing out", "application cannot connect to database", "database storage is nearly full", "reports return incomplete results"], "causes": ["database connection saturation", "slow query or missing index", "storage capacity pressure"], "fixes": ["Review database health, query performance, connections, and capacity with the DBA team.", "Check recent schema or workload changes before remediation."]},
    "email": {"group": "Messaging and Collaboration", "symptoms": ["email messages are delayed", "mailbox is not receiving messages", "calendar invitations fail to sync", "mail client cannot connect"], "causes": ["mail transport delay", "mailbox quota exceeded", "client synchronization issue"], "fixes": ["Check messaging service health, mailbox capacity, and client synchronization status.", "Review message tracking and affected-user scope."]},
}

IMPACTS = [("critical", "production service is unavailable for the whole organization"), ("high", "multiple users are affected and work is blocked"), ("moderate", "a team is affected but a workaround is available"), ("low", "one user is affected and business impact is limited")]
PRIORITY_BY_IMPACT = {"critical": "P1", "high": "P2", "moderate": "P3", "low": "P4"}
PRIORITY_NAMES = {"P1": "Critical", "P2": "High", "P3": "Moderate", "P4": "Low"}


def generate_tickets(count: int = 10_000, seed: int = 42) -> list[dict[str, str]]:
    """Return reproducible labeled synthetic incidents."""
    rng = random.Random(seed)
    categories = list(CATEGORIES)
    result: list[dict[str, str]] = []
    for _ in range(max(1, count)):
        category = rng.choice(categories)
        details = CATEGORIES[category]
        impact, impact_text = rng.choice(IMPACTS)
        symptom = rng.choice(details["symptoms"])
        cause = rng.choice(details["causes"])
        result.append({"short_description": symptom, "description": f"{symptom}. Impact: {impact_text}. Please investigate the {category} incident.", "category": category, "priority": PRIORITY_BY_IMPACT[impact], "assignment_group": details["group"], "root_cause": cause, "resolution_hint": rng.choice(details["fixes"])})
    return result


def load_csv(path: str) -> list[dict[str, str]]:
    """Load and validate a labeled CSV."""
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"short_description", "description", "category", "priority"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV missing required columns: {', '.join(sorted(missing))}")
        records = []
        for row in reader:
            row = {key: (value or "") for key, value in row.items()}
            if row["short_description"].strip() and row["description"].strip():
                records.append(row)
    if len(records) < 20:
        raise ValueError("CSV must contain at least 20 non-empty incident rows")
    return records
