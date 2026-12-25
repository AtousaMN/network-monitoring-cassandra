
from unittest.mock import Mock

import pytest

from src.concurrency import insert_concurrently


def test_concurrent_insert_count():

    writer = Mock()

    records = [
        {"resource": f"Router{i}"}
        for i in range(10)
    ]

    result = insert_concurrently(
        records,
        writer,
        max_workers=2,
        max_pending=4
    )

    assert result == 10
    assert writer.insert_metric.call_count == 10


def test_empty_records():

    writer = Mock()

    result = insert_concurrently(
        [],
        writer,
        max_workers=2,
        max_pending=4
    )

    assert result == 0
    writer.insert_metric.assert_not_called()


def test_invalid_worker_count():

    writer = Mock()

    with pytest.raises(ValueError):

        insert_concurrently(
            [],
            writer,
            max_workers=0
        )


def test_insert_error_is_propagated():

    writer = Mock()

    writer.insert_metric.side_effect = RuntimeError(
        "Cassandra insertion failed"
    )

    records = [{"resource": "Router1"}]

    with pytest.raises(RuntimeError):

        insert_concurrently(
            records,
            writer,
            max_workers=1,
            max_pending=1
        )
