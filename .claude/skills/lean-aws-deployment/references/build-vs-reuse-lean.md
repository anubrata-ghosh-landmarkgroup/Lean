# Build vs reuse LEAN: per-feature options

For each feature, compare four options:
- **A. LEAN as-is:** run the engine and write algorithms.
- **B. Extend LEAN:** plug in your own handler or model by config or within the algorithm.
- **C. Reuse LEAN's design or code** inside your own bot.
- **D. An alternative approach.**

Use the `lean-extensibility` and `lean-data-pipeline` skills to verify the LEAN side before recommending.

## Feature matrix
| Feature | LEAN approach (verified seam) | Reuse in a custom bot | Alternatives to consider | Trade-offs |
|---|---|---|---|---|
| Live market data | `IDataQueueHandler.Subscribe` returns an enumerator per subscription (`Common/Interfaces/IDataQueueHandler.cs:37`); the live feed is `LiveTradingDataFeed` (`Engine/DataFeeds/LiveTradingDataFeed.cs:41`). Binance's handler is in the external `Lean.Brokerages.Binance` repo | Copy the idea of a subscription manager plus reconnect, and normalize into your own tick/bar types | Binance.Net, or a raw `ClientWebSocket` with your own reconnect and gap detection | LEAN gives backtest/live parity; a custom client gives more control and fewer dependencies, but you own sequencing, gaps and resubscribe logic |
| Bars and consolidation | Consolidators such as `TradeBarConsolidator` (`Common/Data/Consolidators/TradeBarConsolidator.cs:30`) | Port the consolidator pattern (time-bucketing, emit on boundary) | Use the exchange's closed klines (check the "kline closed" flag in the current Binance stream docs) | Exchange klines are simple and official, but you're tied to their intervals; self-consolidation lets you use custom bars, but bar boundaries need exact time and late-trade handling |
| Indicators | `IndicatorBase<T>` (`Indicators/IndicatorBase.cs:164`), plus helpers in `Algorithm/QCAlgorithm.Indicators.cs` | Reference the `QuantConnect.Indicators` package, or port selected classes with tests | Skender.Stock.Indicators, TA-Lib wrappers | Reusing LEAN keeps verified behavior and tests; watch for LEAN defaults (see `lean-indicator-concepts`) |
| Order management | `BrokerageTransactionHandler` (`Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43`) over `IBrokerage.PlaceOrder` (`Common/Interfaces/IBrokerage.cs:113`) | Reuse the design: order state machine, order events (`Common/Orders/OrderEvent.cs:30`), cancel/replace | Your own order service with an idempotency table (DynamoDB conditional writes) | This is the hardest part to get right: partial fills, unknown status after a timeout, rate limits |
| Risk | Algorithm Framework risk models, e.g. `MaximumDrawdownPercentPerSecurity` (`Algorithm.Framework/Risk/MaximumDrawdownPercentPerSecurity.cs:27`) | Pre-trade checks inside the bot | A separate risk/kill-switch service plus exchange-side limits | In-process checks are fast; an external kill switch survives bot bugs. Use both |
| Startup state | `BrokerageSetupHandler` loads cash (`Engine/Setup/BrokerageSetupHandler.cs:379`), holdings (`:424`) and open orders (`:492`) from the brokerage | Copy the pattern: reconcile with the exchange first, then trade | Restore everything from a database | A DB-only restore can diverge from reality; always reconcile |
| Persistence | `IObjectStore` (`Common/Interfaces/IObjectStore.cs:27`), default `LocalObjectStore` | A key-value interface backed by DynamoDB/S3 | Event sourcing (journal plus snapshots) | Plain KV is simple; a journal gives an audit trail and replay |
| Backtesting | `FileSystemDataFeed` plus the LEAN data format, fill/fee/slippage models | Use LEAN only for backtests, and your bot for live | vectorbt/backtrader (Python), or a custom event replay over Parquet | Separate engines break parity; if you go custom, replay the same event code over captured data |
| Results and logging | `ILogHandler` (`Logging/ILogHandler.cs:25`), `IResultHandler`, `IMessagingHandler` | Structured JSON logs to stdout, plus metrics | OpenTelemetry/ADOT, CloudWatch EMF | Use stdout and the awslogs driver first; add a custom handler only when needed |

## How to decide
- **Choose A or B** when you value tested backtest/live parity, many asset types, and LEAN's reality models more than a small footprint.
- **Choose C or D** when you trade one exchange with a few strategies, want minimal latency and dependencies, or need an architecture LEAN doesn't fit, such as a distributed or event-driven design.
- **A hybrid is common:** use LEAN for research and backtests, and run a lean custom live bot that reuses LEAN's indicator package and consolidation logic. Then add a parity test that replays captured data through both and compares the signals.

## License checklist (not legal advice)
LEAN is licensed under Apache-2.0 (`LICENSE`), and the Binance plugin repo is also Apache-2.0. Before you copy or modify code:
- Keep the license and copyright notices.
- Include a copy of the license with distributions.
- Mark the files you changed.
- Check every third-party dependency's license separately.
- Get legal advice for commercial distribution.
