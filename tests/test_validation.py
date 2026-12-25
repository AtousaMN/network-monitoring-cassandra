
import pytest

from src.validation import validate_record


def test_valid_record():

    record = {
        "resource": "Router1",
        "metric_name": "CPU Usage",
        "collected_at": "2026-12-24T10:00:00+00:00",
        "value": 45.5
    }

    valid, message = validate_record(record)

    assert valid is True
    assert message == "Valid record"


def test_invalid_resource():

    record = {
        "resource": "Router99",
        "metric_name": "CPU Usage",
        "collected_at": "2026-12-24T10:00:00+00:00",
        "value": 45.5
    }

    valid, message = validate_record(record)

    assert valid is False
    assert message == "Unknown resource"


def test_invalid_metric():

    record = {
        "resource": "Router1",
        "metric_name": "Memory Usage",
        "collected_at": "2026-12-24T10:00:00+00:00",
        "value": 1200
    }

    valid, message = validate_record(record)

    assert valid is False
    assert message == "Invalid metric for resource"


def test_invalid_value():

    record = {
        "resource": "Router1",
        "metric_name": "CPU Usage",
        "collected_at": "2026-12-24T10:00:00+00:00",
        "value": 150
    }

    valid, message = validate_record(record)

    assert valid is False
    assert message == "Invalid metric value"


def test_invalid_timestamp():

    record = {
        "resource": "Router1",
        "metric_name": "CPU Usage",
        "collected_at": "invalid-date",
        "value": 45.5
    }

    valid, message = validate_record(record)

    assert valid is False
    assert message == "Invalid timestamp"
