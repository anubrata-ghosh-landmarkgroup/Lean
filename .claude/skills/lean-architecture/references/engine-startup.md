# LEAN architecture: Engine startup, Composer, handlers, and config environments

> Verified against the LEAN working tree (October 2026). Paths are repo-relative; line numbers may drift, so re-check before quoting.

## 2. Engine startup sequence

### 2.1 Entry point and configuration

1. **Process entry**
   * `Launcher/Program.cs:47` — `Program.Main(string[] args)`.

2. **Argument/configuration initialization**
   * `Launcher/Program.cs` initializes command-line arguments and configuration.
   * `Configuration/LeanArgumentParser.cs:67` declares the `composer-dll-directory` option.
   * Configuration values are accessed through `Config.Get(...)` in `Configuration/Config.cs`.

3. **Composer initialization**
   * `Common/Util/Composer.cs:38` — `Composer`.
   * `Composer` determines the assembly directory at `Common/Util/Composer.cs:62-63`, including the optional `composer-dll-directory` configuration key.

4. **System handler creation**
   * `Launcher/Program.cs:31` stores `LeanEngineSystemHandlers`.
   * The system aggregate contains handlers needed for the LEAN process as a whole, including logging, messaging, API access, job queue, and map/factor/data-related services.
   * The concrete classes are selected from configuration through `Composer`.

5. **Algorithm handler creation**
   * `Launcher/Program.cs:32` stores `LeanEngineAlgorithmHandlers`.
   * The algorithm aggregate contains per-job services such as setup, result handling, data feed, real-time events, transactions, history, and object storage.
   * These are created from the environment-specific configuration block.

### 2.2 Job retrieval and execution

6. **Job queue**
   * `Common/Interfaces/IJobQueueHandler.cs:25-26` — `IJobQueueHandler`.
   * `Queues/JobQueue.cs` — default queue implementation.
   * The configured `job-queue-handler` is `QuantConnect.Queues.JobQueue` (`Launcher/config.json:37`).
   * `Program.Main` obtains the next algorithm job and logs/removes it around `Launcher/Program.cs:73-135`.

7. **Engine construction**
   * `Engine/Engine.cs:72` — `Engine(LeanEngineSystemHandlers, LeanEngineAlgorithmHandlers, bool liveMode)`.
   * `Engine` receives both handler aggregates and the live/backtest mode.

8. **Algorithm load**
   * `Engine/Engine.cs:126` invokes `AlgorithmHandlers.Setup.CreateAlgorithmInstance(job, assemblyPath)`.
   * The setup handler delegates algorithm loading to the algorithm factory.

9. **Algorithm setup**
   * `Engine/Engine.cs:269` invokes `AlgorithmHandlers.Setup.Setup(...)`.
   * The setup parameters include universe selection, the algorithm, job packet, data manager, and related runtime services.
   * `Engine/Setup/BacktestingSetupHandler.cs` and `Engine/Setup/BrokerageSetupHandler.cs` provide the principal setup paths.
   * `Engine/Setup/BaseSetupHandler.cs:57` contains common setup behavior (`BaseSetupHandler.Setup`).

10. **Result handler initialization**
    * `Engine/Engine.cs:274` calls `AlgorithmHandlers.Results.SetAlgorithm(...)`.

11. **Algorithm manager creation and execution**
    * `Engine/Engine.cs:355` runs the algorithm manager within the configured maximum runtime.
    * `Engine/AlgorithmManager.cs:95` — constructor.
    * `Engine/AlgorithmManager.cs:173` — `Run` begins the data stream.
    * `Engine/AlgorithmManager.cs:616` begins end-of-algorithm processing.

12. **Shutdown**
    * The manager fires end-of-algorithm callbacks and performs shutdown actions (`Engine/AlgorithmManager.cs:616-650`).
    * The engine disposes/stops setup, result, data-feed, transaction, real-time, and other handlers in its completion/error paths (`Engine/Engine.cs:458-464`).

