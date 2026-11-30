# LEAN data pipeline: Backtest vs live comparison, where to change things, cautions

> Verified against the LEAN working tree (October 2026). Paths are repo-relative; line numbers may drift, so re-check before quoting.

## 10. Backtesting and live comparison

| Concern | Backtest | Live |
|---|---|---|
| Feed | `FileSystemDataFeed` | `LiveTradingDataFeed` |
| Producer | `SubscriptionDataReader` | `IDataQueueHandler`, live custom pollers |
| Source | Local/provider-backed files | Brokerage stream, REST, or other live provider |
| Clock | Backtest frontier from data | Real-time/live frontier |
| Synchronizer | `Synchronizer` | `LiveSynchronizer` |
| Warm-up | File enumerators | History provider and/or file enumerators |
| Aggregation | Reader/enumerator aggregation as required | Queue data plus aggregation manager/tick aggregators |
| Custom data | `GetSource` + `Reader` | Same methods, with `isLiveMode == true` |
| Removal | Feed subscription disposal | Queue unsubscribe or custom exchange removal |

Primary files:

- `Engine/DataFeeds/FileSystemDataFeed.cs`
- `Engine/DataFeeds/LiveTradingDataFeed.cs`
- `Engine/DataFeeds/Synchronizer.cs`
- `Engine/DataFeeds/LiveSynchronizer.cs`

---

## 11. Where to change things

| Goal | Main change | Relevant files |
|---|---|---|
| Add a new live streaming source | Implement `IDataQueueHandler`; provide `Subscribe`, `Unsubscribe`, `SetJob`, `IsConnected` | `Common/Interfaces/IDataQueueHandler.cs`; existing implementations under brokerage/data-feed projects |
| Make the source support live universe selection | Implement the applicable universe-provider contract, where required by the provider | `Common/Interfaces/IDataQueueUniverseProvider.cs`; `Engine/DataFeeds/UniverseSelection.cs` |
| Register a live handler | Add its type name to the environment’s `data-queue-handler` configuration | `Launcher/config.json`; `Engine/DataFeeds/DataQueueHandlerManager.cs` |
| Change the paper live data source | Change the `live-paper` `data-queue-handler` entry | `Launcher/config.json` |
| Change the data root | Change `data-folder` | `Launcher/config.json` |
| Change data path conventions | Modify or extend `LeanData` path construction | `Common/Util/LeanData.cs` |
| Add a custom data format | Derive from `BaseData`; implement `GetSource` and `Reader` | `Common/Data/BaseData.cs`; examples under `Algorithm.CSharp/CustomData*.cs` |
| Add a REST custom source | Return a REST `SubscriptionDataSource` and use a compatible `FileFormat` | `Common/Data/SubscriptionDataSource.cs`; `Engine/DataFeeds/Enumerators/Factories/LiveCustomDataSubscriptionEnumeratorFactory.cs` |
| Change file/source acquisition | Modify the provider or source reader | `Common/Interfaces/IDataProvider.cs`; `Engine/DataFeeds/SubscriptionDataSourceReader.cs` |
| Change caching | Modify/select the cache provider | `Common/Interfaces/IDataCacheProvider.cs`; `Engine/DataFeeds/ZipDataCacheProvider.cs` |
| Change backtest enumerator composition | Modify the factory/configuration path | `Engine/DataFeeds/Enumerators/Factories/SubscriptionDataReaderSubscriptionEnumeratorFactory.cs`; `Engine/DataFeeds/FileSystemDataFeed.cs` |
| Change fill-forward | Modify the fill-forward enumerator | `Engine/DataFeeds/Enumerators/FillForwardEnumerator.cs`; `Engine/DataFeeds/Enumerators/LiveFillForwardEnumerator.cs` |
| Change exchange-hours behavior | Modify market-hours data or the hour-aware enumerators | `Common/Securities/SecurityExchangeHours.cs`; `Data/market-hours/market-hours-database.json`; `Engine/DataFeeds/Enumerators/SubscriptionFilterEnumerator.cs`; `Engine/DataFeeds/Enumerators/FillForwardEnumerator.cs` |
| Change time-zone conversion | Modify the offset provider | `Common/TimeZoneOffsetProvider.cs` |
| Change live aggregation | Implement `IDataAggregator` (or subclass `AggregationManager` and override `GetConsolidator`) and set `data-aggregator` in config | `Engine/DataFeeds/AggregationManager.cs`; `Common/Data/IDataAggregator.cs`; `Common/Data/Consolidators/` |
| Change subscription lifecycle | Modify manager add/remove logic | `Engine/DataFeeds/DataManager.cs`; `Common/Data/SubscriptionManager.cs` |
| Change synchronization | Modify backtest/live synchronizers | `Engine/DataFeeds/Synchronizer.cs`; `Engine/DataFeeds/LiveSynchronizer.cs` |
| Change slice construction | Modify time-slice creation | `Engine/DataFeeds/TimeSliceFactory.cs`; `Engine/DataFeeds/TimeSlice.cs` |
| Change algorithm delivery | Modify engine algorithm loop | `Engine/AlgorithmManager.cs` |
| Add/change history source | Implement or compose an `IHistoryProvider` | `Common/Interfaces/IHistoryProvider.cs`; `Engine/HistoricalData/HistoryProviderManager.cs`; `Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs`; `Engine/HistoricalData/BrokerageHistoryProvider.cs` |
| Add a consolidator | Add it under the common consolidator namespace and attach it through subscription management | `Common/Data/Consolidators`; `Common/Data/SubscriptionManager.cs` |
| Change live warm-up limits | Change the configured look-back setting | `Launcher/config.json`; `Engine/DataFeeds/LiveTradingDataFeed.cs` |

---

## 12. Important implementation cautions

1. **The queue handler is not the only live source.**  
   Live custom data can use polling enumerators created by `LiveCustomDataSubscriptionEnumeratorFactory`.

2. **The exact enumerator stack is configuration-dependent.**  
   Requested resolution, tick type, fill-forward, exchange hours, data type, and provider-native resolution affect which wrappers are present.

3. **`SubscriptionDataSource` describes acquisition; `BaseData.Reader` parses records.**  
   These responsibilities are separate.

4. **Warm-up is not identical to ordinary live streaming.**  
   `LiveTradingDataFeed` inherits file-based enumerator construction and can use history providers and/or local data during warm-up.

5. **The paper brokerage is a configured environment, not a separate feed architecture.**  
   The `live-paper` environment uses `PaperBrokerage` for trading and `LiveDataQueue` for data in the repository launcher configuration.

6. **Universe subscriptions are managed by the same `DataManager` lifecycle, but have additional timing and selection behavior.**

7. **Algorithm consolidators and feed aggregation are different layers.**  
   Consolidators are commonly attached by user code; feed aggregation creates the data required by a subscription before synchronization.
