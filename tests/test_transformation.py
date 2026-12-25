
from datetime import datetime, date, timezone

import pytest

from src.transformation import (
    parse_timestamp,
    get_bucket_starts,
    calculate_ttl,
    transform_record
)


def test_parse_timestamp():

    result = parse_timestamp(
        "2026-12-24T10:00:00Z"
    )

    assert result.tzinfo == timezone.utc


def test_parse_timestamp_without_timezone():

    with pytest.raises(ValueError):
        parse_timestamp("2026-12-24T10:00:00")


def test_bucket_starts():

    timestamp = datetime(
        2026, 12, 24, 10, 0,
        tzinfo=timezone.utc
    )

    current, previous = get_bucket_starts(timestamp)

    assert current == date(2026, 12, 24)
    assert previous == date(2026, 12, 17)


def test_calculate_ttl():

    collected_at = datetime(
        2026, 1, 1,
        tzinfo=timezone.utc
    )

    current_time = datetime(
        2026, 3, 1,
        tzinfo=timezone.utc
    )

    ttl = calculate_ttl(
        collected_at,
        current_time
    )

    assert ttl == 306 * 86400


def test_expired_record():

    record = {
        "resource": "Router1",
        "metric_name": "CPU Usage",
        "collected_at": "2024-01-01T00:00:00Z",
        "value": 45.5
    }

    result = transform_record(
        record,
        current_time=datetime(
            2026, 12, 25,
            tzinfo=timezone.utc
        )
    )

    assert result == []


def test_transform_record_creates_two_rows():

    record = {
        "resource": "Router1",
        "metric_name": "CPU Usage",
        "collected_at": "2026-12-24T10:00:00Z",
        "value": 45.5
    }

    result = transform_record(record)

    assert len(result) == 2

    assert result[0]["resource"] == "Router1"
    assert result[0]["value"] == 45.5

    assert result[0]["window_start"] != (
        result[1]["window_start"]
    )

    assert result[0]["ttl"] > 0
