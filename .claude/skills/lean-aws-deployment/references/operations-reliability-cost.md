# Operations: observability, reliability, recovery and cost

## Observability
- **Logs:** write structured JSON to stdout. ECS ships it to CloudWatch Logs through the awslogs driver; use FireLens if you need routing.
  - LEAN's logging is pluggable through `log-handler` (`Launcher/config.json:35`, `Logging/ILogHandler.cs:25`).
  - Prefer stdout plus a log-group retention policy over a custom database log handler, unless you need queryable audit logs.
- **Metrics:** publish them with CloudWatch Embedded Metric Format, or OpenTelemetry/ADOT. Key metrics:
  - market-data lag: now minus the last exchange event time, per stream
  - websocket reconnects
  - order acknowledgment latency
  - order rejects
  - unknown-status orders
  - reconciliation differences
  - position notional and drawdown
  - remaining API rate-limit headroom
  - capture records per minute and gaps
- **Alarms:** route them through SNS to email, chat or a pager.
  - Page on stale data, the bot not running, a reconciliation mismatch, or a breached daily loss limit.
  - Send warnings for reconnect bursts and capture lag.

## Reliability safeguards
- **Kill switch:** a flag in SSM or AppConfig, or DynamoDB, that the bot checks before every order. Optionally also an "emergency flatten" runbook. Test it regularly.
- **Single-writer lease:** a DynamoDB conditional lease, so only one bot instance per account can trade.
- **Exchange-side protection:** where supported, place protective stop orders on the exchange, so they still work when the bot is down.
- **Startup sequence:**
  1. Acquire the lease.
  2. Load the state snapshot.
  3. Reconcile with the exchange (cash, positions, open orders).
  4. Warm up indicators from history.
  5. Enable trading.
- **Timeouts and unknown orders:** after a timeout, mark the order as unknown and query it by client order ID. Never resend blindly.
- **Clock:** use exchange timestamps for bar logic. Monitor clock skew, because signed requests have a receive window.
- **Rate limits:** honor exchange weight headers and back off. Batch REST calls.

## Recovery and DR
- **Durable state:** journal and snapshots in versioned S3 and/or DynamoDB with PITR. Rebuild ephemeral state from the exchange and the journal.
- **RTO/RPO:** define them per plane. Trading usually means minutes of RTO and an RPO of zero lost order records. Capture tolerates gaps that are later backfilled.
- **Drills:** kill the task during an open order, rotate the key, run an AZ outage drill, and restore DynamoDB/S3 to a point in time.

## Cost drivers to watch (check current pricing pages)
- **Always-on charges:**
  - Fargate vCPU and memory hours for the live services.
  - NAT gateway hours and data processing.
  - Interface VPC endpoints.
  - DocumentDB, ElastiCache, Timestream or EC2 databases.
- **Volume-driven charges:**
  - Kinesis shards or throughput, and Firehose volume and format conversion.
  - S3 requests from many small files.
  - Athena bytes scanned (cut this with partitioning and Parquet).
  - CloudWatch log ingestion, retention and custom metrics.
  - Cross-AZ and internet data transfer.
- **Controls:**
  - AWS Budgets alerts and cost-allocation tags per environment and strategy.
  - Lifecycle rules: raw data to Infrequent Access or Glacier tiers.
  - Fargate Spot for backtests.
  - Scheduled teardown of dev.