### 2.3 System versus algorithm handlers

Both aggregates are created from config through `Composer` (`Engine/LeanEngineSystemHandlers.cs`, `Engine/LeanEngineAlgorithmHandlers.cs`).

* **`LeanEngineSystemHandlers`**: process-wide services (verified properties):
  * `Api` (`IApi`, line 40)
  * `Notify` (`IMessagingHandler`, line 49)
  * `JobQueue` (`IJobQueueHandler`, line 57)
  * `LeanManager` (`ILeanManager`, line 65)

* **`LeanEngineAlgorithmHandlers`**: services scoped to one algorithm job (verified properties):
  * `Results` (`IResultHandler`, line 48), `Setup` (`ISetupHandler`, line 53)
  * `DataFeed` (`IDataFeed`, line 58), `Transactions` (`ITransactionHandler`, line 63), `RealTime` (`IRealTimeHandler`, line 68)
  * `MapFileProvider` (line 73), `FactorFileProvider` (line 78), `DataProvider` (line 83), `DataCacheProvider` (line 88)
  * `ObjectStore` (line 93), `DataPermissionsManager` (line 98), `DataMonitor` (line 103)

The live `IDataQueueHandler` and the `IHistoryProvider` are **not** properties of either aggregate. They are resolved later by the data feed (`Engine/DataFeeds/DataQueueHandlerManager.cs`) and by the setup/engine path (`history-provider` key), respectively.

The logging handler is set even earlier, in `Engine/Initializer.cs:48`, before the aggregates exist.

---

## 3. Composer and plugin mechanism

### 3.1 Discovery

`Common/Util/Composer.cs` is LEAN’s composition mechanism.

Important verified behavior:

* `Composer` is defined at `Common/Util/Composer.cs:38`.
* It determines the assembly search directory at `Common/Util/Composer.cs:62-63`.
* The directory can be configured with `composer-dll-directory`.
* Exported instances are retrieved by type at `Common/Util/Composer.cs:207`.
* The implementation creates or retrieves a matching export at `Common/Util/Composer.cs:266`.
* Export collections are obtained at `Common/Util/Composer.cs:310-322`.

The code uses MEF-style exported parts and reflection/type-name matching. Interfaces commonly carry `[InheritedExport]`; for example, `Common/Interfaces/IJobQueueHandler.cs:25` exports the job-queue contract.

### 3.2 Configuration selection

A configuration entry contains a fully qualified type name or a short registered name:

```json
"log-handler": "QuantConnect.Logging.CompositeLogHandler",
"job-queue-handler": "QuantConnect.Queues.JobQueue",
"data-provider": "QuantConnect.Lean.Engine.DataFeeds.DefaultDataProvider"
```

`Launcher/config.json:35-43`.

Consumers typically call:

```csharp
Composer.Instance.GetExportedValueByTypeName<T>(...)
```

For example, `Common/Data/LeanDataWriter.cs:44` resolves an `IMapFileProvider` by configured name.

### 3.3 Custom DLL plug-ins

The verified extension point is:

```json
"composer-dll-directory": "."
```

shown commented in `Launcher/config.json:22`.

The command-line parser also recognizes the same key (`Configuration/LeanArgumentParser.cs:67`). Therefore a custom implementation can be placed in a separate DLL directory and that directory supplied through configuration or command-line options. The DLL must expose a compatible exported implementation of the relevant interface. The exact deployment layout and all assembly-loading edge cases are implementation details of `Composer`; the repository confirms the directory-based mechanism but does not promise arbitrary dependency isolation.

---

## 4. Handler catalogue

The base handler keys are in `Launcher/config.json:35-43`. Environment-specific keys begin at `Launcher/config.json:370`.

