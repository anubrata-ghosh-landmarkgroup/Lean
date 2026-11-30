# LEAN architecture: Project map and dependency layers

> Verified against the LEAN working tree (October 2026). Paths are repo-relative; line numbers may drift, so re-check before quoting.

## 1. Project map

The solution `QuantConnect.Lean.sln` contains 23 projects. Project references below were extracted directly from each `.csproj` (`<ProjectReference>` items). "→" means "references".

### 1.1 Dependency layers (verified from .csproj files)

```text
Layer 0  Logging                                   (no project references)
Layer 1  Configuration, Compression                → Logging
Layer 2  Common  (assembly QuantConnect.Common,     → Compression, Configuration, Logging
          project file Common/QuantConnect.csproj)
Layer 3  Indicators                                → Common, Logging
         Api, Messaging, Optimizer                 → Common, Configuration, Logging
Layer 4  Algorithm                                 → Common, Configuration, Indicators, Logging
         Brokerages                                → Api, Common, Compression, Configuration, Logging
Layer 5  Algorithm.Framework, Algorithm.Python     → Algorithm, Common, Indicators
         AlgorithmFactory                          → Algorithm, Common, Configuration, Logging
         Queues                                    → Brokerages, Common, Configuration, Logging
Layer 6  Algorithm.CSharp                          → Algorithm.Framework, Algorithm, Common, Indicators
Layer 7  Engine (QuantConnect.Lean.Engine)         → Algorithm.CSharp, AlgorithmFactory, Algorithm, Api,
                                                     Brokerages, Compression, Configuration, Indicators, Common, Logging
Layer 8  ToolBox → Engine;  DownloaderDataProvider.Launcher → Common, Configuration, Engine, Logging
         Research → Algorithm.Framework, Algorithm, Api, Common, Configuration, Engine, Indicators, Logging, Queues
         Report → Algorithm, Api, Brokerages, Common, Configuration, Engine, Logging, Messaging, ToolBox
         Optimizer.Launcher → Common, Configuration, Logging, Optimizer
Layer 9  Launcher (QuantConnect.Lean.Launcher, Exe) → almost everything above
Layer 10 Tests → every project, including Launcher
```

Key takeaway: **interfaces live low (mostly `Common/Interfaces/`, plus engine-only contracts in `Engine/`), implementations live high**. That is what lets `Launcher/config.json` swap implementations by type name (see §3 Composer).

### 1.2 Projects

