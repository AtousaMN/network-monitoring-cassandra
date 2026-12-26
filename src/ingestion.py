
"""End-to-end network metrics ingestion pipeline."""

import logging
from itertools import islice
from datetime import datetime, timezone

from src.config import BATCH_SIZE
from src.connection import connect_to_cassandra
from src.csv_reader import read_csv_records
from src.transformation import transform_record
from src.cassandra_writer import CassandraWriter
from src.concurrency import insert_concurrently


logger = logging.getLogger(__name__)


def chunked(iterable, size):
    """Yield fixed-size chunks from an iterable."""

    if size < 1:
        raise ValueError("Chunk size must be positive.")

    iterator = iter(iterable)

    while chunk := list(islice(iterator, size)):
        yield chunk


def generate_transformed_records(records, current_time):
    """Transform CSV records into Cassandra rows."""

    for record in records:

        transformed = transform_record(
            record,
            current_time=current_time
        )

        yield from transformed



from src.validation import RESOURCES, METRICS


def ingest_metadata(writer):
    """Insert unique resource-metric metadata."""

    total = 0

    for category, devices in RESOURCES.items():

        for resource in devices:

            for metric in METRICS[category]:

                writer.insert_metadata(resource, metric)
                total += 1

    logger.info("Metadata records inserted: %s", total)



def run_pipeline():
    """Execute the complete CSV-to-Cassandra pipeline."""

    cluster = None
    session = None

    current_time = datetime.now(timezone.utc)

    try:
        logger.info("Starting ETL pipeline.")

        cluster, session = connect_to_cassandra()

        writer = CassandraWriter(session)

        # First pass: insert unique metadata
        ingest_metadata(writer)

        # Second pass: stream and transform time-series data
        transformed_records = generate_transformed_records(
            read_csv_records(),
            current_time
        )

        total_inserted = 0

        for chunk in chunked(
            transformed_records,
            BATCH_SIZE
        ):

            inserted = insert_concurrently(
                chunk,
                writer
            )

            total_inserted += inserted

            logger.info(
                "Time-series records inserted: %s",
                total_inserted
            )

        logger.info(
            "ETL pipeline completed successfully. Total rows: %s",
            total_inserted
        )

    except Exception:
        logger.exception("ETL pipeline failed.")
        raise

    finally:
        if cluster is not None:
            cluster.shutdown()
            logger.info("Cassandra connection closed.")


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    run_pipeline()
