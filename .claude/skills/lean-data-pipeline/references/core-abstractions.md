# LEAN data pipeline: Overview, core abstractions, subscription lifecycle

> Verified against the LEAN working tree (October 2026). Paths are repo-relative; line numbers may drift, so re-check before quoting.

## 1. Pipeline at a glance

LEAN has two primary market-data feeds:

| Mode | Main feed | Primary source |
|---|---|---|
| Backtesting | `FileSystemDataFeed` | Local files, usually under the configured `data-folder` |
| Live trading | `LiveTradingDataFeed` | An `IDataQueueHandler`, live custom-data pollers, and optionally local historical files during warm-up |

The common high-level flow is:

```text
QCAlgorithm
  -> DataManager / SubscriptionManager
  -> IDataFeed.CreateSubscription(SubscriptionRequest)
  -> Subscription
  -> IEnumerator<BaseData>
  -> Synchronizer / LiveSynchronizer
  -> TimeSlice
  -> AlgorithmManager
  -> QCAlgorithm.OnData(Slice)
```

Primary implementation locations:

- `Engine/DataFeeds/IDataFeed.cs`
- `Engine/DataFeeds/FileSystemDataFeed.cs`
- `Engine/DataFeeds/LiveTradingDataFeed.cs`
- `Engine/DataFeeds/DataManager.cs`
- `Engine/DataFeeds/Synchronizer.cs`
- `Engine/DataFeeds/LiveSynchronizer.cs`
- `Engine/DataFeeds/TimeSlice.cs`
- `Engine/AlgorithmManager.cs`

---

## 2. Core abstractions

## 2.1 `IDataFeed`

`IDataFeed` is the engine-facing abstraction for a market-data feed. It is responsible for initialization, subscription creation/removal, running, and shutdown.

File:

- `Engine/DataFeeds/IDataFeed.cs`

The two main implementations are:

- `FileSystemDataFeed`
  - `Engine/DataFeeds/FileSystemDataFeed.cs`
- `LiveTradingDataFeed`
  - `Engine/DataFeeds/LiveTradingDataFeed.cs`

`LiveTradingDataFeed` derives from `FileSystemDataFeed`, reusing file-based enumerator construction for historical data and warm-up while adding live queue and custom-data behavior.

- `Engine/DataFeeds/LiveTradingDataFeed.cs:38`
- `Engine/DataFeeds/FileSystemDataFeed.cs:38`

## 2.2 `IDataQueueHandler`

`IDataQueueHandler` is the live market-data-provider contract. It is MEF-exported and exposes:

```csharp
IEnumerator<BaseData> Subscribe(
    SubscriptionDataConfig dataConfig,
    EventHandler newDataAvailableHandler);

void Unsubscribe(SubscriptionDataConfig dataConfig);

void SetJob(LiveNodePacket job);

bool IsConnected { get; }
```

It also implements `IDisposable`.

- `Common/Interfaces/IDataQueueHandler.cs:29-56`

The handler is expected to return an enumerator for a subscription. Brokerage- or vendor-specific handlers generally push or expose incoming data through that enumerator and notify the feed when new data is available.

Examples of configured handlers include:

- `QuantConnect.Lean.Engine.DataFeeds.Queues.LiveDataQueue`
- `InteractiveBrokersBrokerage`
- `OandaBrokerage`
- `CoinbaseBrokerage`
- `BinanceBrokerage`
- `BybitBrokerage`

The configured handler names are in:

- `Launcher/config.json`, the live-environment `data-queue-handler` entries

## 2.3 `IDataProvider`

`IDataProvider` abstracts access to data resources. The default provider used by the launcher is configured as:

```json
"data-provider": "QuantConnect.Lean.Engine.DataFeeds.DefaultDataProvider"
```

- `Common/Interfaces/IDataProvider.cs`
- `Launcher/config.json`

`FileSystemDataFeed` receives an `IDataProvider` during initialization and passes it to the subscription enumerator factory.

- `Engine/DataFeeds/FileSystemDataFeed.cs:55-89`

This abstraction allows data to come from local storage, object storage, or another provider without changing the data-feed logic.

## 2.4 `IDataCacheProvider`

`IDataCacheProvider` abstracts caching of downloaded or opened data resources.

- `Common/Interfaces/IDataCacheProvider.cs`

The file-system feed constructs a `ZipDataCacheProvider` around the configured `IDataProvider`:

```csharp
_cacheProvider = new ZipDataCacheProvider(
    dataProvider,
    isDataEphemeral: false);
```

- `Engine/DataFeeds/FileSystemDataFeed.cs:80-83`

