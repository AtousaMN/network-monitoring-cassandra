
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
