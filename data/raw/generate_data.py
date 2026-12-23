import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
import logging

# logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

# output file configuration
file = Path("data/raw/network_metrics.csv")
# Create the output directory if it does not exist
file.parent.mkdir(parents=True, exist_ok=True)

# network resources
resources = {
    "Router":[f"Router{i}" for i in range(1 , 15)],
    "Firewall":[f"Firewall{i}" for i in range(1 , 15)],
    "Switch":[f"Switch{i}" for i in range(1 , 15)]
}

# metrics configuration
metrics = {
    "Router": ["CPU Usage", "Dropped Packets Count", "Bandwidth Usage"],
    "Firewall": ["CPU Usage", "Blocked Connections", "Memory Usage"],
    "Switch": ["CPU Usage", "Port Errors", "Packet Throughput"]
}

# configuration
END_DATE = datetime.now(timezone.utc).replace(
    hour=0, minute=0, second=0, microsecond=0
)
START_DATE = END_DATE - timedelta(days=90)
STEP_MINUTES = 5

# metric value generator
def generate_value(metric:str) -> float | int:
    if "CPU" in metric:
        return round(random.uniform(0, 100), 2)
    elif "Memory" in metric:
        return round(random.uniform(500, 32000), 2)
    elif "Bandwidth" in metric:
        return round(random.uniform(10, 1000), 2)
    elif "Dropped" in metric:
        return random.randint(0, 10000)
    elif "Blocked" in metric:
        return random.randint(0, 500)
    elif "Port Errors" in metric:
        return random.randint(0, 100)
    elif "Throughput" in metric:
        return round(random.uniform(100, 10000), 2)
    else:
        return random.random()

# CSV data generator
def generate_csv_data() -> None:

    total_records = 0
    current = START_DATE
    step = timedelta(minutes=STEP_MINUTES)

    with open(file, "w", encoding="utf-8") as f:

        # Write CSV header
        f.write("resource,metric_name,collected_at,value\n")

        # Generate historical network metrics
        while current < END_DATE:
            timestamp = current.isoformat()
            for category, device_list in resources.items():

                for device in device_list:

                    for metric in metrics[category]:

                        f.write(
                            f"{device},{metric},"
                            f"{timestamp},"
                            f"{generate_value(metric)}\n"
                        )

                        total_records += 1

            # Move to the next collection interval
            current += step

    # Display generation summary
    logger.info("\nDataset generated successfully!")

    logger.info(f"Total devices: {sum(len(v) for v in resources.values())}")

    logger.info(f"Total records: {total_records:,}")

    logger.info(f"Output file: {file.resolve()}")
   
    

# ----------------- Main -----------------
if __name__ == "__main__":
    random.seed(42)
    logger.info("Starting network monitoring dataset generation...")

    try:
        generate_csv_data()

    except OSError:
        logger.exception("File operation failed.")
        raise SystemExit(1)