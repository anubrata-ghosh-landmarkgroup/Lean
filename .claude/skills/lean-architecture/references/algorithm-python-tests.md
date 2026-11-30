# LEAN architecture: Algorithm side, time slices, Python, tests, end-to-end summary

> Verified against the LEAN working tree (October 2026). Paths are repo-relative; line numbers may drift, so re-check before quoting.

## 6. Algorithm side

### 6.1 `QCAlgorithm` partials

`QCAlgorithm` is intentionally split across partial files:

| File | Coverage |
|---|---|
| `Algorithm/QCAlgorithm.cs` | Core lifecycle, algorithm state, initialization, time, securities, and common APIs. |
| `Algorithm/QCAlgorithm.Trading.cs` | Market/order/trading methods. |
| `Algorithm/QCAlgorithm.Trading.ContingentOrders.cs` | Contingent and related order functionality. |
| `Algorithm/QCAlgorithm.History.cs` | History requests and history-provider integration. |
| `Algorithm/QCAlgorithm.Indicators.cs` | Indicator registration and indicator helper methods. |
| `Algorithm/QCAlgorithm.Universe.cs` | Universe creation and selection APIs. |
| `Algorithm/QCAlgorithm.Plotting.cs` | Charts, series, and plotting. |
| `Algorithm/QCAlgorithm.Framework.cs` | Framework model setup and framework-specific algorithm behavior. |
| `Algorithm/QCAlgorithm.Framework.Python.cs` | Python framework model adapters. |
| `Algorithm/QCAlgorithm.Python.cs` | Python interoperability and Python algorithm support. |

The files are confirmed by repository search; the class is declared across the partial files under `Algorithm/`.

### 6.2 Algorithm contract

The primary algorithm interface is:

```text
Common/Interfaces/IAlgorithm.cs
```

It defines the engine-facing algorithm contract used by `Engine` and `AlgorithmManager`.

### 6.3 Algorithm loading

1. `Engine/Engine.cs:126` calls `AlgorithmHandlers.Setup.CreateAlgorithmInstance(job, assemblyPath)`.
2. The setup handler (`Engine/Setup/BacktestingSetupHandler.cs` or `Engine/Setup/BrokerageSetupHandler.cs`) uses `AlgorithmFactory/Loader.cs`.
3. `Loader` switches on the job's language (`AlgorithmFactory/Loader.cs:134`):
   * **C#**: loads the assembly and instantiates the `QCAlgorithm` subclass named by `algorithm-type-name`.
   * **Python**: `TryCreatePythonAlgorithm` (`AlgorithmFactory/Loader.cs:154`) imports the module and wraps it in `AlgorithmPythonWrapper` (`AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:50`), which implements `IAlgorithm`. From then on the engine treats it like a C# algorithm.

### 6.4 Algorithm Framework

Pipeline: **Universe Selection → Alpha → Portfolio Construction → Execution**, with **Risk Management** adjusting portfolio targets before execution.

* **Contracts and simple defaults** live in the `Algorithm/` project: `Algorithm/Alphas/IAlphaModel.cs`, `Algorithm/Portfolio/`, `Algorithm/Execution/IExecutionModel.cs`, `Algorithm/Execution/ImmediateExecutionModel.cs`, `Algorithm/Risk/`, `Algorithm/Selection/`.
* **Ready-made implementations** live in `Algorithm.Framework/` (`Alphas/`, `Portfolio/`, `Execution/`, `Risk/`, `Selection/`), often with a `.py` twin.
* `Algorithm/QCAlgorithm.Framework.cs` wires the models into the algorithm (`SetAlpha`, `SetPortfolioConstruction`, `SetExecution`, `SetRiskManagement`, `SetUniverseSelection`). `Algorithm/QCAlgorithm.Framework.Python.cs` accepts Python models.

---

## 7. Time-slice flow

At a high level:

1. A data-feed handler produces synchronized market data.
   * Backtesting uses `FileSystemDataFeed` (`Launcher/config.json:378`).
   * Live trading uses `LiveTradingDataFeed` (`Launcher/config.json:849`).

2. Synchronization is coordinated through `ISynchronizer` and the data-feed subsystem.
   * Search-relevant code is under `Engine/DataFeeds/`.
   * The synchronizer combines subscriptions and data events into a common time progression.

3. The resulting data is represented as a `Slice`/`TimeSlice`.
   * Slice types are in `Common/Data/Slice.cs` and engine time-slice types are under `Engine/`.

4. `AlgorithmManager.Run` consumes the time slices.
   * `Engine/AlgorithmManager.cs:173` begins the data stream.
   * The loop processes securities, universe changes, splits/dividends, orders, scheduled events, and algorithm callbacks.
   * The algorithm receives the consolidated data through `OnData(Slice)`.

5. Algorithm callbacks and framework model updates occur during each time step.

6. End-of-algorithm handling begins at `Engine/AlgorithmManager.cs:616`.

This description intentionally stays at the requested high level; the exact ordering of every per-slice operation is encoded in `AlgorithmManager.Run` and its helper methods.

---

## 8. Python support

### 8.1 Bridge

Python support is implemented through pythonnet-based interop and wrappers under:

```text
Common/Python/
```

Algorithm-level Python integration is implemented in:

```text
Algorithm/QCAlgorithm.Python.cs
Algorithm/QCAlgorithm.Framework.Python.cs
```

The repository also includes Python-specific project content in:

```text
Algorithm.Python/
```

