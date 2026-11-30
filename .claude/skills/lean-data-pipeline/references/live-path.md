# LEAN data pipeline: Live trading data path and tick sequence

> Verified against the LEAN working tree (October 2026). Paths are repo-relative; line numbers may drift, so re-check before quoting.

## 5. Live trading data path

## 5.1 Initialization

`LiveTradingDataFeed` requires a `LiveNodePacket`.

During initialization it stores:

- algorithm
- live job
- time provider
- data provider
- map/factor providers
- frontier time provider
- channel provider
- live subscription collection

It then:

1. creates the custom-data exchange;
2. resolves the data queue handler;
3. calls `SetJob`;
4. starts the custom-data exchange;
5. calls the base feed initialization.

- `Engine/DataFeeds/LiveTradingDataFeed.cs:52-104`

## 5.2 Resolving the live queue handler

The default implementation is:

```csharp
var result = new DataQueueHandlerManager(_algorithm.Settings);
```

- `Engine/DataFeeds/LiveTradingDataFeed.cs:101` (`_dataQueueHandler = GetDataQueueHandler()`) and `:181-183` (the virtual `GetDataQueueHandler` that creates the manager; override it in a subclass to inject a different handler).

`DataQueueHandlerManager` composes configured handlers and exposes a unified queue-handler interface:

- `SetJob` reads the job's `DataQueueHandler` list (from the `data-queue-handler` config array) and creates each one by type name through `Composer` (`Engine/DataFeeds/DataQueueHandlerManager.cs:175-182`).
- `Subscribe` tries each handler in order and uses the **first one that returns a non-null enumerator** (`Engine/DataFeeds/DataQueueHandlerManager.cs:74-118`). Returning `null` from your handler means "I don't support this symbol", which lets several providers be combined.

- `Engine/DataFeeds/DataQueueHandlerManager.cs`

The launcher configuration uses the `data-queue-handler` setting in each live environment.

- `Launcher/config.json`

The repository’s built-in paper environment is configured as:

```json
"live-paper": {
    "live-mode-brokerage": "PaperBrokerage",
    "data-queue-handler": [
        "QuantConnect.Lean.Engine.DataFeeds.Queues.LiveDataQueue"
    ]
}
```

- `Launcher/config.json`, `live-paper` environment

The exact live environment block should be treated as authoritative because handlers can be overridden or composed by deployment configuration.

## 5.3 Live subscription creation

`LiveTradingDataFeed.CreateSubscription` distinguishes:

```text
universe subscription
  -> CreateUniverseSubscription(request)

ordinary data subscription
  -> CreateDataSubscription(request)
```

- `Engine/DataFeeds/LiveTradingDataFeed.cs:108-125`

Failures are logged and reported to the algorithm as runtime errors.

## 5.4 Queue-backed (streaming) subscriptions: the verified stack

`LiveTradingDataFeed.CreateDataSubscription` (`Engine/DataFeeds/LiveTradingDataFeed.cs:202-294`) first asks `_channelProvider.ShouldStreamSubscription(config)` (line 215):

- **Not streamed** (custom/REST data): built by `LiveCustomDataSubscriptionEnumeratorFactory`, driven by the `_customExchange` (`BaseDataExchange`) thread, and pushed into an `EnqueueableEnumerator` (lines 223-235). See §5.6.
- **Streamed** (market data from a brokerage or data provider): goes through the queue handler (lines 237-253).

For streamed data, the enumerator stack is built bottom-up like this (each line wraps the one above it):

| # | Enumerator | Where | Purpose |
|---|---|---|---|
| 1 | Provider enumerator returned by `IDataQueueHandler.Subscribe` | your handler; typically `IDataAggregator.Add(config, handler)` returns a `ScannableEnumerator` (`Engine/DataFeeds/AggregationManager.cs:59-66`) | Produces bars/ticks at the requested resolution |
| 2 | `LiveSubscriptionEnumerator` | `Engine/DataFeeds/LiveTradingDataFeed.cs:309-311`; `Engine/DataFeeds/Enumerators/LiveSubscriptionEnumerator.cs:54` | Calls `SubscribeWithMapping` on the handler manager; re-subscribes when a symbol is remapped (e.g. ticker change, futures roll) |
| 3 | `LiveAuxiliaryDataSynchronizingEnumerator` (optional) | line 251 | Merges live splits/dividends/delistings/mapping events |
| 4 | `PriceScaleFactorEnumerator` (if prices are adjusted) | line 259 | Applies split/dividend price scaling |
| 5 | `LiveFillForwardEnumerator` (if fill-forward) | line 274 | Emits fill-forward bars when no new data arrives |
| 6 | `FrontierAwareEnumerator` | line 280 | Holds back data whose time is ahead of the feed's frontier (prevents look-ahead) |
| 7 | `SubscriptionFilterEnumerator` (if filtered) | line 285 | Market-hours and user security data filters |
| 8 | warm-up enumerator | `GetWarmupEnumerator`, line 288 | Prepends history-based warm-up data |
| 9 | `SubscriptionDataEnumerator` → `Subscription` | lines 290-292 | Converts to `SubscriptionData` (exchange time ↔ UTC) and wraps it in a `Subscription` |

