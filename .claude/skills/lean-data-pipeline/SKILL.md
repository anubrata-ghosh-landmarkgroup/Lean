---
name: lean-data-pipeline
description: 'How market and custom data flows through QuantConnect LEAN, in backtesting and live trading. Use when asking about live data ingestion, IDataQueueHandler, LiveTradingDataFeed, FileSystemDataFeed, subscriptions, SubscriptionDataConfig, DataManager, enumerator stacks, fill-forward, AggregationManager, LiveSynchronizer, Synchronizer, TimeSlice and Slice, how data reaches OnData, the data folder layout, custom data (BaseData GetSource/Reader), history requests, warm-up, or consolidators.'
---

# LEAN Data Pipeline

## When to use
- "How does live data get from the brokerage to `OnData`?"
- "How are backtest data files found and read?"
- "Where would I plug in a new live data vendor?"
- "How do custom data, history requests, warm-up, or consolidators work?"

## Big picture (verified)
```text
QCAlgorithm.AddEquity/AddData → SubscriptionManager / DataManager (Engine/DataFeeds/DataManager.cs)
  → IDataFeed.CreateSubscription(SubscriptionRequest)
      backtest: FileSystemDataFeed  → SubscriptionDataReader → enumerator stack (files on disk via BaseData.GetSource/Reader)
      live:     LiveTradingDataFeed → DataQueueHandlerManager → IDataQueueHandler.Subscribe → IDataAggregator → enumerator stack
  → Subscription → Synchronizer (backtest) / LiveSynchronizer (live) → TimeSliceFactory → TimeSlice
  → AlgorithmManager.Run → OnData(Slice)
```

**Live in one paragraph:** the brokerage or data provider thread calls `IDataAggregator.Update(tick)`. `AggregationManager` consolidates the tick into the requested resolution and signals `Subscription.OnNewDataAvailable`. That wakes `LiveSynchronizer`, and the algorithm thread then *pulls* everything up to the frontier into a `TimeSlice`. In short, providers push and the algorithm thread pulls.

## Procedure
1. Read only the reference that matches the question:
   - [Overview, core abstractions, subscription lifecycle](./references/core-abstractions.md)
   - [Backtesting data path](./references/backtest-path.md): file layout, `LeanData`, enumerators, warm-up.
   - [Live trading data path and tick sequence](./references/live-path.md): handler resolution, the verified 9-layer enumerator stack, push→pull flow, Mermaid sequence diagram.
   - [Custom data, history, consolidators](./references/custom-data-history-consolidators.md)
   - [Backtest vs live comparison and "where to change things"](./references/change-map.md)
2. Confirm the line numbers in source before quoting them.
3. Always state where backtest and live behavior differ.
4. For a working example, search `Algorithm.CSharp/` (e.g. `CustomDataRegressionAlgorithm.cs`, `*WarmUp*`, `*Consolidat*`) and the fake live source `Engine/DataFeeds/Queues/FakeDataQueue.cs`.
5. Only if the user explicitly asks about capturing live data to AWS (S3 Parquet, Kinesis/Firehose) or building a cloud data lake for backtests, also load `lean-aws-deployment` ([market data lake](../lean-aws-deployment/references/market-data-lake.md)).

## Official docs (via `lean-api-docs`)
Writing Algorithms › Securities, Universes, Importing Data, Consolidating Data, Historical Data (incl. Warm Up Periods), Live Trading › Data Providers; LEAN Engine › Data Format (on-disk layout); LEAN Engine › Contributions › Brokerages › Enabling Live Data Streaming (the `IDataQueueHandler` recipe).

## Key config keys
`data-folder`, `data-provider`, `data-queue-handler` (array, per live environment), `data-aggregator`, `history-provider` (array), `consumer-batching-timeout-ms`, all in `Launcher/config.json`.
