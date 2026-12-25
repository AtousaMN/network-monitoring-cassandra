
"""Cassandra prepared statements and record insertion."""

import logging

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from cassandra.cluster import Session

from cassandra.query import PreparedStatement, BoundStatement
logger = logging.getLogger(__name__)


INSERT_METRIC_QUERY = """
INSERT INTO metrics_by_resource_window (
    resource,
    window_start,
    collected_at,
    metric_name,
    value
)
VALUES (?, ?, ?, ?, ?)
USING TTL ?
"""


INSERT_METADATA_QUERY = """
INSERT INTO metric_names_by_resource (
    resource,
    metric_name
)
VALUES (?, ?)
"""


class CassandraWriter:
    """Handle prepared statements and Cassandra inserts."""

    def __init__(self, session: "Session"):

        self.session = session

        self.metric_statement: PreparedStatement = (
            session.prepare(INSERT_METRIC_QUERY)
        )

        self.metadata_statement: PreparedStatement = (
            session.prepare(INSERT_METADATA_QUERY)
        )

        logger.info("Cassandra statements prepared.")

    def insert_metric(self, record: dict) -> None:
        """Insert one time-series measurement."""

        bound_statement: BoundStatement = (
            self.metric_statement.bind((
                record["resource"],
                record["window_start"],
                record["collected_at"],
                record["metric_name"],
                record["value"],
                record["ttl"]
            ))
        )

        self.session.execute(bound_statement)

    def insert_metadata(self, resource: str, metric: str) -> None:
        """Insert resource metric metadata."""

        bound_statement = self.metadata_statement.bind((
            resource,
            metric
        ))

        self.session.execute(bound_statement)
