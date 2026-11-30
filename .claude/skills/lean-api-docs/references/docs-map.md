# LEAN source ↔ official documentation map

> Generated from the local Documentation clone (commit 697eaf38f1, 2026-10-17). Every docs path below exists on disk; URLs were produced with `scripts/docs_lookup.py` rules. For topics not listed, run `docs_lookup.py search <words>`.

Local docs root: the `Documentation` folder next to the LEAN repo, or `$LEAN_DOCS_DIR` (paths below are relative to it). `docs_lookup.py` prints the absolute root on this machine.


## Engine & architecture

| Topic | LEAN source | Docs folder (local) | Website |
|---|---|---|---|
| Engine overview for contributors | `Launcher/, Engine/` | `06 LEAN Engine/01 Getting Started` | [lean-engine/getting-started](https://www.quantconnect.com/docs/v2/lean-engine/getting-started) |
| How the algorithm engine runs (events, time) | `Engine/AlgorithmManager.cs` | `03 Writing Algorithms/01 Key Concepts/03 Algorithm Engine` | [writing-algorithms/key-concepts/algorithm-engine](https://www.quantconnect.com/docs/v2/writing-algorithms/key-concepts/algorithm-engine) |
| Time modeling (frontier, time zones) | `Common/TimeZoneOffsetProvider.cs, Engine/DataFeeds/` | `03 Writing Algorithms/01 Key Concepts/05 Time Modeling` | [writing-algorithms/key-concepts/time-modeling](https://www.quantconnect.com/docs/v2/writing-algorithms/key-concepts/time-modeling) |
| Event handlers (OnData, OnOrderEvent...) | `Common/Interfaces/IAlgorithm.cs` | `03 Writing Algorithms/01 Key Concepts/07 Event Handlers` | [writing-algorithms/key-concepts/event-handlers](https://www.quantconnect.com/docs/v2/writing-algorithms/key-concepts/event-handlers) |
| Python and LEAN (pythonnet bridge) | `AlgorithmFactory/Python/, Common/Python/` | `03 Writing Algorithms/01 Key Concepts/08 Python and LEAN` | [writing-algorithms/key-concepts/python-and-lean](https://www.quantconnect.com/docs/v2/writing-algorithms/key-concepts/python-and-lean) |
| Symbols / security identifiers | `Common/Symbol.cs, Common/SecurityIdentifier.cs` | `03 Writing Algorithms/01 Key Concepts/06 Security Identifiers` | [writing-algorithms/key-concepts/security-identifiers](https://www.quantconnect.com/docs/v2/writing-algorithms/key-concepts/security-identifiers) |
| Running LEAN locally with the CLI | `Launcher/config.json` | `05 Lean CLI/08 Backtesting` | [lean-cli/backtesting](https://www.quantconnect.com/docs/v2/lean-cli/backtesting) |

## Algorithm API

| Topic | LEAN source | Docs folder (local) | Website |
|---|---|---|---|
| Initialize: dates, cash, brokerage, warm-up | `Algorithm/QCAlgorithm.cs` | `03 Writing Algorithms/02 Initialization` | [writing-algorithms/initialization](https://www.quantconnect.com/docs/v2/writing-algorithms/initialization) |
| Requesting and handling security data | `Algorithm/QCAlgorithm.cs (AddEquity...), Common/Data/Slice.cs` | `03 Writing Algorithms/03 Securities` | [writing-algorithms/securities](https://www.quantconnect.com/docs/v2/writing-algorithms/securities) |
| Portfolio and holdings | `Common/Securities/SecurityPortfolioManager.cs` | `03 Writing Algorithms/08 Portfolio` | [writing-algorithms/portfolio](https://www.quantconnect.com/docs/v2/writing-algorithms/portfolio) |
| Scheduled events | `Common/Scheduling/, Engine/RealTime/` | `03 Writing Algorithms/26 Scheduled Events` | [writing-algorithms/scheduled-events](https://www.quantconnect.com/docs/v2/writing-algorithms/scheduled-events) |
| Charting | `Algorithm/QCAlgorithm.Plotting.cs` | `03 Writing Algorithms/36 Charting` | [writing-algorithms/charting](https://www.quantconnect.com/docs/v2/writing-algorithms/charting) |
| Algorithm logging (Log/Debug/Error) | `Algorithm/QCAlgorithm.cs, Logging/` | `03 Writing Algorithms/38 Logging` | [writing-algorithms/logging](https://www.quantconnect.com/docs/v2/writing-algorithms/logging) |
| Object store | `Common/Interfaces/IObjectStore.cs, Engine/Storage/` | `03 Writing Algorithms/29 Object Store` | [writing-algorithms/object-store](https://www.quantconnect.com/docs/v2/writing-algorithms/object-store) |

## Data

| Topic | LEAN source | Docs folder (local) | Website |
|---|---|---|---|
| Universes and universe selection | `Algorithm/QCAlgorithm.Universe.cs, Common/Data/UniverseSelection/` | `03 Writing Algorithms/12 Universes` | [writing-algorithms/universes](https://www.quantconnect.com/docs/v2/writing-algorithms/universes) |
| Custom / imported data (BaseData) | `Common/Data/BaseData.cs` | `03 Writing Algorithms/16 Importing Data` | [writing-algorithms/importing-data](https://www.quantconnect.com/docs/v2/writing-algorithms/importing-data) |
| Consolidators | `Common/Data/Consolidators/` | `03 Writing Algorithms/18 Consolidating Data` | [writing-algorithms/consolidating-data](https://www.quantconnect.com/docs/v2/writing-algorithms/consolidating-data) |
| History requests | `Algorithm/QCAlgorithm.History.cs, Engine/HistoricalData/` | `03 Writing Algorithms/20 Historical Data` | [writing-algorithms/historical-data](https://www.quantconnect.com/docs/v2/writing-algorithms/historical-data) |
| Warm-up periods | `Algorithm/QCAlgorithm.cs (SetWarmUp)` | `03 Writing Algorithms/20 Historical Data/08 Warm Up Periods` | [writing-algorithms/historical-data/warm-up-periods](https://www.quantconnect.com/docs/v2/writing-algorithms/historical-data/warm-up-periods) |
| On-disk data format and folder layout | `Common/Util/LeanData.cs` | `06 LEAN Engine/03 Data Format` | [lean-engine/data-format](https://www.quantconnect.com/docs/v2/lean-engine/data-format) |
| Contributing a new dataset | `Common/Data/BaseData.cs` | `06 LEAN Engine/02 Contributions/01 Datasets` | [lean-engine/contributions/datasets](https://www.quantconnect.com/docs/v2/lean-engine/contributions/datasets) |

## Indicators

| Topic | LEAN source | Docs folder (local) | Website |
|---|---|---|---|
| Using built-in indicators | `Indicators/, Algorithm/QCAlgorithm.Indicators.cs` | `03 Writing Algorithms/28 Indicators` | [writing-algorithms/indicators](https://www.quantconnect.com/docs/v2/writing-algorithms/indicators) |
| Writing a custom indicator (in an algorithm) | `Indicators/IndicatorBase.cs` | `03 Writing Algorithms/28 Indicators/07 Custom Indicators` | [writing-algorithms/indicators/custom-indicators](https://www.quantconnect.com/docs/v2/writing-algorithms/indicators/custom-indicators) |
| Contributing an indicator to LEAN | `Indicators/, Tests/Indicators/` | `06 LEAN Engine/02 Contributions/03 Indicators` | [lean-engine/contributions/indicators](https://www.quantconnect.com/docs/v2/lean-engine/contributions/indicators) |

## Trading & reality modeling

| Topic | LEAN source | Docs folder (local) | Website |
|---|---|---|---|
| Orders: types, management, events | `Algorithm/QCAlgorithm.Trading.cs, Common/Orders/` | `03 Writing Algorithms/22 Trading and Orders` | [writing-algorithms/trading-and-orders](https://www.quantconnect.com/docs/v2/writing-algorithms/trading-and-orders) |
| Fill models | `Common/Orders/Fills/` | `03 Writing Algorithms/24 Reality Modeling/02 Trade Fills` | [writing-algorithms/reality-modeling/trade-fills](https://www.quantconnect.com/docs/v2/writing-algorithms/reality-modeling/trade-fills) |
| Slippage models | `Common/Orders/Slippage/` | `03 Writing Algorithms/24 Reality Modeling/03 Slippage` | [writing-algorithms/reality-modeling/slippage](https://www.quantconnect.com/docs/v2/writing-algorithms/reality-modeling/slippage) |
| Fee models | `Common/Orders/Fees/` | `03 Writing Algorithms/24 Reality Modeling/04 Transaction Fees` | [writing-algorithms/reality-modeling/transaction-fees](https://www.quantconnect.com/docs/v2/writing-algorithms/reality-modeling/transaction-fees) |
| Brokerage models | `Common/Brokerages/` | `03 Writing Algorithms/24 Reality Modeling/05 Brokerages` | [writing-algorithms/reality-modeling/brokerages](https://www.quantconnect.com/docs/v2/writing-algorithms/reality-modeling/brokerages) |
| Buying power / margin | `Common/Securities/BuyingPowerModel.cs` | `03 Writing Algorithms/24 Reality Modeling/07 Buying Power` | [writing-algorithms/reality-modeling/buying-power](https://www.quantconnect.com/docs/v2/writing-algorithms/reality-modeling/buying-power) |
| Margin calls | `Common/Securities/DefaultMarginCallModel.cs` | `03 Writing Algorithms/24 Reality Modeling/13 Margin Calls` | [writing-algorithms/reality-modeling/margin-calls](https://www.quantconnect.com/docs/v2/writing-algorithms/reality-modeling/margin-calls) |

## Algorithm Framework

| Topic | LEAN source | Docs folder (local) | Website |
|---|---|---|---|
| Framework overview | `Algorithm/, Algorithm.Framework/` | `03 Writing Algorithms/34 Algorithm Framework` | [writing-algorithms/algorithm-framework](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework) |
| Alpha models | `Algorithm/Alphas/, Algorithm.Framework/Alphas/` | `03 Writing Algorithms/34 Algorithm Framework/03 Alpha` | [writing-algorithms/algorithm-framework/alpha](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/alpha) |
| Portfolio construction | `Algorithm/Portfolio/, Algorithm.Framework/Portfolio/` | `03 Writing Algorithms/34 Algorithm Framework/04 Portfolio Construction` | [writing-algorithms/algorithm-framework/portfolio-construction](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction) |
| Risk management | `Algorithm/Risk/, Algorithm.Framework/Risk/` | `03 Writing Algorithms/34 Algorithm Framework/05 Risk Management` | [writing-algorithms/algorithm-framework/risk-management](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/risk-management) |
| Execution | `Algorithm/Execution/, Algorithm.Framework/Execution/` | `03 Writing Algorithms/34 Algorithm Framework/06 Execution` | [writing-algorithms/algorithm-framework/execution](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/execution) |

## Live trading

| Topic | LEAN source | Docs folder (local) | Website |
|---|---|---|---|
| Live trading concepts | `Engine/DataFeeds/LiveTradingDataFeed.cs, Engine/Results/LiveTradingResultHandler.cs` | `03 Writing Algorithms/40 Live Trading` | [writing-algorithms/live-trading](https://www.quantconnect.com/docs/v2/writing-algorithms/live-trading) |
| Live data providers (user view) | `Common/Interfaces/IDataQueueHandler.cs` | `03 Writing Algorithms/40 Live Trading/03 Data Providers` | [writing-algorithms/live-trading/data-providers](https://www.quantconnect.com/docs/v2/writing-algorithms/live-trading/data-providers) |
| Brokerages in live trading | `Common/Interfaces/IBrokerage.cs, Brokerages/` | `03 Writing Algorithms/40 Live Trading/02 Brokerages` | [writing-algorithms/live-trading/brokerages](https://www.quantconnect.com/docs/v2/writing-algorithms/live-trading/brokerages) |
| Contributing a brokerage (incl. live data streaming) | `Brokerages/, Common/Interfaces/IDataQueueHandler.cs` | `06 LEAN Engine/02 Contributions/02 Brokerages` | [lean-engine/contributions/brokerages](https://www.quantconnect.com/docs/v2/lean-engine/contributions/brokerages) |
| Live data streaming step of a brokerage | `Common/Interfaces/IDataQueueHandler.cs, Engine/DataFeeds/AggregationManager.cs` | `06 LEAN Engine/02 Contributions/02 Brokerages/06 Enabling Live Data Streaming` | [lean-engine/contributions/brokerages/enabling-live-data-streaming](https://www.quantconnect.com/docs/v2/lean-engine/contributions/brokerages/enabling-live-data-streaming) |
| Running live with the CLI (choose data provider) | `Launcher/config.json (environments)` | `05 Lean CLI/09 Live Trading` | [lean-cli/live-trading](https://www.quantconnect.com/docs/v2/lean-cli/live-trading) |

## Research

| Topic | LEAN source | Docs folder (local) | Website |
|---|---|---|---|
| QuantBook research environment | `Research/QuantBook.cs` | `04 Research Environment` | [research-environment](https://www.quantconnect.com/docs/v2/research-environment) |

## API reference (per class/interface)

- C#: `https://www.lean.io/docs/v2/lean-engine/class-reference/cs/{class|interface|struct}<Namespace.Type with . → _1_1>.html` (generic parameters dropped; enums are listed on `namespace<Namespace>.html`).
- Python: `https://www.lean.io/docs/v2/lean-engine/class-reference/py/<Namespace/Type>/` (enums: `py/<Namespace>/`).
- Generate verified links with `docs_lookup.py type <TypeName>`; it finds the namespace and kind in the LEAN source.
- Landing pages: [C#](https://www.lean.io/docs/v2/lean-engine/class-reference/cs) · [Python](https://www.lean.io/docs/v2/lean-engine/class-reference/py).

## Algorithm-writing skills shipped with the docs repo

`skills/csharp/<topic>/SKILL.md` and `skills/python/<topic>/SKILL.md` (bundled from `skill-templates/`). They are concise, opinionated how-tos for writing algorithms (indicators, history, orders, universes, custom data, logging, live trading, scheduled events, etc.). Read the matching one when the user asks *how to use* an API in an algorithm; cite it alongside the docs page.
