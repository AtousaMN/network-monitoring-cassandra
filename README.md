# network-monitoring-cassandra

A scalable network monitoring data engineering project using Apache Cassandra, Python, Docker, and time-series data modeling.

### Dataset Characteristics

| Parameter           | Value                    |
| ------------------- | ------------------------ |
| Resource Types      | Router, Firewall, Switch |
| Total Devices       | 42                       |
| Metrics per Device  | 3                        |
| Collection Interval | 5 minutes                |
| Data Period         | 90 days                  |
| Expected Records    | 3,265,920                |
| File Format         | CSV                      |
| Time Zone           | UTC                      |
| Random Seed         | 42                       |

### Dataset Schema

| Column       | Description                      |
| ------------ | -------------------------------- |
| resource     | Unique network device identifier |
| metric_name  | Name of the monitoring metric    |
| collected_at | Collection timestamp             |
| value        | Numeric metric value             |

### Generate the Dataset

```bash
python data/generate_data.py
```

The generated dataset is saved to:

`data/raw/network_metrics.csv`

Large generated datasets are excluded from version control to keep the repository lightweight.

### Data Generation Output

![Data Generation](docs/data_generation.png)

### Dataset Preview

![Dataset Preview](docs/dataset_preview.png)

## Infrastructure Setup

The project uses Apache Cassandra 5.0 running in a Docker container to provide a reproducible local development environment.

### Infrastructure Configuration

| Component         | Configuration            |
| ----------------- | ------------------------ |
| Database          | Apache Cassandra 5.0     |
| Deployment        | Docker Compose           |
| Cluster Name      | NetworkMonitoringCluster |
| Topology          | Single Node              |
| Data Center       | datacenter1              |
| Rack              | rack1                    |
| CQL Port          | 9042                     |
| JVM Heap          | 2 GB                     |
| Storage           | Persistent Docker Volume |
| Health Monitoring | Automated Health Check   |

### Start Cassandra

```bash
docker compose up -d
```

### Check Service Status

```bash
docker compose ps
```

### Connect to Cassandra

```bash
docker exec -it network-cassandra cqlsh
```

### Verify Cluster Health

```bash
docker exec -it network-cassandra nodetool status
```

The single-node deployment is intended for local development and testing. A production deployment would require an appropriate multi-node topology, replication strategy, security configuration, and resource allocation.

## Cassandra Data Modeling

The database schema follows a query-driven data modeling approach optimized for time-series network monitoring workloads.

### Design Principles

- Query-driven schema design
- Denormalized data model
- Composite partition keys
- Time-based clustering
- Overlapping time buckets
- Single-partition query access
- Event-time-based data retention
- Time Window Compaction Strategy (TWCS)

### Database Tables

| Table                      | Purpose                                            |
| -------------------------- | -------------------------------------------------- |
| metrics_by_resource_window | Stores historical network metric values            |
| metric_names_by_resource   | Stores available metrics for each network resource |

### Partitioning Strategy

The time-series table uses overlapping 14-day buckets with a 7-day stride. Each measurement is stored in two overlapping partitions.

This design allows arbitrary query intervals shorter than seven days to be retrieved from a single logical partition, provided that the ingestion and query-routing logic use the same bucket boundaries.

The trade-off is approximately twice the logical time-series storage and write operations.

### Data Retention

| Parameter           | Configuration                                         |
| ------------------- | ----------------------------------------------------- |
| Retention Period    | 365 days                                              |
| Default TTL         | 31,536,000 seconds                                    |
| Dynamic TTL         | Calculated from collection timestamp during ingestion |
| Compaction Strategy | TWCS                                                  |
| Compaction Window   | 14 days                                               |
| GC Grace Period     | 10 days                                               |

Historical backfill may reduce TWCS expiration efficiency because compaction windows are based on write timestamps rather than the collection timestamp column.

Metric metadata is retained independently of measurement expiration.

### Schema Files

- `cassandra/keyspace.cql`
- `cassandra/schema.cql`

### Schema Verification

![Cassandra Tables](docs/cassandra_tables.png)

## Data Validation & Quality Checks

A validation module was implemented to ensure data quality before inserting network monitoring records into Apache Cassandra.

### Validation Rules

| Validation              | Description                                                  |
| ----------------------- | ------------------------------------------------------------ |
| Resource Validation     | Verifies that the network device exists.                     |
| Metric Validation       | Checks whether the metric belongs to the specified device.   |
| Timestamp Validation    | Validates ISO 8601 timestamps with UTC timezone information. |
| Value Validation        | Checks numeric values against predefined metric ranges.      |
| Missing Value Detection | Identifies missing or empty required fields.                 |
| Required Fields         | Ensures all mandatory columns are available.                 |

### Metric Validation Ranges

| Metric                | Minimum | Maximum |
| --------------------- | ------: | ------: |
| CPU Usage             |       0 |     100 |
| Memory Usage          |     500 |  32,000 |
| Bandwidth Usage       |      10 |   1,000 |
| Dropped Packets Count |       0 |  10,000 |
| Blocked Connections   |       0 |     500 |
| Port Errors           |       0 |     100 |
| Packet Throughput     |     100 |  10,000 |

### Automated Testing

The validation module is tested using Pytest.

Run the tests:

```bash
python -m pytest tests/test_validation.py -v
```

### Test Results

| Test Case            | Result |
| -------------------- | ------ |
| Valid Record         | PASSED |
| Invalid Resource     | PASSED |
| Invalid Metric       | PASSED |
| Invalid Metric Value | PASSED |
| Invalid Timestamp    | PASSED |

