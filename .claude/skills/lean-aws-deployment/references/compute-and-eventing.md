# Compute and eventing choices

## Compute comparison
| Workload | ECS Fargate | AWS Lambda | EC2 / ECS on EC2 |
|---|---|---|---|
| Long-lived websocket market data | **Best default** | Poor fit: invocations have a maximum timeout, so you'd need to reconnect and resubscribe each time | Good, but you manage hosts |
| Order execution inside the strategy | **Best default** (in-process, lowest moving parts) | Possible for event-triggered orders | Good |
| Scheduled jobs (rebalance, reports, cleanup) | Fine (scheduled tasks) | **Good fit** | Overkill |
| Backtest/optimization fan-out | **Good fit** (also AWS Batch) | Only short, small jobs | Good for large or steady loads |
| Databases (QuestDB) | Not recommended | No | **Best fit** with EBS |

## Lambda for buy and sell orders: when it fits
- **Good fit:** signals are produced elsewhere (TradingView webhook, research job, scheduled rebalance). Lambda validates the request, enforces risk limits, and calls the exchange once.
- **Poor fit:**
  - High-frequency or stateful strategies.
  - Strategies that need the live order book.
  - Logic that depends on in-memory positions.

  Cold starts and invocation overhead add jitter, and each invocation must reload its state.
- **Required safeguards:**
  - **Idempotency:** a deterministic `newClientOrderId` per signal, plus a DynamoDB conditional write before you send the order. Powertools for AWS Lambda (.NET) has an idempotency utility.
  - **Retries:** with async invocations or SQS, a single signal can be delivered more than once. Make the handler idempotent and configure a dead-letter queue (DLQ) or on-failure destination.
  - **Concurrency:** set reserved concurrency (often 1 per account/strategy), or use an SQS FIFO queue with a message group per account, so orders are processed one at a time.
  - **Fixed egress IP:** attach the function to a VPC with NAT gateway plus Elastic IP routing, so the Binance key's IP allowlist still works.
  - **Secrets:** cache Secrets Manager values in the function. The AWS Parameters and Secrets Lambda Extension can do this; don't fetch the secret on every invocation.
  - **Timeouts:** size order-trigger functions for seconds, not minutes: validate, check risk, place one order, record the result. Set the function timeout a little above the slowest expected exchange call, and well below the [current maximum](https://docs.aws.amazon.com/lambda/latest/dg/configuration-timeout.html), which differs between standard functions, Managed Instances and invocation types. Synchronous callers can stop waiting sooner. For SQS, raise the visibility timeout before the function timeout.
  - **Long work:** anything that may run near the limit, or must hold a websocket open, belongs in ECS Fargate, AWS Batch or Step Functions, not one Lambda invocation.

## Eventing building blocks
| Service | Use for | Notes |
|---|---|---|
| EventBridge | Routing domain events (signal-created, order-filled, risk-breach) to many consumers; Scheduler for cron | Not for high-rate tick streams |
| SQS (standard / FIFO) | Work queues, ordered per-account order requests (FIFO message groups) | Visibility timeout, DLQs, deduplication IDs |
| Kinesis Data Streams | High-rate ordered streams (ticks), multiple consumers, replay within retention | Per-shard ordering; capacity mode affects cost |
| Amazon Data Firehose | Buffered delivery to S3, optionally converting JSON to Parquet | Seconds-to-minutes buffering; not for low-latency consumers |
| SNS | Fan-out alerts (email/SMS/chat) | — |

**Rule of thumb:** keep the bot itself synchronous and simple, and publish events after the fact for everything else. Never make an order depend on an EventBridge or Firehose path.
