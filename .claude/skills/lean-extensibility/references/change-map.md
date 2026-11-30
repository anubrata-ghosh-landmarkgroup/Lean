# LEAN extensibility: Goal-to-files change map and verification notes

> Verified against the LEAN working tree (October 2026). Paths are repo-relative; line numbers may drift, so re-check before quoting.

## 10. Change map

| Goal | Implement/change | Wire through |
|---|---|---|
| New scalar indicator | `Indicators/IndicatorBase.cs`; copy `Indicators/RelativeMovingAverage.cs` | Instantiate and `RegisterIndicator`; optional helper in `Algorithm/QCAlgorithm.Indicators.cs` |
| New trade-bar indicator | `Indicators/TradeBarIndicator.cs`; copy `Indicators/AccumulationDistribution.cs` | `RegisterIndicator` with compatible selector/consolidator |
| New window indicator | `Indicators/WindowIndicator.cs`; copy `Indicators/ChandeMomentumOscillator.cs` | Register with matching input type |
| Composite indicator | `Indicators/IndicatorExtensions.cs`; copy `Indicators/DerivativeOscillator.cs` | Register parent once; reset all children |
| Indicator helper | `Algorithm/QCAlgorithm.Indicators.cs` | `InitializeIndicator(...)` and existing helper conventions |
| Indicator tests | `Tests/Indicators/`; `Tests/TestData/` | Derive from `CommonIndicatorTests<T>`; reference CSV |
| Database log handler (engine + algorithm logs) | `Logging/ILogHandler.cs`; copy `Logging/QueueLogHandler.cs` or `Logging/FileLogHandler.cs`; see the log-flow section in `logging-results-messaging.md` | `"log-handler"` in `Launcher/config.json:35`; resolved in `Engine/Initializer.cs:48`. Algorithm `Log()` output reaches it via `Messaging/Messaging.cs:74-76` |
| Composite logging | `Logging/CompositeLogHandler.cs` | Configure a composite type or custom wrapper |
| Messaging sink (structured packets) | `Common/Interfaces/IMessagingHandler.cs`; copy `Messaging/Messaging.cs` | `"messaging-handler"` in `Launcher/config.json:36` |
| Structured result sink | `Engine/Results/IResultHandler.cs`; subclass `Engine/Results/BacktestingResultHandler.cs` or `Engine/Results/LiveTradingResultHandler.cs` | `"result-handler"` in the environment block of `Launcher/config.json` |
| Custom fill behavior | `Common/Orders/Fills/IFillModel.cs`, `FillModel.cs` | `security.SetFillModel(...)` |
| Custom fees | `Common/Orders/Fees/IFeeModel.cs`, `FeeModel.cs` | `security.SetFeeModel(...)` or security initializer |
| Custom slippage | `Common/Orders/Slippage/ISlippageModel.cs` | `security.SetSlippageModel(...)` |
| Custom buying power | `Common/Securities/IBuyingPowerModel.cs` | `security.SetBuyingPowerModel(...)` |
| Custom brokerage rules | `Common/Brokerages/IBrokerageModel.cs`; copy `DefaultBrokerageModel.cs` | `SetBrokerageModel(IBrokerageModel)` |
| Initialize every security | `Common/Securities/ISecurityInitializer.cs`; `Algorithm/QCAlgorithm.cs` | `SetSecurityInitializer(...)` |
| Custom alpha | `Algorithm/Alphas/IAlphaModel.cs`; copy framework alpha | `SetAlpha(...)` |
| Custom portfolio construction | `Algorithm/Portfolio/IPortfolioConstructionModel.cs` | `SetPortfolioConstruction(...)` |
| Custom execution | `Algorithm/Execution/IExecutionModel.cs` | `SetExecution(...)` |
| Custom risk management | `Algorithm/Risk/IRiskManagementModel.cs` | `SetRiskManagement(...)` |
| Custom universe selection | `Algorithm/Selection/IUniverseSelectionModel.cs` | `SetUniverseSelection(...)` |
| New brokerage connection | `Common/Interfaces/IBrokerage.cs`; `Brokerages/Brokerage.cs` | Brokerage factory, Composer, setup handler |
| Brokerage factory | `Common/Interfaces/IBrokerageFactory.cs`; `Brokerages/BrokerageFactory.cs` | Brokerage setup/configuration |
| Brokerage order processing | `Engine/TransactionHandlers/BrokerageTransactionHandler.cs` | Setup handler injects brokerage |
| Paper brokerage | `Brokerages/Paper/PaperBrokerage.cs` | `Brokerages/Paper/PaperBrokerageFactory.cs` |
| Custom data type | `BaseData` subclass under `Common/Data/` or `Data/` | `AddData<T>(...)`; normal data-feed pipeline |
| Custom data source reader | `Engine/DataFeeds/BaseSubscriptionDataSourceReader.cs` | Subscription pipeline |
| Custom data provider | `Common/Interfaces/IDataProvider.cs`; copy `Engine/DataFeeds/DefaultDataProvider.cs` | `"data-provider"` in `Launcher/config.json:41` |
| Custom history provider | `Common/Interfaces/IHistoryProvider.cs`; copy `Engine/HistoricalData/BrokerageHistoryProvider.cs` | `"history-provider"` array in the environment block of `Launcher/config.json` (e.g. line 380) |
| Custom object store | `Common/Interfaces/IObjectStore.cs`; copy `Engine/Storage/LocalObjectStore.cs` | `"object-store"` in `Launcher/config.json:43` |
| External plugin DLL | Exported implementation and referenced interface | `--composer-dll-directory`; type-name config such as `"log-handler"` |

---

## Verification notes

- All paths above are repository-relative.
- `IResultHandler` is at `Engine/Results/IResultHandler.cs:36`.
- The C# skeletons for the indicators, log handler, fee model, alpha model, execution model, and custom data type were compiled successfully against this repo (October 2026).
- For other model base classes and provider interfaces, copy the nearest implementation and compile against the current interface.
- `composer-dll-directory` is verified as a command-line option in `Configuration/LeanArgumentParser.cs:67`.
- The log-handler startup key and resolution path are verified in `Launcher/config.json:35` and `Engine/Initializer.cs:48`.
