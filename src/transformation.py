
"""Transform network metrics for Cassandra ingestion."""

from datetime import datetime, date, timedelta, timezone

from src.config import (
    RETENTION_DAYS,
    BUCKET_WINDOW_DAYS,
    BUCKET_STRIDE_DAYS
)


# Fixed reference date for bucket alignment
EPOCH_DATE = date(1970, 1, 1)


def parse_timestamp(timestamp: str) -> datetime:
    """Parse an ISO 8601 timestamp and normalize it to UTC."""

    parsed = datetime.fromisoformat(
        timestamp.replace("Z", "+00:00")
    )

    if parsed.tzinfo is None:
        raise ValueError("Timestamp must include timezone information.")

    return parsed.astimezone(timezone.utc)


def get_bucket_starts(
    collected_at: datetime
) -> tuple[date, date]:
    """Calculate the two overlapping bucket start dates."""

    if BUCKET_STRIDE_DAYS <= 0:
        raise ValueError("Bucket stride must be positive.")

    if BUCKET_WINDOW_DAYS != 2 * BUCKET_STRIDE_DAYS:
        raise ValueError(
            "This two-bucket design requires window size "
            "to equal twice the stride."
        )

    days_since_epoch = (
        collected_at.date() - EPOCH_DATE
    ).days

    current_bucket_offset = (
        days_since_epoch // BUCKET_STRIDE_DAYS
    ) * BUCKET_STRIDE_DAYS

    current_bucket = (
        EPOCH_DATE + timedelta(days=current_bucket_offset)
    )

    previous_bucket = (
        current_bucket - timedelta(days=BUCKET_STRIDE_DAYS)
    )

    return current_bucket, previous_bucket


def calculate_ttl(
    collected_at: datetime,
    current_time: datetime | None = None
) -> int:
    """Calculate remaining retention time in seconds."""

    if current_time is None:
        current_time = datetime.now(timezone.utc)

    expiration_time = collected_at + timedelta(
        days=RETENTION_DAYS
    )

    remaining_seconds = (
        expiration_time - current_time
    ).total_seconds()

    return max(0, int(remaining_seconds))


def transform_record(
    record: dict,
    current_time: datetime | None = None
) -> list[dict]:
    """Transform one CSV record into two Cassandra records."""

    collected_at = parse_timestamp(record["collected_at"])

    ttl = calculate_ttl(
        collected_at,
        current_time
    )

    # Skip expired records
    if ttl <= 0:
        return []

    bucket_starts = get_bucket_starts(collected_at)

    transformed_records = []

    for bucket_start in bucket_starts:

        transformed_records.append({
            "resource": record["resource"],
            "window_start": bucket_start,
            "collected_at": collected_at,
            "metric_name": record["metric_name"],
            "value": float(record["value"]),
            "ttl": ttl
        })

    return transformed_records
