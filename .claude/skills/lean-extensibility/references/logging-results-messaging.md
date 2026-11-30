# LEAN extensibility: Custom log, result, and messaging handlers

> Verified against the LEAN working tree (October 2026). Paths are repo-relative; line numbers may drift, so re-check before quoting.

## 2. Custom log handler

### Purpose

A log handler receives LEAN log messages and can persist them to a database, queue, file, or external service.

The interface is:

- `Logging/ILogHandler.cs:24-47`

```csharp
public interface ILogHandler : IDisposable
{
    void Error(string text);
    void Debug(string text);
    void Trace(string text);
    void Report(string text);
}
```

### Existing implementations

Copy from one of:

- `Logging/ConsoleLogHandler.cs`
- `Logging/FileLogHandler.cs`
- `Logging/CompositeLogHandler.cs`
- `Logging/QueueLogHandler.cs`
- `Logging/FunctionalLogHandler.cs`

`ConsoleLogHandler` writes log output to the console (`Logging/ConsoleLogHandler.cs:23-44`).

`FileLogHandler` writes to a file (`Logging/FileLogHandler.cs:23-51`).

`CompositeLogHandler` composes child handlers. Its default constructor uses:

```csharp
new ConsoleLogHandler(), new FileLogHandler()
```

as shown in `Logging/CompositeLogHandler.cs:23-39`.

### Database handler skeleton

```csharp
using System;
using System.Collections.Concurrent;
using System.Threading;
using QuantConnect.Logging;

public sealed class DatabaseLogHandler : ILogHandler
{
    private readonly BlockingCollection<(string Level, string Text)> _queue = new();
    private readonly Thread _writer;
    private volatile bool _disposed;

    public DatabaseLogHandler()
    {
        _writer = new Thread(WriteLoop)
        {
            IsBackground = true,
            Name = "DatabaseLogHandler"
        };
        _writer.Start();
    }

    public void Error(string text) => Enqueue("ERROR", text);
    public void Debug(string text) => Enqueue("DEBUG", text);
    public void Trace(string text) => Enqueue("TRACE", text);
    public void Report(string text) => Enqueue("REPORT", text);

    private void Enqueue(string level, string text)
    {
        if (!_disposed)
        {
            _queue.TryAdd((level, text));
        }
    }

    private void WriteLoop()
    {
        foreach (var item in _queue.GetConsumingEnumerable())
        {
            // Batch rows and write them using an application-owned database client.
        }
    }

    public void Dispose()
    {
        if (_disposed) return;

        _disposed = true;
        _queue.CompleteAdding();
        _writer.Join();
        _queue.Dispose();
    }
}
```

This is a structural skeleton only. The repository does not define a database client or batching policy.

### Register at startup

LEAN initializes the global handler in:

- `Engine/Initializer.cs:48`

```csharp
Log.LogHandler = Composer.Instance.GetExportedValueByTypeName<ILogHandler>(
    Config.Get("log-handler", "CompositeLogHandler"));
```

The default configuration is:

- `Launcher/config.json:35`

```json
"log-handler": "QuantConnect.Logging.CompositeLogHandler"
```

Set the configuration value to the fully qualified type name of the custom handler:

```json
{
  "log-handler": "MyCompany.Lean.DatabaseLogHandler"
}
```

The handler must be discoverable by MEF/Composer.

### Composite behavior

`CompositeLogHandler` accepts child handlers through a `params ILogHandler[]` constructor (`Logging/CompositeLogHandler.cs:36-39`). Its purpose is to forward messages to multiple handlers. Use it when the database should receive logs in addition to console/file output.

Do not infer that the `log-handler` configuration automatically creates arbitrary child lists. The verified startup path resolves one handler by type name. To compose custom children, expose a custom composite type or use the existing composite’s constructor through a custom exported wrapper.

### Algorithm and system logs

Algorithm-level logging is called through the algorithm API, including `Log()`, `Debug()`, and `Error()`. The logging extension methods are in:

- `Logging/ILogHandlerExtensions.cs`

System components also call `Log.Debug`, `Log.Trace`, and `Log.Error`; examples include:

- `Engine/TransactionHandlers/BrokerageTransactionHandler.cs`
- `Engine/Initializer.cs`

A log handler receives the global log stream. Result handling and messaging are separate interfaces and should not be conflated with `ILogHandler`.

`FunctionalLogHandler` explicitly demonstrates forwarding log output to callbacks, including a report callback:

- `Logging/FunctionalLogHandler.cs:23-57`

### Async batching considerations

- Use a bounded queue to prevent unlimited memory growth.
- Never block the trading thread on a slow database.
- Flush on `Dispose()`.
- Handle database failure without recursively logging through the same handler.
- Preserve ordering if consumers depend on it.
- Include timestamps/job identifiers in the stored record if available from the caller; `ILogHandler` itself receives only the formatted text.

