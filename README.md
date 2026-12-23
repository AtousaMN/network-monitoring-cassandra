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

![Data Generation](docs/images/data_generation.png)

### Dataset Preview

![Dataset Preview](docs/images/dataset_preview.png)
