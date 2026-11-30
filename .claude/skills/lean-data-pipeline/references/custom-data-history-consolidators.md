# LEAN data pipeline: Custom data, history requests, consolidators

> Verified against the LEAN working tree (October 2026). Paths are repo-relative; line numbers may drift, so re-check before quoting.

## 7. Custom data

## 7.1 Required implementation pattern

A user-defined type derives from `BaseData` and normally implements:

```csharp
public override SubscriptionDataSource GetSource(
    SubscriptionDataConfig config,
    DateTime date,
    bool isLiveMode);

public override BaseData Reader(
    SubscriptionDataConfig config,
    string line,
    DateTime date,
    bool isLiveMode);
```

The source method chooses a date-specific source. The reader converts one source record into a typed `BaseData` instance.

The `isLiveMode` argument allows the same type to choose different sources in backtesting and live trading.

## 7.2 Backtest custom data

In backtesting:

```text
BaseData.GetSource
  -> SubscriptionDataSource
  -> source reader
  -> BaseData.Reader
  -> SubscriptionDataReader
  -> standard enumerator configuration
  -> Synchronizer
  -> OnData
```

Relevant files:

- `Engine/DataFeeds/SubscriptionDataReader.cs`
- `Engine/DataFeeds/Enumerators/Factories/SubscriptionDataReaderSubscriptionEnumeratorFactory.cs`
- `Common/Data/BaseData.cs`

## 7.3 Live custom data

For a REST/polling source:

```text
BaseData.GetSource(isLiveMode: true)
  -> SubscriptionDataSource with REST transport
  -> LiveCustomDataSubscriptionEnumeratorFactory
  -> poll source
  -> BaseData.Reader
  -> live synchronization
  -> OnData
```

Relevant files:

- `Engine/DataFeeds/Enumerators/Factories/LiveCustomDataSubscriptionEnumeratorFactory.cs`
- `Engine/DataFeeds/LiveTradingDataFeed.cs`

If the custom data is delivered by a brokerage queue instead, the queue-handler path is used instead of the REST poller.

## 7.4 Verified C# examples

Examples that exist in `Algorithm.CSharp` include:

| Example | Demonstrates |
|---|---|
| `Algorithm.CSharp/CustomDataBitcoinAlgorithm.cs` | A custom `Bitcoin : BaseData` type |
| `Algorithm.CSharp/CustomDataObjectStoreRegressionAlgorithm.cs` | Object-store-backed custom data |
| `Algorithm.CSharp/CustomDataZipFileRegressionAlgorithm.cs` | Zip-file custom data |
| `Algorithm.CSharp/CustomDataWorksWithDifferentExchangesRegressionAlgorithm.cs` | Custom data with exchange differences |
| `Algorithm.CSharp/CustomDataNIFTYAlgorithm.cs` | Multiple custom data types |
| `Algorithm.CSharp/LiveFeaturesAlgorithm.cs` | A live-capable custom data example |
| `Algorithm.CSharp/BybitCustomDataCryptoRegressionAlgorithm.cs` | Custom crypto source |
| `Algorithm.CSharp/CustomDataUsingMapFileRegressionAlgorithm.cs` | Map-file-aware custom data |

The file names and `BaseData` overrides were verified by searching the repository.

---

## 8. History requests

## 8.1 `HistoryProviderManager`

`HistoryProviderManager` is the coordinating provider. It manages the configured history-provider chain and selects/delegates history requests.

- `Engine/HistoricalData/HistoryProviderManager.cs`

It is used by algorithm history, warm-up, indicator history, and related engine services.

## 8.2 `SubscriptionDataReaderHistoryProvider`

This provider obtains history using the subscription-data reader path.

- `Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs`

It is the natural backtesting provider because it can construct subscription readers from the same data definitions used by the file-system feed.

Conceptually:

```text
History request
  -> SubscriptionDataReaderHistoryProvider
  -> SubscriptionDataReader / enumerator factory
  -> BaseData.GetSource
  -> BaseData.Reader
  -> history result
```

## 8.3 `BrokerageHistoryProvider`

This provider delegates history to a brokerage/data provider.

- `Engine/HistoricalData/BrokerageHistoryProvider.cs`

It is relevant in live mode where the brokerage can supply historical bars/ticks. Availability and supported resolutions depend on the brokerage implementation.

## 8.4 Backtest versus live

Typical behavior:

| Mode | Primary history source |
|---|---|
| Backtest | Subscription-data reader over local/provider-backed data |
| Live | Brokerage history when available, with configured provider/fallback behavior |

The exact provider order is configured through the setup/history-provider composition, so the repository does not justify claiming one universal provider order for every deployment.

Tests:

- `Tests/Engine/HistoricalData/HistoryProviderManagerTests.cs`
- `Tests/Engine/HistoricalData/SubscriptionDataReaderHistoryProviderTests.cs`

---

## 9. Consolidators

Consolidators live under:

- `Common/Data/Consolidators`

They transform input data into a different period or bar type and expose data through the consolidator interfaces/events.

Examples include trade-bar, quote-bar, tick, renko, and time/period consolidators.

Algorithm-facing attachment is implemented through subscription/consolidator management in:

- `Algorithm/QCAlgorithm.cs`
- `Common/Data/SubscriptionManager.cs`
- `Common/Data/Consolidators`
- `Tests/Algorithm/AlgorithmResolveConsolidatorTests.cs`
- `Tests/Algorithm/AlgorithmSubscriptionManagerRemoveConsolidatorTests.cs`

The usual lifecycle is:

```text
subscription data
  -> consolidator.Update(...)
  -> DataConsolidated event
```

A consolidator attached through the algorithm’s subscription manager is removed when the subscription/security is removed, subject to the manager’s ownership and removal rules.

Do not confuse:

1. algorithm-attached consolidators in `Common/Data/Consolidators`;
2. feed-level aggregation used to construct requested live bars in `AggregationManager` and tick aggregators.

They solve related but distinct problems.
