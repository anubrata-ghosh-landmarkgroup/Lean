---
name: lean-extensibility
description: 'Recipes for customizing and extending QuantConnect LEAN. Use when asking how to write a custom technical indicator, log to a database or other sink (ILogHandler), push results or orders to an external system (IResultHandler, IMessagingHandler), write custom fill, fee, slippage, buying-power or brokerage models, Algorithm Framework models (alpha, portfolio construction, execution, risk, universe selection), integrate a brokerage, add a custom data source, history provider, data provider or object store, or load custom handlers from a separate DLL via Composer.'
---

# LEAN Extensibility

## When to use
- "How do I implement X that LEAN doesn't provide?"
- "Which interface do I implement, and how do I wire it in?"
- "Can I do this without modifying LEAN's source?"

## Three ways to extend (pick the lightest that works)
1. **Inside the algorithm (no LEAN changes):** indicators, consolidators, custom data (`BaseData`), security models (`security.SetFillModel/SetFeeModel/SetSlippageModel/SetBuyingPowerModel`, `SetSecurityInitializer`, `SetBrokerageModel`), and framework models (`SetAlpha/SetPortfolioConstruction/SetExecution/SetRiskManagement/SetUniverseSelection`).
2. **Swap an engine handler by config (no LEAN changes):** implement the interface in your own assembly, then set the type name in `Launcher/config.json` (`log-handler`, `messaging-handler`, `result-handler`, `data-provider`, `object-store`, `data-queue-handler`, `history-provider`, `data-aggregator`, ...). Load it with `composer-dll-directory` (`Configuration/LeanArgumentParser.cs:67`, `Common/Util/Composer.cs:62`).
3. **Modify LEAN itself:** only when no extension point exists. Add a regression algorithm and tests.

## Procedure
1. Find the goal in [the change map](./references/change-map.md) to get the interface, the file to copy, and the wiring.
2. Open the matching recipe:
   - [Custom indicators](./references/custom-indicators.md): base classes, compiled skeletons, `QCAlgorithm.Indicators.cs` helpers, `CommonIndicatorTests<T>`. For what existing indicators measure and how they compare (to decide whether you need a custom one at all), use `lean-indicator-concepts`.
   - [Log, result, and messaging handlers](./references/logging-results-messaging.md): includes the verified path an algorithm's `Log()` call takes to `ILogHandler` (for database logging).
   - [Trading models and Algorithm Framework](./references/trading-models-and-framework.md)
   - [Brokerages, custom data, providers, object store, plugin DLLs](./references/brokerages-data-plugins.md). Only if the user explicitly asks to back the object store with AWS (DynamoDB, DocumentDB, ElastiCache, S3) or host LEAN on AWS, also load `lean-aws-deployment` ([state persistence](../lean-aws-deployment/references/state-persistence.md)).
3. Copy the named existing implementation instead of starting from scratch, and check its signatures in the current source.
4. Cite the official docs via `lean-api-docs`. Key pages: Writing Algorithms › Indicators › Custom Indicators, Reality Modeling (Trade Fills, Slippage, Transaction Fees, Brokerages, Buying Power), Algorithm Framework, Logging, Object Store; LEAN Engine › Contributions (Indicators, Datasets, Brokerages) for adding features to LEAN itself.
5. Point to the tests to mirror (`Tests/Indicators/`, `Tests/Common/`, `Tests/Engine/`) and suggest a small regression algorithm to prove the change.