The cache provider is supplied to `SubscriptionDataReaderSubscriptionEnumeratorFactory`.

## 2.5 `ISubscriptionDataSourceReader`

`ISubscriptionDataSourceReader` abstracts turning a `SubscriptionDataSource` into a readable stream/enumerator.

- `Engine/DataFeeds/ISubscriptionDataSourceReader.cs`

The repository includes the standard implementation:

- `Engine/DataFeeds/SubscriptionDataSourceReader.cs`

This reader handles source acquisition and format/transport details before `BaseData.Reader(...)` converts records into typed LEAN data.

## 2.6 `BaseData`

`BaseData` is the base class for LEAN data objects.

- `Common/Data/BaseData.cs`

A data type normally supplies:

```csharp
public override SubscriptionDataSource GetSource(
    SubscriptionDataConfig config,
    DateTime date,
    bool isLiveMode)

public override BaseData Reader(
    SubscriptionDataConfig config,
    string line,
    DateTime date,
    bool isLiveMode)
```

`GetSource` selects the source for a date and mode. `Reader` parses an individual record.

Verified examples:

- `Algorithm.CSharp/CustomDataBitcoinAlgorithm.cs`
- `Algorithm.CSharp/CustomDataObjectStoreRegressionAlgorithm.cs`
- `Algorithm.CSharp/CustomDataZipFileRegressionAlgorithm.cs`
- `Algorithm.CSharp/LiveFeaturesAlgorithm.cs`
- `Algorithm.CSharp/CustomDataNIFTYAlgorithm.cs`

## 2.7 `SubscriptionDataConfig`

`SubscriptionDataConfig` describes one typed subscription. It includes the symbol, security type, resolution, tick type, data type, data time zone, exchange time zone, fill-forward settings, extended-hours settings, and related subscription properties.

- `Common/Data/SubscriptionDataConfig.cs`

`SubscriptionDataConfig` instances are held by the algorithm-side subscription manager and are used by the data feed to create enumerators.

Useful extension and collection files:

- `Common/Data/SubscriptionDataConfigExtensions.cs`
- `Common/Data/SubscriptionDataConfigList.cs`

## 2.8 `SubscriptionDataSource`

`SubscriptionDataSource` identifies where and how data is obtained.

Important properties include:

- `Source`
- `Format`
- `TransportMedium`
- `Headers`
- `Sort`

- `Common/Data/SubscriptionDataSource.cs:25-75`

`TransportMedium` distinguishes access mechanisms. The `SubscriptionTransportMedium` enum is defined in `Common/Global.cs:780` with values `LocalFile`, `RemoteFile`, `Rest`, `Streaming`, and `ObjectStore`.

`FileFormat` is defined in:

- `Common/Data/FileFormat.cs`

`SubscriptionDataSource` therefore describes both the source location and the transport/format metadata; it does not itself parse the record.

## 2.9 `Subscription`

A `Subscription` is the runtime object associated with a data-feed subscription. It contains the effective `SubscriptionDataConfig`, the enumerator, subscription requests, and state needed by the synchronizer.

- `Engine/DataFeeds/Subscription.cs`

The feed returns a `Subscription` from `CreateSubscription`.

## 2.10 `SubscriptionRequest`

`SubscriptionRequest` carries the request context needed to create a subscription, including:

- security
- universe, when applicable
- configuration
- start and end times
- whether it is a universe subscription

- `Common/Data/UniverseSelection/SubscriptionRequest.cs`

Universe subscriptions and ordinary security subscriptions are distinguished by `IsUniverseSubscription`.

## 2.11 `IDataFeedSubscriptionManager` and `DataManager`

`IDataFeedSubscriptionManager` exposes the feed-side subscription collection to the feed.

- `Engine/DataFeeds/IDataFeedSubscriptionManager.cs`

`DataManager` coordinates:

1. algorithm subscription APIs;
2. `SubscriptionManager`;
3. universes;
4. security/configuration bookkeeping;
5. calls to `IDataFeed.CreateSubscription`;
6. removal and deferred re-addition.

- `Engine/DataFeeds/DataManager.cs:35-84`

`DataManager` implements:

```text
IAlgorithmSubscriptionManager
IDataFeedSubscriptionManager
IDataManager
```

- `Engine/DataFeeds/DataManager.cs:38`

The ordinary algorithm-facing subscription manager is:

- `Common/Data/SubscriptionManager.cs`

## 2.12 `ISynchronizer`

The synchronizer merges multiple subscription enumerators into a time-ordered stream of slices.

