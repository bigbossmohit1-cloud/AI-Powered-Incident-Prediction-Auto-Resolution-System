"""Optional ServiceNow Table API client. Writes are explicit and opt-in."""

from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

import requests

from incident_ai.config import SERVICENOW_INSTANCE_URL, SERVICENOW_PASSWORD, SERVICENOW_USERNAME, SERVICENOW_WRITE_ENABLED


class ServiceNowClient:
    def __init__(self) -> None:
        self.base_url = SERVICENOW_INSTANCE_URL
        self.username = SERVICENOW_USERNAME
        self.password = SERVICENOW_PASSWORD
        self.write_enabled = SERVICENOW_WRITE_ENABLED

    def _validate(self) -> None:
        parsed = urlparse(self.base_url)
        if parsed.scheme != "https" or not parsed.netloc:
            raise RuntimeError("Set SERVICENOW_INSTANCE_URL to a valid HTTPS instance URL")
        if not self.username or not self.password:
            raise RuntimeError("ServiceNow credentials are not configured")

    def _request(self, method: str, table: str, **kwargs: Any) -> dict[str, Any]:
        self._validate()
        response = requests.request(method, f"{self.base_url}/api/now/table/{table}", auth=(self.username, self.password), headers={"Accept": "application/json", "Content-Type": "application/json"}, timeout=20, **kwargs)
        response.raise_for_status()
        return response.json()

    def fetch_incidents(self, limit: int = 50) -> list[dict[str, Any]]:
        data = self._request("GET", "incident", params={"sysparm_limit": min(max(limit, 1), 100), "sysparm_fields": "number,short_description,description,priority,category,assignment_group"})
        return data.get("result", [])

    def create_incident(self, short_description: str, description: str, priority: str) -> dict[str, Any]:
        if not self.write_enabled:
            raise PermissionError("Incident creation is disabled; set SERVICENOW_WRITE_ENABLED=true to opt in")
        if priority not in {"P1", "P2", "P3", "P4"}:
            raise ValueError("priority must be one of P1, P2, P3, P4")
        data = self._request("POST", "incident", json={"short_description": short_description, "description": description, "priority": {"P1": "1", "P2": "2", "P3": "3", "P4": "4"}[priority]})
        return data.get("result", {})