| Config key | Contract | Default/configured implementation | Responsibility |
|---|---|---|---|
| `log-handler` | `ILogHandler`, `Logging/ILogHandler.cs` | `QuantConnect.Logging.CompositeLogHandler` (`Launcher/config.json:35`) | Writes runtime, algorithm, error, and diagnostic logs. |
| `messaging-handler` | `IMessagingHandler`, `Common/Interfaces/IMessagingHandler.cs` | `QuantConnect.Messaging.Messaging` (`Launcher/config.json:36`) | Publishes runtime and algorithm messages. |
| `job-queue-handler` | `IJobQueueHandler`, `Common/Interfaces/IJobQueueHandler.cs:25` | `QuantConnect.Queues.JobQueue` (`Launcher/config.json:37`) | Retrieves and manages algorithm jobs. |
| `api-handler` | `IApi`, `Common/Interfaces/IApi.cs` | `QuantConnect.Api.Api` (`Launcher/config.json:38`) | API access for projects, live jobs, object storage, and cloud services. |
| `map-file-provider` | `IMapFileProvider`, `Common/Interfaces/IMapFileProvider.cs` | `QuantConnect.Data.Auxiliary.LocalDiskMapFileProvider` (`Launcher/config.json:39`) | Maps ticker symbols and canonical symbols. |
| `factor-file-provider` | `IFactorFileProvider`, `Common/Interfaces/IFactorFileProvider.cs` | `QuantConnect.Data.Auxiliary.LocalDiskFactorFileProvider` (`Launcher/config.json:40`) | Supplies split/dividend factor data. |
| `data-provider` | `IDataProvider`, `Common/Interfaces/IDataProvider.cs` | `QuantConnect.Lean.Engine.DataFeeds.DefaultDataProvider` (`Launcher/config.json:41`) | Opens data files and streams. |
| `data-channel-provider` | data-channel provider contract in `Common/Data/` | `DataChannelProvider` (`Launcher/config.json:42`) | Provides channels used by data delivery. |
| `object-store` | `IObjectStore`, `Common/Interfaces/IObjectStore.cs` | `QuantConnect.Lean.Engine.Storage.LocalObjectStore` (`Launcher/config.json:43`) | Persists algorithm objects and files. |
| `setup-handler` | `ISetupHandler`, `Engine/Setup/ISetupHandler.cs` | Backtesting: `BacktestingSetupHandler`; live: `BrokerageSetupHandler` (`Launcher/config.json:376`, `423+`) | Creates/configures the algorithm and runtime. |
| `result-handler` | `IResultHandler`, `Engine/Results/IResultHandler.cs` | Backtesting: `BacktestingResultHandler`; live: `LiveTradingResultHandler` (`Launcher/config.json:377`, `392`) | Processes charts, statistics, orders, and runtime results. |
| `data-feed-handler` | `IDataFeed`, `Engine/DataFeeds/IDataFeed.cs` | Backtesting: `FileSystemDataFeed`; live: `LiveTradingDataFeed` (`Launcher/config.json:378`, `393`) | Produces time slices from historical or live data. |
| `data-queue-handler` | `IDataQueueHandler`, `Common/Interfaces/IDataQueueHandler.cs` | `live-paper`: `QuantConnect.Lean.Engine.DataFeeds.Queues.LiveDataQueue` (`Launcher/config.json:394`); other environments name a brokerage, e.g. `ZerodhaBrokerage` (`Launcher/config.json:405`). It is an **array**, so several providers can be combined | Receives streaming live market data. |
| `real-time-handler` | `IRealTimeHandler`, `Engine/RealTime/IRealTimeHandler.cs` | Backtest: `BacktestingRealTimeHandler` (`Launcher/config.json:379`); live: `LiveTradingRealTimeHandler` (`Launcher/config.json:395`) | Schedules real-time events and timers. |
| `transaction-handler` | `ITransactionHandler`, `Engine/TransactionHandlers/ITransactionHandler.cs` | Backtest and `live-paper`: `BacktestingTransactionHandler` (`Launcher/config.json:381`, `396`); real brokerages: `BrokerageTransactionHandler` (e.g. `Launcher/config.json:411`) | Processes orders, fills, cancellations, and brokerage transactions. |
| `history-provider` | `IHistoryProvider`, `Common/Interfaces/IHistoryProvider.cs` | Live configuration uses a provider chain including `BrokerageHistoryProvider` and `SubscriptionDataReaderHistoryProvider` (e.g. `Launcher/config.json:851`) | Supplies historical data requested by algorithms. |
| `data-cache-provider` | `IDataCacheProvider`, `Common/Interfaces/IDataCacheProvider.cs` | Provider varies by configuration | Caches data files and streams. |
| `universe-selection` services | universe/data contracts in `Common/Data/UniverseSelection/` | Created by setup/data infrastructure | Selects and maintains algorithm universes. |