- `Engine/DataFeeds/Synchronizer.cs`
- `Engine/DataFeeds/LiveSynchronizer.cs`

Backtesting uses `Synchronizer`. Live trading uses `LiveSynchronizer`, which additionally coordinates with the real-time clock/frontier and live enumerator availability.

## 2.13 `TimeSlice` and `Slice`

`TimeSlice` is the engine-side representation of all data emitted for one synchronized time step.

- `Engine/DataFeeds/TimeSlice.cs`

`Slice` is the algorithm-facing data container passed to `OnData`.

- `Common/Data/Slice.cs`

The conversion from subscription data into time slices is implemented in:

- `Engine/DataFeeds/TimeSliceFactory.cs`

`AlgorithmManager` receives slices and invokes the algorithm.

- `Engine/AlgorithmManager.cs`

## 2.14 `IHistoryProvider`

`IHistoryProvider` is the history-request abstraction used by algorithms, warm-up, indicators, and other engine components.

- `Common/Interfaces/IHistoryProvider.cs`

The main implementations relevant to this pipeline are:

- `Engine/HistoricalData/HistoryProviderManager.cs`
- `Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs`
- `Engine/HistoricalData/BrokerageHistoryProvider.cs`

---

## 3. Subscription lifecycle

## 3.1 Security/data addition

Calls such as:

```csharp
AddEquity("SPY");
AddForex("EURUSD");
AddFuture(...);
AddData<MyCustomData>(...);
```

are implemented in the algorithm layer and eventually create one or more `SubscriptionDataConfig` objects.

Relevant implementation areas:

- `Algorithm/QCAlgorithm.cs`
- `Common/Data/SubscriptionManager.cs`
- `Common/Data/SubscriptionDataConfig.cs`

The exact overload chain varies by security type and data type. The stable pipeline is:

```text
QCAlgorithm.Add...
  -> security/data subscription setup
  -> SubscriptionDataConfig creation
  -> SubscriptionRequest
  -> DataManager.AddSubscription(...)
  -> IDataFeed.CreateSubscription(...)
  -> Subscription added to feed collection
```

`DataManager` contains the `AddSubscription` implementation and invokes the feed:

- `Engine/DataFeeds/DataManager.cs`, methods `AddSubscription` and `RemoveSubscription`

The feed creates the runtime enumerator and returns a `Subscription`.

## 3.2 Multiple configs per security

One security can have several configs:

- trade data
- quote data
- auxiliary data
- custom data
- different resolutions
- universe-selection data

The `SubscriptionDataConfig` is the unit of data-type/resolution configuration; the security object itself is not the data enumerator.

## 3.3 Universe subscriptions

`DataManager` subscribes to universes through `SubscriptionRequest` objects marked as universe subscriptions.

Universe changes are observed through `UniverseManager.CollectionChanged`.

- `Engine/DataFeeds/DataManager.cs`, constructor and universe collection-change handler

For a newly added universe, `DataManager` obtains its configuration, constructs or obtains the relevant security context, determines start/end times, and adds the corresponding subscription.

Universe-related implementation:

- `Engine/DataFeeds/UniverseSelection.cs`
- `Common/Data/UniverseSelection/SubscriptionRequest.cs`
- `Engine/DataFeeds/DataManager.cs`

Live universe selection is handled by the live feed’s universe-specific path, including live coarse/fundamental or other universe data where the configured data source supports it.

Relevant tests:

- `Tests/Engine/DataFeeds/UniverseSelectionTests.cs`
- `Tests/Engine/DataFeeds/LiveCoarseUniverseTests.cs`

## 3.4 Removal

Removal follows the reverse direction:

```text
QCAlgorithm.Remove...
  -> DataManager.RemoveSubscription(...)
  -> remove request from Subscription
  -> if no remaining requests:
       IDataFeed.RemoveSubscription(subscription)
       remove config from manager
```

`DataManager` explicitly handles pending universe requests when a removal and re-addition collide.

- `Engine/DataFeeds/DataManager.cs`, `RemoveSubscription`, `RemoveSubscriptionInternal`, and pending-universe-request handling

For live subscriptions, `LiveTradingDataFeed.RemoveSubscription` chooses the removal mechanism based on whether the channel provider streams the subscription:

```text
streamed subscription -> IDataQueueHandler.UnsubscribeWithMapping(...)
custom/non-streamed -> BaseDataExchange.RemoveEnumerator(...)
```

- `Engine/DataFeeds/LiveTradingDataFeed.cs:127-141`

The queue handler contract itself exposes `Unsubscribe`.

- `Common/Interfaces/IDataQueueHandler.cs:43`