**How a tick moves (push → pull):**

1. The provider's socket thread receives a tick and calls `_aggregator.Update(tick)` (example: `Engine/DataFeeds/Queues/FakeDataQueue.cs:188`, `:205`).
2. `AggregationManager.Update` (`Engine/DataFeeds/AggregationManager.cs:107`) feeds the tick to the consolidator for each subscription on that symbol. When a bar closes (or immediately, for tick subscriptions), the `ScannableEnumerator` has data and the `newDataAvailableHandler` fires.
3. That handler calls `Subscription.OnNewDataAvailable()` (`Engine/DataFeeds/Subscription.cs:304`), which raises `NewDataAvailable`.
4. `LiveSynchronizer` listens to that event (`Engine/DataFeeds/LiveSynchronizer.cs:69`). `OnSubscriptionNewDataAvailable` sets a `ManualResetEventSlim` (line 234) that wakes the synchronizer loop (lines 103-115). The loop also wakes on scheduled events (line 79) and on a once-per-second timer (`consumer-batching-timeout-ms`, lines 36 and 224).
5. The synchronizer pulls from every subscription up to the current frontier and builds a `TimeSlice` via `TimeSliceFactory.Create` (line 175).
6. `AlgorithmManager` consumes the slices (`foreach (var timeSlice in Stream(...))`, `Engine/AlgorithmManager.cs:191`, which iterates `synchronizer.StreamData` at line 728), updates securities and consolidators, and calls `OnData(Slice)`.

The key design point: **producers push, the algorithm thread pulls**. Provider threads never call into the algorithm. They only make data available and signal. The algorithm thread pulls everything up to "now", so live and backtest share the same `AlgorithmManager` loop.

## 5.5 Exchange and aggregation

Live data must still be reconciled with exchange hours, requested resolution, and algorithm time.

Relevant components:

- `Engine/DataFeeds/BaseDataExchange.cs`
- `Engine/DataFeeds/AggregationManager.cs`
- `Common/Data/IDataAggregator.cs`
- `Engine/DataFeeds/Enumerators/ScannableEnumerator.cs`
- `Common/Data/Consolidators/MarketHourAwareConsolidator.cs` (used by `AggregationManager.GetConsolidator`, `Engine/DataFeeds/AggregationManager.cs:146-153`)
- `Engine/DataFeeds/Enumerators/LiveFillForwardEnumerator.cs`

The exact path depends on the provider’s native data and the requested subscription. For example:

```text
tick input
  -> tick aggregator
  -> requested trade/quote bar
  -> fill-forward/exchange handling
  -> synchronizer
```

The implementation should not be reduced to one universal enumerator chain: providers may return data already aggregated, while other providers return ticks requiring aggregation.

## 5.6 Live custom data

Live custom data does not necessarily come from `IDataQueueHandler`. For REST/polling sources, LEAN uses:

- `Engine/DataFeeds/Enumerators/Factories/LiveCustomDataSubscriptionEnumeratorFactory.cs` (there is no separate `LiveCustomDataSubscriptionEnumerator` class; the factory builds the polling enumerator itself, see the `Rest`/`RemoteFile` handling around lines 148-210)
- `Engine/DataFeeds/Enumerators/RefreshEnumerator.cs` and `Engine/DataFeeds/Enumerators/RateLimitEnumerator.cs` (re-create and throttle the source reader for polling)

The live factory uses `SubscriptionDataSource.TransportMedium` and the custom type’s `GetSource` result to create a polling enumerator.

The custom exchange is started by `LiveTradingDataFeed`:

- `Engine/DataFeeds/LiveTradingDataFeed.cs:88-94`

The exchange manages custom-data enumerators and is used for non-streamed subscriptions during removal:

