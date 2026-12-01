"""Environment-based application configuration."""

import os


def get_int(name: str, default: int, minimum: int, maximum: int) -> int:
    try:
        value = int(os.getenv(name, str(default)))
    except ValueError:
        value = default
    return max(minimum, min(value, maximum))


SYNTHETIC_TICKET_COUNT = get_int("SYNTHETIC_TICKET_COUNT", 10_000, 100, 100_000)
RANDOM_SEED = get_int("RANDOM_SEED", 42, 0, 2**31 - 1)
INCIDENT_DATA_CSV = os.getenv("INCIDENT_DATA_CSV", "").strip()
SERVICENOW_INSTANCE_URL = os.getenv("SERVICENOW_INSTANCE_URL", "").rstrip("/")
SERVICENOW_USERNAME = os.getenv("SERVICENOW_USERNAME", "")
SERVICENOW_PASSWORD = os.getenv("SERVICENOW_PASSWORD", "")
SERVICENOW_WRITE_ENABLED = os.getenv("SERVICENOW_WRITE_ENABLED", "false").lower() in {"1", "true", "yes"}
