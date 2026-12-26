
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

RETENTION_DAYS = int(os.getenv("RETENTION_DAYS", "365"))

BUCKET_WINDOW_DAYS = int(
    os.getenv("BUCKET_WINDOW_DAYS", "14")
)

BUCKET_STRIDE_DAYS = int(
    os.getenv("BUCKET_STRIDE_DAYS", "7")
)

CSV_FILE = BASE_DIR / "data" / "raw" / "network_metrics.csv"
MAX_PENDING_WRITES = int(
    os.getenv("MAX_PENDING_WRITES", "32")
)
# Concurrent ingestion configuration

CONCURRENCY = int(
    os.getenv("CONCURRENCY", "16")
)

MAX_PENDING_WRITES = int(
    os.getenv("MAX_PENDING_WRITES", "32")
)
# ETL ingestion configuration

BATCH_SIZE = int(
    os.getenv("BATCH_SIZE", "500")
)
CASSANDRA_HOST = os.getenv("CASSANDRA_HOST", "127.0.0.1")

CASSANDRA_PORT = int(
    os.getenv("CASSANDRA_PORT", "9042")
)

CASSANDRA_KEYSPACE = os.getenv(
    "CASSANDRA_KEYSPACE",
    "network_monitoring"
)