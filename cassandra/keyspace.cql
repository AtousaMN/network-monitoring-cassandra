create KEYSPACE if not exists network_monitoring
WITH replication = {
    'class':'NetworkTopologyStrategy',
    'datacenter1':1
}
AND durable_writes = true;