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
