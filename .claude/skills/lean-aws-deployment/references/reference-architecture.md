# Reference architecture: LEAN or a custom bot on AWS

## Design principle: three planes
Keep the trading-critical path small and isolated. Everything else is asynchronous and can fail without affecting orders.

| Plane | Purpose | Typical AWS services | Failure tolerance |
|---|---|---|---|
| **Trading (critical)** | Market data → signal → risk → order → fills → state | One ECS Fargate service per strategy/account (desired count 1), Secrets Manager, NAT gateway with Elastic IP | Must fail safe: stop trading, cancel or keep orders by policy, alert |
| **Capture and state (important)** | Raw ticks/klines, order and fill journal, state snapshots | Kinesis Data Streams or Amazon Data Firehose, S3, DynamoDB/DocumentDB/ElastiCache | Must not block trading; replayable |
| **Research and backtest (offline)** | Curated data lake, backtests, optimization, reports | S3 (raw/curated/LEAN zones), Glue Data Catalog, Athena, ECS Fargate tasks or AWS Batch, Step Functions | Retryable batch work |

```mermaid
flowchart LR
  subgraph Trading[Trading plane: private subnets]
    WS[Binance websocket] --> BOT[LEAN live task or custom bot on Fargate]
    BOT -->|REST orders via NAT EIP| BX[Binance API]
    SM[(Secrets Manager)] -. keys at start .-> BOT
  end
  BOT -->|fire-and-forget events| KDS[Kinesis / Firehose]
  BOT -->|snapshots, journal| ST[(DynamoDB / DocumentDB / ElastiCache)]
  CAP[Capture service on Fargate] --> KDS
  KDS --> RAW[(S3 raw Parquet)]
  RAW --> ETL[Glue or Fargate ETL] --> CUR[(S3 curated Parquet)]
  CUR --> ATH[Athena]
  CUR --> CONV[LEAN format converter] --> LD[(S3 LEAN data zone)]
  LD --> BT[Backtest jobs: Fargate / Batch via Step Functions]
  BOT --> CW[CloudWatch logs, metrics, alarms] --> SNS[SNS / chat alerts]
```

## Key decisions and default recommendations
| Decision | Default | Change it when |
|---|---|---|
| Live runtime | ECS Fargate service, one task per strategy/account | You need GPUs or local NVMe, or a sustained, steady load makes reserved EC2 cheaper |
| Capture | Separate capture service, not inside the trading process | The bot is the only consumer and drops are acceptable |
| Raw data format | Parquet in S3, partitioned by `exchange/stream/symbol/date` | — |
| Backtest data | Convert curated Parquet to LEAN zip format (LEAN as-is), or keep Parquet (custom bot) | You write a custom LEAN data provider or reader |
| Live state | Exchange plus a journal (DynamoDB or S3) plus optional snapshots | Cross-service reads need low latency (add ElastiCache) |
| Order triggering | Inside the long-running bot | Signals come from slow, external, or scheduled sources (Lambda/SQS can fit, see compute and eventing) |
| IaC | C# AWS CDK, separate stacks per lifecycle | — |

## Environments
`dev` (Binance testnet or LEAN paper), `staging` (testnet or tiny capital, production-like), `prod`. Use separate AWS accounts where possible and separate Binance keys per environment. Never share prod keys with CI.

## Questions to settle before designing
- What latency do you actually need? A kline strategy on 1-minute bars rarely needs single-digit-millisecond infrastructure. Match AWS Region proximity and design to that need.
- How many symbols and streams, and what message rate? This drives Kinesis shards and Firehose throughput, Parquet file sizes and storage cost.
- Is a missed bar or tick acceptable? This decides whether capture needs buffering and replay or best-effort delivery.
- Do you need backtest/live parity? If so, the same consolidation and indicator code must run in both modes (LEAN's main strength, see build vs reuse).