### 8.2 Wrappers

Common wrapper and interop types are under `Common/Python/`. The algorithm wrapper is in `AlgorithmFactory/Python/Wrappers/`, and framework-model adapters are in `Algorithm/QCAlgorithm.Framework.Python.cs` and `Algorithm.Framework/Portfolio/PortfolioOptimizerPythonWrapper.cs`.

Relevant verified entry points:

* `AlgorithmFactory/Loader.cs`
* `AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs`
* `Common/Python/PythonWrapper.cs` and the model wrappers in `Common/Python/` (e.g. Python fill/fee/slippage models wrapped for C#)
* `Algorithm/QCAlgorithm.Python.cs`
* `Algorithm/QCAlgorithm.Framework.Python.cs`

### 8.3 Execution

The engine remains C#-based. It loads a Python algorithm through `AlgorithmFactory`, wraps it as an `IAlgorithm`-compatible object, and then executes it through the same setup, data-feed, `AlgorithmManager`, result, transaction, and shutdown pipeline used for C# algorithms.

---

## 9. Tests and regression validation

### 9.1 Test organization

Tests are in `Tests/` and built as `QuantConnect.Tests` (NUnit, `Tests/QuantConnect.Tests.csproj`). Main areas: `Tests/Algorithm/`, `Tests/Api/`, `Tests/Brokerages/`, `Tests/Common/` (data, orders, securities, util), `Tests/Engine/` (data feeds, setup, results, transactions), `Tests/Indicators/`, `Tests/Python/`, `Tests/Research/`. Test data files are in `Tests/TestData/`.

### 9.2 Regression algorithms

* Many algorithms in `Algorithm.CSharp/` implement `IRegressionAlgorithmDefinition` (`Common/Interfaces/IRegressionAlgorithmDefinition.cs:25`). They declare expected `DataPoints`, `AlgorithmHistoryDataPoints`, and an `ExpectedStatistics` dictionary (see `Algorithm.CSharp/BasicTemplateAlgorithm.cs:78-93`).
* `Tests/RegressionTests.cs:28-39` enumerates them (`TestCaseSource`) and runs each with `AlgorithmRunner.RunLocalBacktest` (`Tests/AlgorithmRunner.cs`), then compares actual statistics with the expected ones.
* This makes regression algorithms the best executable documentation in the repo: each one shows a feature in use plus its exact expected outcome.

CI runs them with (`.github/workflows/regression-tests.yml`):

```bash
dotnet build /p:Configuration=Release /v:quiet /p:WarningLevel=1 QuantConnect.Lean.sln
dotnet test ./Tests/bin/Release/QuantConnect.Tests.dll --filter TestCategory=RegressionTests
```

To run one regression algorithm locally, filter by its name, e.g. `--filter "FullyQualifiedName~BasicTemplateAlgorithm"`.

### 9.3 Build commands

The README documents:

```bash
dotnet build
```

at `readme.md:149`, and solution build:

```bash
dotnet build QuantConnect.Lean.sln
```

at `readme.md:165`.

The GitHub Actions workflows use release builds:

```bash
dotnet build /p:Configuration=Release /v:quiet /p:WarningLevel=1 QuantConnect.Lean.sln
```

Examples:

* `.github/workflows/gh-actions.yml:41`
* `.github/workflows/regression-tests.yml:25`
* `.github/workflows/research-regression-tests.yml:42`

### 9.4 General test commands

The standard compiled test assembly is:

```text
Tests/bin/Release/QuantConnect.Tests.dll
```

General CI execution is shown at `.github/workflows/gh-actions.yml:44`:

```bash
dotnet test ./Tests/bin/Release/QuantConnect.Tests.dll \
  --blame-hang-timeout 300seconds \
  --blame-crash
```

Regression tests:

```bash
dotnet test ./Tests/bin/Release/QuantConnect.Tests.dll \
  --filter TestCategory=RegressionTests
```

Research regression tests:

```bash
dotnet test ./Tests/bin/Release/QuantConnect.Tests.dll \
  --filter TestCategory=ResearchRegressionTests
```

`.github/workflows/research-regression-tests.yml:45-46`.

Python-specific test commands and filters are documented in `.github/workflows/virtual-environments.yml:33-83`.

---

## 10. End-to-end architecture summary

A normal backtest follows this path:

```text
Launcher/Program.Main
    ↓
Configuration/Config
    ↓
Composer and configured handler types
    ↓
LeanEngineSystemHandlers
LeanEngineAlgorithmHandlers
    ↓
IJobQueueHandler / Queues.JobQueue
    ↓
Engine.Run
    ↓
ISetupHandler / BacktestingSetupHandler
    ↓
AlgorithmFactory.Loader
    ↓
IAlgorithm / QCAlgorithm
    ↓
IDataFeed / FileSystemDataFeed
    ↓
ISynchronizer → Slice/TimeSlice
    ↓
AlgorithmManager.Run
    ↓
QCAlgorithm.OnData
    ↓
Result, transaction, real-time, history, and shutdown handlers
```

A live run shares the same orchestration but replaces historical data and backtesting services with brokerage-backed services:

```text
BrokerageSetupHandler
LiveTradingDataFeed
LiveTradingRealTimeHandler
BrokerageTransactionHandler
LiveTradingResultHandler
```

These substitutions are configured in the `Launcher/config.json` environment blocks; compare `backtesting` (`Launcher/config.json:373-383`) with `live-paper` (`Launcher/config.json:385-397`).