| Project (folder) | Output | Purpose | Key files (verified) |
|---|---|---|---|
| **QuantConnect.Lean.Launcher** (`Launcher/`) | Exe | Process entry point. Loads config, builds handler aggregates, pulls a job from the job queue, creates and runs `Engine`. Owns the default `config.json`. | `Launcher/Program.cs` (`Main` at line 47; creates `Engine` at line 107, runs it at 108), `Launcher/config.json` |
| **QuantConnect.Lean.Engine** (`Engine/`) | Library | The runtime: initialization, setup, data feeds, synchronizer, main loop, results, real-time events, transactions, history, storage. | `Engine/Engine.cs`, `Engine/AlgorithmManager.cs`, `Engine/Initializer.cs`, `Engine/LeanEngineSystemHandlers.cs`, `Engine/LeanEngineAlgorithmHandlers.cs`; sub-folders `Engine/DataFeeds/` (121 files), `Engine/Results/`, `Engine/Setup/`, `Engine/RealTime/`, `Engine/TransactionHandlers/`, `Engine/HistoricalData/`, `Engine/Storage/`, `Engine/Server/` |
| **QuantConnect** (`Common/`) | Library, assembly `QuantConnect.Common` | The shared domain model (about 2,000 files): interfaces, data types, securities, orders, brokerage models, scheduling, packets, Python interop, utilities, Composer. | `Common/Interfaces/` (`IAlgorithm.cs`, `IDataQueueHandler.cs`, `IBrokerage.cs`, `IApi.cs`, `IMessagingHandler.cs`, `IJobQueueHandler.cs`, `IMapFileProvider.cs`, `IFactorFileProvider.cs`, `IHistoryProvider.cs`, `IObjectStore.cs`), `Common/Data/` (`BaseData.cs`, `Slice.cs`, `SubscriptionDataConfig.cs`, `Consolidators/`, `Market/`, `UniverseSelection/`), `Common/Securities/`, `Common/Orders/` (incl. `Fills/`, `Fees/`, `Slippage/`), `Common/Brokerages/` (brokerage *models*), `Common/Python/` (`PythonWrapper.cs` and model wrappers), `Common/Util/Composer.cs`, `Common/Global.cs` |
| **QuantConnect.Logging** (`Logging/`) | Library | Static `Log` facade plus pluggable `ILogHandler` implementations. | `Logging/Log.cs`, `Logging/ILogHandler.cs`, `Logging/CompositeLogHandler.cs`, `Logging/ConsoleLogHandler.cs`, `Logging/FileLogHandler.cs`, `Logging/QueueLogHandler.cs`, `Logging/FunctionalLogHandler.cs`, `Logging/RegressionFileLogHandler.cs` |
| **QuantConnect.Configuration** (`Configuration/`) | Library | Reads `config.json`, resolves environment-scoped keys, parses command-line options for the Lean, Optimizer, Report and ToolBox executables. | `Configuration/Config.cs`, `Configuration/LeanArgumentParser.cs`, `Configuration/ApplicationParser.cs`, `Configuration/OptimizerArgumentParser.cs`, `Configuration/ReportArgumentParser.cs`, `Configuration/ToolboxArgumentParser.cs` |
| **QuantConnect.Compression** (`Compression/`) | Library | Zip/gzip helpers used to read and write LEAN's zipped data files. | `Compression/Compression.cs`, `Compression/ZipStreamWriter.cs` |
| **QuantConnect.Api** (`Api/`) | Library | REST client for the QuantConnect cloud API (projects, backtests, live, data, object store). | `Api/Api.cs`, `Api/ApiConnection.cs`, `Api/ApiUtils.cs` (contract: `Common/Interfaces/IApi.cs`) |
| **QuantConnect.Messaging** (`Messaging/`) | Library | `IMessagingHandler` implementations that deliver packets (logs, results, orders) to a consumer. | `Messaging/Messaging.cs` (default), `Messaging/EventMessagingHandler.cs`, `Messaging/StreamingMessageHandler.cs` (contract: `Common/Interfaces/IMessagingHandler.cs`) |
| **QuantConnect.Queues** (`Queues/`) | Library | Default `IJobQueueHandler`: builds a backtest or live job packet from local config. | `Queues/JobQueue.cs` (contract: `Common/Interfaces/IJobQueueHandler.cs`) |
| **QuantConnect.Indicators** (`Indicators/`) | Library | All technical indicators and indicator plumbing (extensions, composite indicators, rolling windows). | `Indicators/IndicatorBase.cs`, `Indicators/Indicator.cs`, `Indicators/BarIndicator.cs`, `Indicators/TradeBarIndicator.cs`, `Indicators/WindowIndicator.cs`, `Indicators/SimpleMovingAverage.cs`, `Indicators/RelativeStrengthIndex.cs` (warm-up contract: `Common/Indicators/IIndicatorWarmUpPeriodProvider.cs`) |
| **QuantConnect.Algorithm** (`Algorithm/`) | Library | `QCAlgorithm` (split into partial classes) and the base contracts and simple defaults of the Algorithm Framework. | `Algorithm/QCAlgorithm*.cs`; framework contracts and defaults in `Algorithm/Alphas/` (`IAlphaModel.cs`), `Algorithm/Portfolio/`, `Algorithm/Execution/` (`IExecutionModel.cs`, `ImmediateExecutionModel.cs`), `Algorithm/Risk/`, `Algorithm/Selection/` |
| **QuantConnect.Algorithm.Framework** (`Algorithm.Framework/`) | Library | Ready-made framework model implementations (C# and Python versions). | `Algorithm.Framework/Alphas/` (e.g. `EmaCrossAlphaModel.cs`, `RsiAlphaModel.cs`), `Algorithm.Framework/Portfolio/` (e.g. `EqualWeightingPortfolioConstructionModel.cs`, `MeanVarianceOptimizationPortfolioConstructionModel.cs`), `Algorithm.Framework/Execution/` (`VolumeWeightedAveragePriceExecutionModel.cs`, `SpreadExecutionModel.cs`), `Algorithm.Framework/Risk/`, `Algorithm.Framework/Selection/` |
| **QuantConnect.Algorithm.CSharp** (`Algorithm.CSharp/`) | Library | About 900 C# example and regression algorithms. The best "how is X used" source in the repo. | `Algorithm.CSharp/BasicTemplateAlgorithm.cs`, `Algorithm.CSharp/*RegressionAlgorithm.cs` |
| **QuantConnect.Algorithm.Python** (`Algorithm.Python/`) | Library (content) | Python example and regression algorithms (`.py`), mirroring many C# ones. | `Algorithm.Python/*.py` |
| **QuantConnect.AlgorithmFactory** (`AlgorithmFactory/`) | Library | Loads the user algorithm: a C# type from an assembly, or a Python module wrapped as `IAlgorithm`. | `AlgorithmFactory/Loader.cs` (`TryCreatePythonAlgorithm` at line 154), `AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs` |
| **QuantConnect.Brokerages** (`Brokerages/`) | Library | Brokerage *implementation* plumbing: base classes, websockets, paper and backtesting brokerages. Most real brokerages live in separate `Lean.Brokerages.*` repos. | `Brokerages/Brokerage.cs`, `Brokerages/BrokerageFactory.cs`, `Brokerages/BaseWebsocketsBrokerage.cs`, `Brokerages/Backtesting/BacktestingBrokerage.cs`, `Brokerages/Paper/PaperBrokerage.cs` (contract: `Common/Interfaces/IBrokerage.cs`) |
| **QuantConnect.Research** (`Research/`) | Library | `QuantBook` for Jupyter research notebooks (history, indicators, option and future history). | `Research/QuantBook.cs`, `Research/OptionHistory.cs`, `Research/FutureHistory.cs`, `Research/start.py` |
| **QuantConnect.Optimizer** (`Optimizer/`) | Library | Parameter optimization: strategies, parameter enumeration, result analysis. | `Optimizer/LeanOptimizer.cs`, `Optimizer/Strategies/` (`GridSearchOptimizationStrategy.cs`, `EulerSearchOptimizationStrategy.cs`), `Optimizer/Parameters/` |
| **QuantConnect.Optimizer.Launcher** (`Optimizer.Launcher/`) | Exe | Command-line host that runs an optimization by launching many backtests. | `Optimizer.Launcher/Program.cs`, `Optimizer.Launcher/ConsoleLeanOptimizer.cs` |
| **QuantConnect.Report** (`Report/`) | Exe | Generates HTML/PDF strategy reports from backtest and live results. | `Report/Program.cs`, `Report/Report.cs`, `Report/ReportElements/`, `Report/PortfolioLooper/` |
| **QuantConnect.ToolBox** (`ToolBox/`) | Exe | Data utilities: converters, factor-file generation, coarse universe generation, LEAN data readers and writers. | `ToolBox/Program.cs`, `ToolBox/LeanDataReader.cs`, `ToolBox/FactorFileGenerator.cs`, `ToolBox/CoarseUniverseGenerator/` |
| **QuantConnect.DownloaderDataProvider.Launcher** (`DownloaderDataProvider/`) | Exe | Command-line tool that downloads historical data through a brokerage or data-provider downloader into LEAN format. | `DownloaderDataProvider/Program.cs`, `DownloaderDataProvider/Models/` |
| **QuantConnect.Tests** (`Tests/`) | Library (NUnit) | Unit, integration and regression tests (about 830 files). | `Tests/RegressionTests.cs`, `Tests/AlgorithmRunner.cs`, `Tests/Engine/`, `Tests/Indicators/`, `Tests/Common/`, `Tests/Algorithm/`, `Tests/Python/` |
