# Time-series stores: InfluxDB, QuestDB, or S3 Parquet + Athena

| Criterion | Amazon Timestream for InfluxDB | QuestDB (self-managed) | S3 Parquet + Athena |
|---|---|---|---|
| What it is | Managed InfluxDB 2.x-compatible instances (backups, updates, replication options) | Open-source columnar time-series DB with a SQL interface and fast ingestion | Files plus a serverless SQL engine |
| AWS hosting | Managed service | EC2 (or ECS on EC2) with EBS gp3. EFS/NFS isn't on QuestDB's supported-filesystem list (it relies on mmap), so avoid Fargate+EFS | Fully serverless |
| Live use | Dashboards, recent-window queries, monitoring | Live analytics, fast as-of queries over ticks | Not for live decisions (seconds of latency) |
| Backtests | Weak for large historical scans | Good for interactive research | **Best for bulk history** and cheap storage |
| Ops burden | Low–medium (instance sizing) | High (patching, backups, HA, disk) | Low |
| Cost shape | Always-on instance | Always-on instance plus EBS | Pay per GB stored and scanned |

## Recommendation
- **S3 Parquet is the system of record** for historical market data. It's cheap and durable, and feeds Athena, Spark, pandas and LEAN converters.
- **Add one time-series database only for a concrete need:**
  - Grafana dashboards or low-latency recent-window queries: Timestream for InfluxDB, which keeps ops low.
  - Interactive tick research with SQL and as-of joins: QuestDB on EC2.
- **Never make order decisions depend on a remote database round-trip** when the bot can keep the needed window in memory, for example in indicator and rolling windows.

## Design notes
- **Write paths:** have the capture service, or a Kinesis consumer, write to the database. The trading bot shouldn't do it. Use batch line-protocol or ILP writes.
- **Retention:** keep the hot window in the database (say 30–90 days) and full history in S3.
- **Backups:** turn on Timestream for InfluxDB automated backups. For QuestDB, take EBS snapshots on a schedule with AWS Backup, and test restores.
- **Security:** keep the database private; reach it through the VPC or an SSM port-forward. Store its credentials in Secrets Manager.
