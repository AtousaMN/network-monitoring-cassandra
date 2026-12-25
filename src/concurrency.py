
"""Bounded concurrent Cassandra insert operations."""

import logging

from concurrent.futures import (
    ThreadPoolExecutor,
    wait,
    FIRST_COMPLETED
)
from typing import Iterable

from src.config import CONCURRENCY, MAX_PENDING_WRITES
from src.cassandra_writer import CassandraWriter


logger = logging.getLogger(__name__)


def insert_concurrently(
    records: Iterable[dict],
    writer: CassandraWriter,
    max_workers: int = CONCURRENCY,
    max_pending: int = MAX_PENDING_WRITES
) -> int:
    """Insert records concurrently with bounded pending tasks."""

    if max_workers < 1:
        raise ValueError("max_workers must be positive.")

    if max_pending < 1:
        raise ValueError("max_pending must be positive.")

    inserted_count = 0
    record_iterator = iter(records)
    pending = set()
    exhausted = False

    with ThreadPoolExecutor(
        max_workers=max_workers
    ) as executor:

        while pending or not exhausted:

            # Submit tasks without exceeding the pending limit
            while (
                len(pending) < max_pending
                and not exhausted
            ):

                try:
                    record = next(record_iterator)

                except StopIteration:
                    exhausted = True
                    break

                future = executor.submit(
                    writer.insert_metric,
                    record
                )

                pending.add(future)

            if pending:

                completed, pending = wait(
                    pending,
                    return_when=FIRST_COMPLETED
                )

                for future in completed:

                    # Propagate insertion errors
                    future.result()

                    inserted_count += 1

    logger.info(
        "Successfully inserted %s records.",
        inserted_count
    )

    return inserted_count
