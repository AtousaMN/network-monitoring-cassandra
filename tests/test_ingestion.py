
"""Run a small ETL ingestion test."""

import logging
from datetime import datetime, timezone
from itertools import islice

from src.connection import connect_to_cassandra
from src.cassandra_writer import CassandraWriter
from src.csv_reader import read_csv_records
from src.transformation import transform_record
from src.concurrency import insert_concurrently


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


def run_test_ingestion(limit: int = 10):

    cluster = None

    try:
        cluster, session = connect_to_cassandra()

        writer = CassandraWriter(session)

        current_time = datetime.now(timezone.utc)

        # Read only a limited number of source records
        source_records = list(
            islice(read_csv_records(), limit)
        )

        transformed_records = []
        metadata_pairs = {
            (record["resource"], record["metric_name"])
            for record in source_records
        }
        if not transformed_records:
            logger.warning("No valid, non-expired records to insert.")
            return
        for resource, metric in metadata_pairs:
            writer.insert_metadata(resource, metric)
        for record in source_records:

            transformed_records.extend(
                transform_record(
                    record,
                    current_time=current_time
                )
            )

        logger.info(
            "Source records: %s",
            len(source_records)
        )

        logger.info(
            "Transformed records: %s",
            len(transformed_records)
        )

        inserted = insert_concurrently(
            transformed_records,
            writer,
            max_workers=2,
            max_pending=4
        )

        logger.info(
            "Successfully inserted: %s",
            inserted
        )

    except Exception:
        logger.exception("Test ingestion failed.")
        raise

    finally:
        if cluster is not None:
            cluster.shutdown()


if __name__ == "__main__":
    run_test_ingestion(limit=10)