- `Engine/DataFeeds/BaseDataExchange.cs`
- `Engine/DataFeeds/LiveTradingDataFeed.cs:127-141`

A custom data source using REST should return a `SubscriptionDataSource` with REST transport and the appropriate `FileFormat`; the custom type’s `Reader` parses each returned record.

## 5.7 Live universe selection

Universe subscriptions are created through the live feed’s universe path and managed by `DataManager`.

Relevant files:

- `Engine/DataFeeds/LiveTradingDataFeed.cs`
- `Engine/DataFeeds/DataManager.cs`
- `Engine/DataFeeds/UniverseSelection.cs`
- `Tests/Engine/DataFeeds/LiveCoarseUniverseTests.cs`
- `Tests/Engine/DataFeeds/UniverseSelectionTests.cs`

Universe selection may use queue data, local data, or live custom/polling data depending on the universe configuration and provider.

The repository specifically contains live coarse-universe tests, but the complete universe behavior is deployment- and universe-type-dependent.

## 5.8 Live synchronization and clock

Live synchronization uses:

- `Engine/DataFeeds/LiveSynchronizer.cs`
- `Engine/DataFeeds/SubscriptionFrontierTimeProvider.cs`
- `Engine/DataFeeds/IDataFeedTimeProvider.cs`

`LiveSynchronizer` uses the live clock/frontier rather than simply advancing from the next file record. It must wait for or coordinate available live data while maintaining a coherent algorithm-time frontier.

## 5.9 Live warm-up

`LiveTradingDataFeed` inherits file-based enumerator construction from `FileSystemDataFeed`.

For live warm-up, the feed can combine:

- history-provider data;
- local file data;
- normal live subscriptions.

The configured safety limit is:

```json
"maximum-warmup-history-days-look-back": 5
```

- `Launcher/config.json`

The corresponding setting is read in:

- `Engine/DataFeeds/LiveTradingDataFeed.cs`

The exact fallback chosen depends on history-provider availability, source type, date range, and whether the requested data is available locally. It is therefore not correct to state that every live warm-up always comes from the brokerage or always comes from disk.

---

## 6. Live tick sequence

The following is the normal queue-backed conceptual sequence. Custom REST data follows a different source branch at the producer stage.

```mermaid
sequenceDiagram
    participant Algo as QCAlgorithm
    participant DM as DataManager
    participant LF as LiveTradingDataFeed
    participant M as DataQueueHandlerManager
    participant Q as IDataQueueHandler (brokerage/provider)
    participant Agg as AggregationManager (IDataAggregator)
    participant S as Subscription
    participant LS as LiveSynchronizer
    participant AM as AlgorithmManager

    Algo->>DM: AddEquity / AddData ... (SubscriptionRequest)
    DM->>LF: CreateSubscription(request)
    LF->>M: SubscribeWithMapping(config, handler) via LiveSubscriptionEnumerator
    M->>Q: Subscribe(config, handler) (first handler returning non-null wins)
    Q->>Agg: Add(config, handler) returns ScannableEnumerator
    LF->>S: wrap: aux, price scale, fill-forward, frontier, filter, warm-up

    Note over Q: provider socket thread
    Q->>Agg: Update(tick)
    Agg-->>S: bar ready -> newDataAvailableHandler -> OnNewDataAvailable()
    S-->>LS: NewDataAvailable event -> _newLiveDataEmitted.Set()

    Note over LS,AM: algorithm thread
    LS->>S: pull data up to frontier (MoveNext)
    LS->>AM: TimeSliceFactory.Create(...) -> TimeSlice
    AM->>Algo: OnData(Slice)
```

This diagram describes the architecture represented by:

- `Common/Interfaces/IDataQueueHandler.cs`
- `Engine/DataFeeds/DataQueueHandlerManager.cs`
- `Engine/DataFeeds/Enumerators/LiveSubscriptionEnumerator.cs`
- `Engine/DataFeeds/AggregationManager.cs`
- `Engine/DataFeeds/Subscription.cs`
- `Engine/DataFeeds/LiveSynchronizer.cs`
- `Engine/DataFeeds/TimeSliceFactory.cs`
- `Engine/AlgorithmManager.cs`

A REST custom-data subscription substitutes:

```text
LiveCustomDataSubscriptionEnumeratorFactory
  -> REST polling enumerator
  -> BaseData.Reader
  -> LiveSynchronizer
```

for the queue-handler branch.
