use network_monitoring;

-- Q1: Time-series metrics with overlapping time buckets
CREATE TABLE if not exists metrics_by_resource_window (
    resource text,
    window_start date,
    collected_at TIMESTAMP,
    metric_name TEXT,
    value double,
    PRIMARY KEY (
        (resource , window_start),
        collected_at,
        metric_name
    )
)
WITH CLUSTERING ORDER BY (
    collected_at ASC,
    metric_name ASC
)
AND default_time_to_live = 31536000
AND gc_grace_seconds = 864000
AND compaction = {
    'class': 'TimeWindowCompactionStrategy',
    'compaction_window_unit': 'DAYS',
    'compaction_window_size': '14'
};
-- Q2: Available metrics for each network resource
CREATE TABLE if not exists metric_names_by_resource (
    resource TEXT,
    metric_name TEXT,

    PRIMARY KEY (
        (resource),
        metric_name
    )
)
WITH CLUSTERING ORDER BY (
    metric_name ASC
)
AND default_time_to_live = 0;