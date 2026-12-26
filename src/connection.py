
"""Cassandra connection management."""

import logging

from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider

from src.config import (
    CASSANDRA_HOST,
    CASSANDRA_PORT,
    CASSANDRA_KEYSPACE
)

logger = logging.getLogger(__name__)


def connect_to_cassandra():
    """Connect to Cassandra and return cluster and session."""

    cluster = None

    try:
        cluster = Cluster(
            contact_points=[CASSANDRA_HOST],
            port=CASSANDRA_PORT
        )

        session = cluster.connect(CASSANDRA_KEYSPACE)

        logger.info("Connected to Cassandra successfully.")

        return cluster, session

    except Exception:
        if cluster is not None:
            cluster.shutdown()

        logger.exception("Cassandra connection failed.")
        raise