The repository contains many additional brokerage-specific keys under the environment blocks. The exact complete set should be generated from the JSON keys rather than inferred from a generic list; the principal keys requested above are verified directly in `Launcher/config.json`.

### Backtesting versus live

The clearest verified distinction is:

```json
"setup-handler": "QuantConnect.Lean.Engine.Setup.BacktestingSetupHandler",
"result-handler": "QuantConnect.Lean.Engine.Results.BacktestingResultHandler",
"data-feed-handler": "QuantConnect.Lean.Engine.DataFeeds.FileSystemDataFeed"
```

`Launcher/config.json:376-378`.

Live environments use:

```json
"result-handler": "QuantConnect.Lean.Engine.Results.LiveTradingResultHandler",
"data-feed-handler": "QuantConnect.Lean.Engine.DataFeeds.LiveTradingDataFeed",
"real-time-handler": "QuantConnect.Lean.Engine.RealTime.LiveTradingRealTimeHandler",
"transaction-handler": "QuantConnect.Lean.Engine.TransactionHandlers.BrokerageTransactionHandler"
```

`Launcher/config.json:385-397` (`live-paper`) and every other `live-*` block, e.g. `Launcher/config.json:400-412` (`live-zerodha`).

---

## 5. Configuration environments

### 5.1 Base settings

Top-level keys in `Launcher/config.json` apply to every run, e.g. `log-handler`, `messaging-handler`, `job-queue-handler`, `api-handler`, `map-file-provider`, `factor-file-provider`, `data-provider`, `object-store` (`Launcher/config.json:35-43`), plus `data-folder`, `algorithm-type-name`, `algorithm-language`, `algorithm-location`.

### 5.2 Selecting an environment

* `"environment": "backtesting"` at `Launcher/config.json:9` selects the active block.
* The `environments` object starts at `Launcher/config.json:370`. Blocks present: `backtesting` (line 373), `live-paper` (line 385), and brokerage-specific `live-*` blocks (`live-zerodha`, `live-samco`, `live-tradier`, `live-interactive`, `live-interactive-iqfeed`, `live-oanda`, `live-coinbase`, `live-binance`, `live-bybit`, `live-alpaca`, `live-kraken`, `live-charlesschwab`, `live-tastytrade`, `live-webull`, `live-dydx`, and others).
* Each block sets `live-mode`, `setup-handler`, `result-handler`, `data-feed-handler`, `real-time-handler`, `transaction-handler`, `history-provider`, and for live blocks `live-mode-brokerage` and `data-queue-handler`.

### 5.3 How lookup works (`Configuration/Config.cs`)

* `Config.GetEnvironment()` (`Configuration/Config.cs:114`) follows `environment` keys, including nested sub-environments, and returns a dotted name.
* `Config.Get(key)` (`Configuration/Config.cs:141`) calls `GetToken`, which looks in the selected environment block first and falls back to the top-level value. So an environment entry **overrides** the base value for the same key.
* `Config.Set` accepts `{environment}.key` to set a value in a specific environment (comment at `Configuration/Config.cs:168`).
* Command-line options parsed by `Configuration/LeanArgumentParser.cs` are merged into config at startup, so most keys can also be overridden on the command line.
