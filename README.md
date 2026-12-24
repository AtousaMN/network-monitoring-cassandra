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
