
from datetime import date, datetime, timezone
from unittest.mock import Mock, call

from src.cassandra_writer import CassandraWriter


def test_prepared_statements():

    session = Mock()

    session.prepare.side_effect = [
        Mock(name="metric_statement"),
        Mock(name="metadata_statement")
    ]

    writer = CassandraWriter(session)

    assert session.prepare.call_count == 2


def test_insert_metric():

    session = Mock()

    metric_statement = Mock()
    metadata_statement = Mock()

    metric_statement.bind.return_value = "bound_metric"

    session.prepare.side_effect = [
        metric_statement,
        metadata_statement
    ]

    writer = CassandraWriter(session)

    record = {
        "resource": "Router1",
        "window_start": date(2026, 12, 21),
        "collected_at": datetime(
            2026, 12, 24, 10, 0,
            tzinfo=timezone.utc
        ),
        "metric_name": "CPU Usage",
        "value": 45.5,
        "ttl": 30000000
    }

    writer.insert_metric(record)

    metric_statement.bind.assert_called_once_with((
        "Router1",
        date(2026, 12, 21),
        record["collected_at"],
        "CPU Usage",
        45.5,
        30000000
    ))

    session.execute.assert_called_once_with("bound_metric")


def test_insert_metadata():

    session = Mock()

    metric_statement = Mock()
    metadata_statement = Mock()

    metadata_statement.bind.return_value = "bound_metadata"

    session.prepare.side_effect = [
        metric_statement,
        metadata_statement
    ]

    writer = CassandraWriter(session)

    writer.insert_metadata("Router1", "CPU Usage")

    metadata_statement.bind.assert_called_once_with((
        "Router1",
        "CPU Usage"
    ))

    session.execute.assert_called_once_with("bound_metadata")