### Tests

Existing handler tests should be located by searching:

```text
Tests/**/LogHandler*.cs
Tests/**/Logging*.cs
```

At minimum, test each interface method, disposal, queue draining, and failure behavior. This checkout’s verified implementation examples are the handler classes listed above.

---

## 3. Custom result handler or messaging handler

### Messaging handler

The verified interface is:

- `Common/Interfaces/IMessagingHandler.cs`

It is exported with MEF and declares:

```csharp
public interface IMessagingHandler : IDisposable
{
    bool HasSubscribers { get; set; }

    void Initialize(MessagingHandlerInitializeParameters initializeParameters);

    void SetAuthentication(AlgorithmNodePacket job);

    void Send(Packet packet);

    void SendNotification(Notification notification);
}
```

Existing implementations:

- `Messaging/Messaging.cs`
- `Messaging/EventMessagingHandler.cs`
- `Messaging/StreamingMessageHandler.cs`

Recipe:

1. Implement `IMessagingHandler`.
2. Initialize credentials/configuration in `Initialize`.
3. Store job/authentication context in `SetAuthentication`.
4. Serialize or forward `Packet` and `Notification` in `Send` / `SendNotification`.
5. Return `HasSubscribers == false` when delivery is not configured.
6. Dispose network clients and worker threads.

### Result handler

- Interface: `Engine/Results/IResultHandler.cs:36` (`public interface IResultHandler : IStatisticsService`). Key members: `Initialize(ResultHandlerInitializeParameters)` (line 71), `SetAlgorithm` (129), `DebugMessage` / `LogMessage` / `ErrorMessage` / `RuntimeError` (77-109), `OrderEvent(OrderEvent)` (163), `Sample(DateTime)` (122), `SendStatusUpdate` (136), `RuntimeStatistic` (143), `SaveResults` (180), `ProcessSynchronousEvents` (173), `Exit` (168).
- Base class to derive from: `Engine/Results/BaseResultsHandler.cs:43` (owns the `Messages` packet queue, `LogStore`, charts, statistics, and the `MessagingHandler` property at line 263).
- Implementations: `Engine/Results/BacktestingResultHandler.cs`, `Engine/Results/LiveTradingResultHandler.cs`, `Engine/Results/RegressionResultHandler.cs`.
- Wire it with the `result-handler` key in the environment block of `Launcher/config.json`.

Prefer **subclassing** `BacktestingResultHandler` or `LiveTradingResultHandler` and overriding the virtual members you need (e.g. `OrderEvent`, `LogMessage`) over implementing `IResultHandler` from scratch.

### How algorithm log messages flow (verified)

```text
QCAlgorithm.Log/Debug/Error(message)            Algorithm/QCAlgorithm.cs:2931, 2981, 3030 (enqueue into _logMessages, etc.)
  -> BaseResultsHandler.ProcessAlgorithmLogs     Engine/Results/BaseResultsHandler.cs:1366-1368
       -> Messages.Enqueue(LogPacket/DebugPacket/HandledErrorPacket)
       -> AddToLogStore(message)                 Engine/Results/BaseResultsHandler.cs:1350 (kept in memory)
  -> result handler thread: Messages.TryDequeue -> MessagingHandler.Send(packet)
                                                 Engine/Results/BacktestingResultHandler.cs:137-139
  -> default Messaging.Send                      Messaging/Messaging.cs:64-88
       -> Log.Trace("Log: ...") / Log.Trace("Debug: ...") / Log.Error(...)
  -> Log.LogHandler (your ILogHandler)           set in Engine/Initializer.cs:48 from "log-handler"
At exit: LogStore is written to "<algorithmId>-log.txt" by SaveLogs   Engine/Results/BacktestingResultHandler.cs:789
```

Consequences for "persist logs to a database":

- A custom `ILogHandler` (set via `log-handler`) receives **engine logs and algorithm logs**, as long as the default `QuantConnect.Messaging.Messaging` handler is used. This is the simplest option.
- If you also replace `messaging-handler`, algorithm messages only reach `ILogHandler` if your messaging handler logs them too. Alternatively, write packets to the database in `Send(Packet)` directly. That gives you structured `LogPacket`/`OrderEventPacket`/result packets instead of plain strings.
- To stop writing the per-algorithm log file, override `SaveLogs` (or `AddToLogStore`) in a result-handler subclass.

### Recommended architecture

```text
algorithm
  -> result packets / runtime statistics / order events
  -> IResultHandler
  -> optional IMessagingHandler / external sink
```

Do not use `ILogHandler` as a substitute for a result handler when consumers need structured orders, charts, statistics, or packets.