**Total: 5 tests passed.**

### Implementation

- Validation logic is separated into `src/validation.py`.
- Automated test cases are maintained in `tests/test_validation.py`.
- Invalid records are rejected before database ingestion.
- Validation rules help prevent inconsistent and incorrect data from entering the database.

## Data Transformation & Time Bucketing

The transformation module prepares validated network monitoring records for Cassandra ingestion.

### Transformation Operations

- ISO 8601 timestamp parsing and UTC normalization.
- Overlapping 14-day time window calculation.
- Seven-day bucket stride.
- Dynamic TTL calculation based on the original collection timestamp.
- Automatic rejection of expired records.
- Conversion of metric values into numeric types.

### Time Bucketing Strategy

Each measurement is written to two overlapping time-window partitions.

| Parameter               | Value    |
| ----------------------- | -------- |
| Window Size             | 14 days  |
| Window Stride           | 7 days   |
| Records per Measurement | 2        |
| Retention Period        | 365 days |

This strategy supports time-range queries shorter than seven days using a single selected partition.

### Dynamic Data Retention

TTL is calculated using the original collection timestamp rather than the ingestion timestamp.

```python
expiration_time = collected_at + timedelta(days=365)
ttl = expiration_time - current_time
```

Expired records are skipped before database insertion.

### Automated Tests

Run:

```bash
python -m pytest tests/test_transformation.py -v
```

Test coverage includes timestamp parsing, timezone validation, bucket calculation, TTL calculation, expired record handling, and transformation output.

## CSV Data Extraction

The project uses Python's built-in `csv.DictReader` to process network monitoring records incrementally.

### Implementation

- Streaming CSV extraction using generators.
- Header validation.
- Numeric type conversion.
- Integration with the data validation module.
- Invalid record detection and logging.
- Memory-efficient incremental processing.

### Error Handling

Malformed rows, missing fields, invalid numeric values, and invalid records are logged and skipped.

### Testing

```bash
python -m pytest tests/test_csv_reader.py -v
```

### Data Extraction Script

```bash
python -m src.test_csv_extraction
```

The extraction process reports the number of valid and invalid records after processing the dataset.

## Cassandra Prepared Statements

The project uses Cassandra prepared statements to perform parameterized data insertion.

### Implementation

- Prepared statements are initialized once and reused.
- Bound statements provide parameterized query execution.
- Dynamic TTL is supplied per measurement.
- Time-series measurements and resource metadata are inserted into separate tables.

### Query Optimization

Prepared statements reduce repeated query preparation overhead and provide safer parameter binding.

### Testing

```bash
python -m pytest tests/test_cassandra_writer.py -v
```

Unit tests verify statement preparation, metric insertion, metadata insertion, and parameter binding.

### Batch Processing Strategy

The ingestion pipeline uses controlled concurrent individual writes instead of large logged batches.

This approach avoids unnecessary cross-partition batch overhead.

## Concurrent Cassandra Ingestion

The ingestion module supports bounded concurrent writes to Apache Cassandra using Python's `ThreadPoolExecutor`.

### Implementation

- Concurrent execution of independent insert operations.
- Configurable worker count.
- Bounded pending task queue.
- Completion tracking using futures.
- Exception propagation for failed insert operations.
- Reusable Cassandra prepared statements.

### Configuration

| Parameter          | Initial Value |
| ------------------ | ------------: |
| CONCURRENCY        |            16 |
| MAX_PENDING_WRITES |            32 |

These values are initial configuration settings and will be evaluated through performance benchmarking.

### Testing

```bash
python -m pytest tests/test_concurrency.py -v
```

Unit tests cover successful insertions, empty input, invalid worker configuration, and insertion failure handling.

### Design Decision

Concurrent individual writes are used instead of large cross-partition Cassandra batches to avoid unnecessary coordinator overhead.

## End-to-End ETL Pipeline

An end-to-end Python ETL pipeline was implemented to process network monitoring data and load it into Apache Cassandra.

### Pipeline Stages

1. CSV extraction using streaming generators.
2. Record-level data validation.
3. Timestamp normalization to UTC.
4. Overlapping time bucket calculation.
5. Dynamic TTL calculation.
6. Metadata insertion.
7. Prepared statement execution.
8. Bounded concurrent time-series insertion.

### Memory Management

The pipeline processes CSV records incrementally instead of loading the entire dataset into memory.

Records are grouped into configurable processing chunks before concurrent insertion.

### Data Distribution

| Destination                | Expected Records |
| -------------------------- | ---------------: |
| metrics_by_resource_window |        6,531,840 |
| metric_names_by_resource   |              126 |

### Execution

```bash
python -m src.ingestion
```

### Testing

```bash
python -m pytest tests/test_ingestion.py -v
```

### Error Handling

The pipeline logs failures, propagates insertion errors, and closes Cassandra connections during shutdown.

## End-to-End Smoke Test

A smoke test was implemented to verify the complete
data ingestion workflow using a real Cassandra instance.

### Test Results

| Metric                            | Result |
| --------------------------------- | -----: |
| Source Records                    |     10 |
| Verified Time-Series Measurements |     20 |
| Verified Metadata Pairs           |     10 |
| Test Status                       | PASSED |

### Run the Smoke Test

```bash
python -m src.smoke_ingestion
```

The test verifies data extraction, transformation,
concurrent insertion, metadata storage, and data
retrieval from Cassandra.
