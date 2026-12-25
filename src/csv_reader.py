
"""Stream and validate network monitoring CSV records."""

import csv
import logging
from pathlib import Path
from typing import Iterator

from src.config import CSV_FILE
from src.validation import validate_record


logger = logging.getLogger(__name__)


EXPECTED_COLUMNS = {
    "resource",
    "metric_name",
    "collected_at",
    "value"
}


def read_csv_records(
    file_path: Path = CSV_FILE
) -> Iterator[dict]:
    """Read CSV records incrementally and validate them."""

    if not file_path.exists():
        raise FileNotFoundError(
            f"CSV file not found: {file_path}"
        )

    valid_count = 0
    invalid_count = 0

    logger.info("Starting CSV extraction: %s", file_path)

    with file_path.open(
        mode="r",
        encoding="utf-8",
        newline=""
    ) as csv_file:

        reader = csv.DictReader(csv_file)

        if (
            reader.fieldnames is None
            or set(reader.fieldnames) != EXPECTED_COLUMNS
        ):
            raise ValueError(
                f"Invalid CSV headers: {reader.fieldnames}"
            )

        for row in reader:

            try:
                # Reject malformed CSV rows
                if None in row or any(
                    value is None for value in row.values()
                ):
                    raise ValueError("Malformed CSV row")

                # Convert numeric value
                row["value"] = float(row["value"])

                # Validate record
                is_valid, reason = validate_record(row)

                if not is_valid:
                    invalid_count += 1
                    logger.warning(
                        "Invalid record at line %s: %s",
                        reader.line_num,
                        reason
                    )
                    continue

                valid_count += 1

                yield row

            except (ValueError, TypeError) as error:

                invalid_count += 1

                logger.warning(
                    "Failed to process CSV line %s: %s",
                    reader.line_num,
                    error
                )

    logger.info("CSV extraction completed.")
    logger.info("Valid records: %s", valid_count)
    logger.info("Invalid records: %s", invalid_count)
