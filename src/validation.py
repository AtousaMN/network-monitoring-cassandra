
"""Validate network monitoring records before ingestion."""

from datetime import datetime, timezone
from typing import Any


RESOURCES = {
    "Router": [
        f"Router{i}" for i in range(1, 15)
    ],
    "Firewall": [
        f"Firewall{i}" for i in range(1, 15)
    ],
    "Switch": [
        f"Switch{i}" for i in range(1, 15)
    ]
}

METRICS = {
    "Router": [
        "CPU Usage",
        "Dropped Packets Count",
        "Bandwidth Usage"
    ],
    "Firewall": [
        "CPU Usage",
        "Blocked Connections",
        "Memory Usage"
    ],
    "Switch": [
        "CPU Usage",
        "Port Errors",
        "Packet Throughput"
    ]
}


def validate_resource(resource: str) -> bool:
    """Check whether the network device exists."""

    return any(
        resource in devices
        for devices in RESOURCES.values()
    )


def validate_metric(resource: str, metric: str) -> bool:
    """Check whether the metric belongs to the resource."""

    category = next(
        (
            name for name, devices in RESOURCES.items()
            if resource in devices
        ),
        None
    )

    if category is None:
        return False

    return metric in METRICS[category]


def validate_timestamp(timestamp: str) -> bool:
    """Validate ISO 8601 timestamp."""

    try:
        parsed = datetime.fromisoformat(
            timestamp.replace("Z", "+00:00")
        )

        return (
            parsed.tzinfo is not None
            and parsed.utcoffset() == timezone.utc.utcoffset(parsed)
        )

    except (ValueError, TypeError):
        return False


def validate_value(metric: str, value: Any) -> bool:
    """Validate metric value and its expected range."""

    if isinstance(value, bool):
        return False

    if not isinstance(value, (int, float)):
        return False

    if not float("-inf") < value < float("inf"):
        return False

    limits = {
        "CPU Usage": (0, 100),
        "Memory Usage": (500, 32000),
        "Bandwidth Usage": (10, 1000),
        "Dropped Packets Count": (0, 10000),
        "Blocked Connections": (0, 500),
        "Port Errors": (0, 100),
        "Packet Throughput": (100, 10000)
    }

    if metric not in limits:
        return False

    minimum, maximum = limits[metric]

    return minimum <= value <= maximum


def validate_record(record: dict) -> tuple[bool, str]:
    """Validate a complete network monitoring record."""

    required_fields = {
        "resource",
        "metric_name",
        "collected_at",
        "value"
    }

    if not required_fields.issubset(record):
        return False, "Missing required fields"

    if any(
        record[field] is None or record[field] == ""
        for field in required_fields
    ):
        return False, "Empty field detected"

    resource = record["resource"]
    metric = record["metric_name"]

    if not validate_resource(resource):
        return False, "Unknown resource"

    if not validate_metric(resource, metric):
        return False, "Invalid metric for resource"

    if not validate_timestamp(record["collected_at"]):
        return False, "Invalid timestamp"

    if not validate_value(metric, record["value"]):
        return False, "Invalid metric value"

    return True, "Valid record"
