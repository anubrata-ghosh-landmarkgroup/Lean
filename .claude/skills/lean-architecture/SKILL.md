---
name: lean-architecture
description: 'Map of the QuantConnect LEAN engine architecture. Use when asking what a project in QuantConnect.Lean.sln does, how projects depend on each other, how LEAN starts up (Launcher, Engine, AlgorithmManager), how handlers are plugged in via Launcher/config.json and Composer, how config environments (backtesting, live-paper, live-*) work, how C# and Python algorithms are loaded, the Algorithm Framework layout, or how tests and regression algorithms work.'
---

# LEAN Architecture

## When to use
- "What does project X do?" / "Where does Y live?"
- "How does LEAN start / what happens when I run the Launcher?"
- "What is pluggable, and how do I swap an implementation?"
- "How do backtesting and live differ at the engine level?"
- "How are Python algorithms run?" / "How do regression tests work?"

## Mental model (verified)
1. **Interfaces live low, implementations high.** Contracts are in `Common/Interfaces/` (plus engine-only ones in `Engine/`). `Launcher/config.json` names the implementation types, and `Common/Util/Composer.cs` instantiates them by type name.
2. **Two handler aggregates.** `Engine/LeanEngineSystemHandlers.cs` holds process-wide services (Api, Notify/messaging, JobQueue, LeanManager). `Engine/LeanEngineAlgorithmHandlers.cs` holds per-job services (Results, Setup, DataFeed, Transactions, RealTime, map/factor/data providers, ObjectStore, ...).
3. **Environments switch implementations.** `"environment"` (`Launcher/config.json:9`) selects a block under `"environments"` (line 370). `Configuration/Config.cs` looks keys up in that block first, then falls back to the top level.
4. **One main loop for both modes.** `Engine/AlgorithmManager.cs` `Run` consumes `TimeSlice`s from the synchronizer and calls `OnData`. Backtest and live differ only in the handlers that feed it.

## Startup in one breath
`Launcher/Program.cs` `Main` → `Engine/Initializer.cs` (sets log handler, line 48) → build handler aggregates → `JobQueue.NextJob` → `new Engine(...).Run(job, ...)` (`Launcher/Program.cs:107-108`) → setup handler creates the algorithm via `AlgorithmFactory/Loader.cs` (`Engine/Engine.cs:126`) → `Setup` (line 269) → `AlgorithmManager.Run` (`Engine/Engine.cs:355`) → shutdown.

## Procedure
1. Pick the reference that matches the question and read only the relevant section:
   - [Project map and dependency layers](./references/project-map.md): all 23 projects, purpose, key files, verified references.
   - [Engine startup, Composer, handlers, config environments](./references/engine-startup.md)
   - [Algorithm side, time slices, Python, tests, end-to-end summary](./references/algorithm-python-tests.md)
2. Open the cited source files and confirm the line numbers before quoting them. They drift as upstream changes.
3. For the official, user-facing explanation, use `lean-api-docs`. Good starting pages: LEAN Engine › Getting Started (system overview), Writing Algorithms › Key Concepts › Algorithm Engine / Time Modeling / Event Handlers / Python and LEAN, and Lean CLI › Backtesting.
4. If the question is about data flow, switch to the `lean-data-pipeline` skill. If it's about changing behavior, switch to `lean-extensibility`.

## Handy facts
- Build: `dotnet build QuantConnect.Lean.sln`. Run the default backtest: `cd Launcher/bin/Debug && dotnet QuantConnect.Lean.Launcher.dll` (uses `Launcher/config.json`).
- Regression algorithms implement `IRegressionAlgorithmDefinition` (`Common/Interfaces/IRegressionAlgorithmDefinition.cs`) and are run by `Tests/RegressionTests.cs`. They are the best executable examples of any feature: search `Algorithm.CSharp/` for the API you're studying.
- After `git pull`, run [verify_references.py](./scripts/verify_references.py) from the repo root to find notes whose cited files or line numbers have moved.
