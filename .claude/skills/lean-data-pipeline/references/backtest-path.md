# LEAN data pipeline: Backtesting data path

> Verified against the LEAN working tree (October 2026). Paths are repo-relative; line numbers may drift, so re-check before quoting.

## 4. Backtesting data path

## 4.1 Feed initialization

`FileSystemDataFeed.Initialize` receives:

- algorithm
- job
- result handler
- map-file provider
- factor-file provider
- data provider
- subscription manager
- time provider
- channel provider

It creates:

1. a `ZipDataCacheProvider`;
2. a `SubscriptionDataReaderSubscriptionEnumeratorFactory`;
3. a market-hours database loaded from the data folder.

- `Engine/DataFeeds/FileSystemDataFeed.cs:55-91`

The factory is:

- `Engine/DataFeeds/Enumerators/Factories/SubscriptionDataReaderSubscriptionEnumeratorFactory.cs`

## 4.2 Creating the file enumerator

For a normal request:

```text
FileSystemDataFeed.CreateSubscription
  -> CreateEnumerator
  -> CreateDataEnumerator
  -> SubscriptionDataReaderSubscriptionEnumeratorFactory.CreateEnumerator
  -> ConfigureEnumerator
```

- `Engine/DataFeeds/FileSystemDataFeed.cs:94-119`

Universe requests use a separate `CreateUniverseEnumerator` path.

## 4.3 Data-folder configuration and path conventions

The launcher configures the root data folder as:

```json
"data-folder": "../../../Data/"
```

- `Launcher/config.json`

LEAN path construction is centralized in:

- `Common/Util/LeanData.cs`

`LeanData` contains the conventions for security type, market, symbol, resolution, tick type, and date-based paths. It also contains validation and daily-data decisions used by subscription creation.

Examples of repository data paths include the `Data/` tree:

```text
Data/
  equity/
  forex/
  cfd/
  future/
  option/
  index/
  crypto/
  custom/
```

The precise available directories and files are deployment/data-package dependent; `LeanData` is the authoritative path-construction code rather than this summary.

Zip handling is integrated through:

- `ZipDataCacheProvider`
- `SubscriptionDataSourceReader`
- `SubscriptionDataReader`

## 4.4 `SubscriptionDataReader`

`SubscriptionDataReader` reads a source and produces `BaseData` objects.

- `Engine/DataFeeds/SubscriptionDataReader.cs`

The factory and reader use:

1. `BaseData.GetSource(...)` to obtain a `SubscriptionDataSource`;
2. the source reader/provider to open the source;
3. `BaseData.Reader(...)` to parse individual records.

`BaseData.GetSource` and `BaseData.Reader` are therefore the extension points for custom formats.

## 4.5 Enumerator stack

The exact stack depends on security type, resolution, configuration, and mode. The repository contains the following relevant enumerators and factories.

### Source and parsing

- `Engine/DataFeeds/SubscriptionDataReader.cs`
- `Engine/DataFeeds/SubscriptionDataSourceReader.cs`
- `Engine/DataFeeds/Enumerators/Factories/SubscriptionDataReaderSubscriptionEnumeratorFactory.cs`

Role: acquire source data and parse records into `BaseData`.

### Filtering

- `Engine/DataFeeds/Enumerators/SubscriptionFilterEnumerator.cs`

Role: apply subscription-specific filtering.

`FileSystemDataFeed` also uses `FilterEnumerator<BaseData>` directly for warm-up boundaries.

- `Engine/DataFeeds/FileSystemDataFeed.cs`

### Fill-forward

- `Engine/DataFeeds/Enumerators/FillForwardEnumerator.cs`
- `Engine/DataFeeds/Enumerators/LiveFillForwardEnumerator.cs`

Role: synthesize points when configured fill-forward rules require continuity.

### Exchange-hours handling

There is no dedicated "exchange hours enumerator". Exchange hours are consulted inside several enumerators:

- `Engine/DataFeeds/Enumerators/SubscriptionFilterEnumerator.cs` (filters data outside market hours / extended hours)
- `Engine/DataFeeds/Enumerators/FillForwardEnumerator.cs` and `Engine/DataFeeds/Enumerators/LiveFillForwardEnumerator.cs` (only fill forward while the exchange is open)
- `Engine/DataFeeds/Enumerators/StrictDailyEndTimesEnumerator.cs` (daily bar end-time alignment)
- `Common/Securities/SecurityExchangeHours.cs` (the market-hours model itself)

### Time-zone handling

- `Common/TimeZoneOffsetProvider.cs` (converts between data/exchange time zone and UTC, handling DST offset changes)
- Used by `Engine/DataFeeds/Subscription.cs`, `Engine/DataFeeds/SubscriptionData.cs`, `Engine/DataFeeds/SubscriptionUtils.cs`, and `Engine/DataFeeds/Enumerators/FrontierAwareEnumerator.cs`

Role: apply source/data-time-zone and exchange/algorithm-time-zone conversions, including offset changes.

### Aggregation and bar construction

- `Engine/DataFeeds/AggregationManager.cs` (live: builds a consolidator per subscription via `GetConsolidator` at line 146, wrapped in a `ScannableEnumerator`)
- `Engine/DataFeeds/Enumerators/ScannableEnumerator.cs` (pulls consolidated bars out of a consolidator as time advances)
- `Common/Data/IDataAggregator.cs`
- `Common/Data/Consolidators/*` (e.g. `MarketHourAwareConsolidator.cs`, `TickConsolidator.cs`, `TickQuoteBarConsolidator.cs`)
- `Engine/DataFeeds/Enumerators/BaseDataCollectionAggregatorEnumerator.cs` (groups same-time points, e.g. universe data, into collections)

Role: aggregate lower-level input into the requested bar representation when required. In backtests, data on disk is usually already at the requested resolution, so aggregation is mainly a live-trading concern.

The configured default aggregator is:

```json
"data-aggregator": "QuantConnect.Lean.Engine.DataFeeds.AggregationManager"
```

- `Launcher/config.json`

### Synchronization

- `Engine/DataFeeds/Synchronizer.cs`
- `Engine/DataFeeds/SubscriptionSynchronizer.cs`

Role: merge subscriptions and emit a coherent chronological stream.

## 4.6 Backtest warm-up

During algorithm warm-up, `FileSystemDataFeed.CreateSubscription` creates:

1. a warm-up request ending at the algorithm start;
2. a normal request beginning around the warm-up pivot;
3. filters preventing future data from entering warm-up;
4. filters preventing pre-start data from leaking into the normal stream.

- `Engine/DataFeeds/FileSystemDataFeed.cs:121-180`

The implementation uses `LastPointTracker` to avoid gaps or duplicated fill-forward state across the warm-up/normal boundary.

## 4.7 Synchronization and `OnData`

The backtest runtime sequence is:

```text
subscription enumerators
  -> Synchronizer
  -> TimeSliceFactory
  -> TimeSlice
  -> AlgorithmManager
  -> Slice
  -> QCAlgorithm.OnData(...)
```

Files:

- `Engine/DataFeeds/Synchronizer.cs`
- `Engine/DataFeeds/TimeSliceFactory.cs`
- `Engine/DataFeeds/TimeSlice.cs`
- `Engine/AlgorithmManager.cs`
- `Common/Data/Slice.cs`
