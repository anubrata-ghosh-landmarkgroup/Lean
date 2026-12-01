# Proof-of-concept blueprint (C# CDK, Binance, LEAN-based)

This is a staged learning POC, not production. Run every stage in a dev AWS account, against the Binance **testnet** or LEAN paper trading. Each stage ends with explicit exit criteria.

## Stage 0: Decisions and accounts
- Choose a path:
  - LEAN live: LEAN plus the Binance plugin.
  - Custom bot reusing LEAN indicators.
  - Hybrid: LEAN for backtests, custom bot live.
- Create a dev account with a budget alarm. Bootstrap CDK (`cdk bootstrap`). Set up the GitHub OIDC deploy role.
- **Exit:** a written decision record (path, symbols, intervals, latency target, budget).

## Stage 1: Network and platform
- **Stacks:** `NetworkStack` (VPC, one NAT plus EIP, S3/DynamoDB gateway endpoints) and `PlatformStack` (ECR, ECS cluster, log groups).
- **Exit:**
  - `cdk synth` passes, assertion tests pass, and cdk-nag issues are resolved or documented.
  - A test task's public egress IP matches the EIP. Check with a one-off task that calls an IP echo service.

## Stage 2: Containerized LEAN backtest
- **Image:** a multi-stage Release build of LEAN plus your algorithm, with the rendered-config entrypoint (see [Fargate runtime](./fargate-runtime.md)).
- **Data and run:** upload a small LEAN data set (Binance BTCUSDT minute) to S3. Run a backtest task through Step Functions, and write the results to S3.
- **Exit:** the backtest statistics in S3 match a local run of the same commit and data.

## Stage 3: Capture to S3 Parquet
- **Capture service:** a Fargate service subscribes to BTCUSDT trades and 1-minute klines on the testnet or the public market stream, and sends records through Firehose with Parquet conversion (or writes Parquet directly).
- **Catalog and backfill:** create the Glue table and Athena workgroup, and backfill one day from REST or bulk files.
- **Exit:**
  - Athena returns continuous 1-minute klines for 24 hours with no unexplained gaps.
  - The capture-lag metric and its alarm work.
  - Killing the task causes a gap that gets detected and backfilled.

## Stage 4: LEAN data conversion
- **Converter:** a .NET job turns curated Parquet into LEAN files with `LeanDataWriter` (`Common/Data/LeanDataWriter.cs:35`), and the backtest from Stage 2 runs on the captured data.
- **Exit:**
  - Converted minute bars match the Binance klines on OHLCV, within a documented tolerance.
  - The backtest is deterministic across reruns.

## Stage 5: State persistence
- **Storage:** DynamoDB tables for `journal`, `idempotency` and `lease`, plus an S3-backed `LocalObjectStore` subclass or a DynamoDB `IObjectStore` (see [state persistence](./state-persistence.md)).
- **Exit:** a kill-and-restart test restores the strategy state, reconciles against the exchange, and logs differences correctly.

## Stage 6: Paper/testnet live service
- **Bot:**
  - The bot service (LEAN live with the Binance plugin on testnet, or your custom bot) runs with its secrets from Secrets Manager.
  - It runs as a single-writer: desired count 1, no deployment overlap, plus the DynamoDB lease.
  - It has a kill switch.
- **Optional Lambda order path:** an SQS FIFO queue in front of a Lambda that places idempotent orders from external signals (see [compute and eventing](./compute-and-eventing.md)).
- **Exit:**
  - Duplicate signals produce exactly one exchange order.
  - A forced timeout leads to a status query, not a resend.
  - The kill switch blocks new orders within one check interval.
  - Alarms fire for stale data.

## Stage 7: CI/CD and operations
- **Pipeline:** PR checks, immutable images, dev auto-deploy, staging promotion with approval, and a rollback drill.
- **Operations:** a dashboard, alarms and runbooks for key rotation, kill switch, restore and recovery drills.
- **Exit:** a full redeploy from git to dev with no manual console steps, and every runbook executed once.

## Stage 8 (optional): Time-series database
- Add Timestream for InfluxDB or QuestDB only if a dashboard or research workflow needs it (see [time-series stores](./time-series-stores.md)).
- **Exit:** a measured query-latency or research-productivity benefit that justifies the always-on cost.

## Going to production (checklist)
- [ ] Prod keys: withdrawals disabled, IP-restricted, sub-account with limited capital.
- [ ] Loss limits enforced both in the bot and by the exchange position size.
- [ ] Testnet or paper soak for an agreed period with no unexplained reconciliation differences.
- [ ] Backup restore and recovery drills documented.
- [ ] Budget and cost alarms.
- [ ] Legal and tax review for your jurisdiction and the exchange terms.
