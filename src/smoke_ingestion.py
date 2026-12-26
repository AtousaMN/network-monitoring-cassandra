import logging
from itertools import islice
from math import isclose

from src.config import CSV_FILE
from src.connection import connect_to_cassandra
from src.csv_reader import read_csv_records
from src.transformation import transform_record
from src.cassandra_writer import CassandraWriter
from src.concurrency import insert_concurrently


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


def run_smoke_test() -> None:

    # Extract a small sample
    source_records = list(
        islice(read_csv_records(CSV_FILE), 10)
    )

    assert len(source_records) == 10, "Expected 10 valid records"

    # Transform records into overlapping time windows
    transformed_records = [
        row
        for record in source_records
        for row in transform_record(record)
    ]

    assert len(transformed_records) == 20, (
        "Expected 20 non-expired transformed records"
    )

    # Extract unique resource-metric pairs
    metadata = {
        (record["resource"], record["metric_name"])
        for record in transformed_records
    }

    # Connect to Cassandra
    cluster, session = connect_to_cassandra()

    try:
        writer = CassandraWriter(session)

        # Insert time-series records concurrently
        insert_concurrently(transformed_records, writer)

        # Insert metric metadata
        for resource, metric_name in metadata:
            writer.insert_metadata(resource, metric_name)

        # Prepare verification query
        statement = session.prepare("""
            SELECT value
            FROM metrics_by_resource_window
            WHERE resource = ?
              AND window_start = ?
              AND collected_at = ?
              AND metric_name = ?
        """)

        # Verify inserted measurements
        for record in transformed_records:

            result = session.execute(
                statement,
                (
                    record["resource"],
                    record["window_start"],
                    record["collected_at"],
                    record["metric_name"]
                )
            ).one()

            assert result is not None, "Measurement not found"

            assert isclose(
                result.value,
                record["value"]
            ), "Measurement value mismatch"

        # Verify metric metadata
        metadata_statement = session.prepare("""
            SELECT metric_name
            FROM metric_names_by_resource
            WHERE resource = ?
        """)

        for resource, metric_name in metadata:

            result = session.execute(
                metadata_statement,
                (resource,)
            )

            metric_names = {
                row.metric_name for row in result
            }

            assert metric_name in metric_names, (
                "Metric metadata not found"
            )

        logger.info("Smoke test passed successfully!")
        logger.info("Source records: %d", len(source_records))
        logger.info(
            "Verified measurements: %d",
            len(transformed_records)
        )
        logger.info("Metadata pairs: %d", len(metadata))

    finally:
        cluster.shutdown()


if __name__ == "__main__":
    run_smoke_test()