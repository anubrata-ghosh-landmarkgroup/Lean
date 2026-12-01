# Market data lake: Binance capture to S3 Parquet, then backtests

## Pipeline
```mermaid
flowchart LR
  B[Binance websocket: trades, aggTrades, klines, depth] --> C[Capture service: Fargate, own task]
  C -->|JSON records| F[Firehose with Parquet conversion] --> R[(S3 raw/)]
  C -.->|or: write Parquet directly, Parquet.Net / ParquetSharp| R
  REST[Binance REST / public bulk archives backfill] --> R
  R --> Q[Quality job: dedupe, gaps, ordering] --> CU[(S3 curated/)]
  CU --> A[Athena + Glue Data Catalog]
  CU --> L[LEAN converter: LeanDataWriter] --> LD[(S3 lean-data/crypto/binance/...)]
  LD --> BT[Backtest tasks]
```

## Capture service design
- **Keep capture separate from the trading bot** (its own task), so a crash or backpressure in capture can't affect orders.
- **Record both timestamps:** the exchange event time and the local receive time. Also keep the exchange's sequence or trade IDs, which drive deduplication and gap detection.
- **Planned disconnects:** a single Binance spot stream connection is valid for at most 24 hours (see the Binance general websocket docs). Plan for scheduled reconnects, and overlap a new connection before dropping the old one if gaps are unacceptable.
- **Reconnect and backfill:** reconnect with backoff, resubscribe, and detect gaps from IDs or time. Backfill gaps from REST. For klines, store only closed klines (or keep both, flagged).
- **Batch writes:** buffer locally and flush in batches. Each Kinesis/Firehose request has a size and rate limit (see the service quotas).
- **Prefer exchange bulk files for history:** when official historical files are available, use them for history and keep live capture for recent data.

## Parquet layout
```text
s3://<lake>/raw/exchange=binance/stream=trade/symbol=BTCUSDT/date=2026-12-01/part-....parquet
s3://<lake>/curated/exchange=binance/stream=kline_1m/symbol=BTCUSDT/date=2026-12-01/....parquet
```
- **File sizes:** aim for tens to hundreds of MB per file. Many tiny files hurt both Athena performance and cost, so compact them with a daily job.
- **Columns:** use explicit types, such as decimals or scaled integers for price and quantity, and UTC timestamps with explicit precision. Store the schema in the Glue Data Catalog and version it.
- **Firehose conversion:** Firehose can convert JSON to Parquet using a Glue table schema. Input must be one JSON document per record, not arrays. Its buffering adds seconds to minutes of delay.
- **Writing Parquet yourself:** gives control over file size and schema, but you own flushing and crash recovery.

## Making it usable for LEAN backtests
- **The LEAN format:** LEAN reads zipped CSV in its own layout, for example `Data/crypto/binance/minute/btcbusd/20221213_trade.zip` and `Data/crypto/binance/hour/btcusdt_trade.zip`.
- **Option A, convert:** turn curated Parquet into LEAN files with a .NET job that uses `LeanDataWriter` (`Common/Data/LeanDataWriter.cs:35`, `Write` at `:123`). It builds paths with `LeanData.GenerateZipFilePath` (`:407`). Copy the results to S3, and sync them to the backtest task's `data-folder`.
- **Option B, read directly:** write a custom `IDataProvider` (`Common/Interfaces/IDataProvider.cs:39`), or custom data (`BaseData.GetSource/Reader`), to read S3 directly. This is more work, and you must preserve LEAN's time-zone and bar-end-time semantics.
- **Option C, custom bot:** replay curated Parquet through your own event loop. Validate parity by comparing signals from LEAN and your bot on the same day of data.

## Data-quality checks
Run these per partition:
- row counts against expected counts
- duplicate trade IDs
- monotonic timestamps
- gaps longer than N seconds
- OHLC sanity (low ≤ open/close ≤ high), zero or negative prices
- symbol renames or delistings

Publish the results as metrics and quarantine failed partitions.
