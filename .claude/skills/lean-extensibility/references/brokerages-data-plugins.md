# LEAN extensibility: Brokerage integration, custom data, providers/object store, plugin DLLs

> Verified against the LEAN working tree (October 2026). Paths are repo-relative; line numbers may drift, so re-check before quoting.

## 6. New brokerage integration

### Interfaces and base classes

Core brokerage abstractions:

- `Common/Interfaces/IBrokerage.cs:29`
- `Common/Interfaces/IBrokerageFactory.cs:29`
- `Brokerages/Brokerage.cs:39`
- `Brokerages/BrokerageFactory.cs:27`

`Brokerage` is an abstract `IBrokerage` implementation.

Brokerage setup and transactions:

- `Engine/Setup/BrokerageSetupHandler.cs`
- `Engine/TransactionHandlers/BrokerageTransactionHandler.cs`

The setup handler obtains and applies brokerage configuration; the source shows brokerage model setup at `Engine/Setup/BrokerageSetupHandler.cs:239`.

### High-level recipe

1. Implement a concrete brokerage derived from `Brokerage`.
2. Implement connection, account, holdings, order submission, cancellation, updates, and events required by `IBrokerage`.
3. Implement a `BrokerageFactory`.
4. Register/export the factory and brokerage types.
5. Add brokerage model behavior (`IBrokerageModel`) if the brokerage’s fees, leverage, order types, or fills differ.
6. Add configuration and brokerage-name mapping.
7. Test through brokerage and transaction-handler tests.

### Paper brokerage

The in-repository paper implementation is:

- `Brokerages/Paper/PaperBrokerage.cs`
- `Brokerages/Paper/PaperBrokerageFactory.cs`

`PaperBrokerage` derives from `BacktestingBrokerage` (`Brokerages/Paper/PaperBrokerage.cs:29`).

Use it as the minimal end-to-end example, but do not treat paper execution as a live brokerage connection model.

### Separate brokerage repositories

The repository’s core abstractions support brokerages, but most production brokerages are maintained separately in repositories such as `Lean.Brokerages.*`. This checkout only verifies the abstraction/factory locations and the paper implementation; implementation details for external brokerage repositories are outside this source tree.

### Transaction handler

`BrokerageTransactionHandler` processes order requests and brokerage events:

- `Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43`
- construction at `:160`
- order processing examples at `:306` and later

A new brokerage must correctly produce order events and account/holding updates understood by this transaction handler.

---

## 7. Custom data source

### Base class

Custom data is based on `BaseData` and related data types under:

- `Common/Data/`
- `Common/Data/Market/`
- `Data/`

Search existing custom data implementations with:

```text
class .*: BaseData
```

A custom data type subclasses `BaseData` and overrides `GetSource` (where to read) and `Reader` (how to parse one line). The real, complete example to copy is the nested `Bitcoin` class in `Algorithm.CSharp/CustomDataRegressionAlgorithm.cs:163-277`: it returns a REST source in live mode (line 218) and a remote CSV in backtests (line 223). Other examples: `Algorithm.CSharp/CustomDataBitcoinAlgorithm.cs`, `Algorithm.CSharp/CustomDataNIFTYAlgorithm.cs`, `Algorithm.CSharp/CustomDataObjectStoreRegressionAlgorithm.cs`.

Minimal compiling skeleton (verified to build against this repo):

```csharp
using System;
using System.Globalization;
using QuantConnect;
using QuantConnect.Data;

public class MyData : BaseData
{
    public decimal Open { get; set; }

    public override SubscriptionDataSource GetSource(
        SubscriptionDataConfig config,
        DateTime date,
        bool isLiveMode)
    {
        if (isLiveMode)
        {
            // Polled repeatedly by LiveCustomDataSubscriptionEnumeratorFactory
            return new SubscriptionDataSource("https://example.com/api/latest", SubscriptionTransportMedium.Rest);
        }
        // One file per day under the data folder (backtest)
        var path = $"custom/mydata/{config.Symbol.Value.ToLowerInvariant()}/{date:yyyyMMdd}.csv";
        return new SubscriptionDataSource(path, SubscriptionTransportMedium.LocalFile);
    }

    public override BaseData Reader(
        SubscriptionDataConfig config,
        string line,
        DateTime date,
        bool isLiveMode)
    {
        // Return null to skip headers or malformed lines
        if (string.IsNullOrWhiteSpace(line) || !char.IsDigit(line[0]))
        {
            return null;
        }
        var csv = line.Split(',');
        var open = decimal.Parse(csv[1], CultureInfo.InvariantCulture);
        return new MyData
        {
            Symbol = config.Symbol,
            Time = DateTime.ParseExact(csv[0], "yyyyMMdd HH:mm", CultureInfo.InvariantCulture),
            Period = TimeSpan.FromMinutes(1),
            Open = open,
            Value = decimal.Parse(csv[4], CultureInfo.InvariantCulture)
        };
    }
}
```

Notes:
- `Value` is inherited from `BaseData` (it is what indicators and `Price` use). Do not redeclare it.
- `Period` sets `EndTime = Time + Period`; LEAN emits the point at `EndTime`, which prevents look-ahead bias.
- Override `RequiresMapping()`, `IsSparseData()`, `DefaultResolution()`, or `SupportedResolutions()` when needed; see `Common/Data/BaseData.cs`.

### Pipeline

Custom data enters the normal subscription pipeline:

- `Engine/DataFeeds/IDataFeed.cs`
- `Engine/DataFeeds/FileSystemDataFeed.cs`
- `Engine/DataFeeds/BaseSubscriptionDataSourceReader.cs`
- `Engine/DataFeeds/UniverseSelection.cs`

`BaseSubscriptionDataSourceReader` receives an `IObjectStore` (`Engine/DataFeeds/BaseSubscriptionDataSourceReader.cs:44-55`), so custom data can participate in object-store-backed sources where supported.

### Wiring

Use the algorithm custom-data API, typically:

```csharp
var symbol = AddData<MyData>("MYDATA", Resolution.Minute).Symbol;
```

`AddData<T>` overloads are in `Algorithm/QCAlgorithm.cs`. Read the data in `OnData(Slice slice)` via `slice.Get<MyData>()` or `slice[symbol]`.

### Pitfalls

- Return correct `Time`, `EndTime`, and `Symbol`.
- Match the configured resolution and timezone.
- Avoid parsing headers as data.
- Handle missing files and malformed rows.
- Ensure live and backtest source behavior are both considered.

---

## 8. Custom history provider, data provider, or object store

## 8.1 Object store

Interface:

- `Common/Interfaces/IObjectStore.cs:26-27`

`IObjectStore` is disposable and enumerable over:

```csharp
IEnumerable<KeyValuePair<string, byte[]>>
```

Implementations and consumers can be found by searching:

```text
IObjectStore
```

A database/S3 object store should implement:

- key existence/listing;
- byte retrieval;
- byte persistence;
- deletion;
- disposal;
- any synchronization semantics required by the interface.

Do not assume the object store stores text or JSON; the verified interface exposes byte arrays.

## 8.2 Data provider

Interface:

- `Common/Interfaces/IDataProvider.cs:27`

Consumers include:

- `Engine/DataFeeds/FileSystemDataFeed.cs`
- `Engine/DataFeeds/UniverseSelection.cs`
- `Engine/DataFeeds/Queues/FakeDataQueue.cs`

Implement a provider that supplies the source stream/contents expected by the interface. Copy an existing provider and test local files, missing data, and disposal.

## 8.3 History provider

Interface:

- `Common/Interfaces/IHistoryProvider.cs:28`

A brokerage-backed history implementation exists at:

- `Engine/HistoricalData/BrokerageHistoryProvider.cs`

History providers are integrated through the history-provider manager/composer path. A custom provider must implement the interface’s initialization, history request, and data-event behavior exactly as declared in the current checkout.

Because the complete interface declaration was not read here, its method signatures are intentionally not reproduced.

### Wiring

History/data providers are normally engine components resolved through Composer rather than algorithm-level setters. Verify the current engine setup/configuration path before selecting a custom provider.

---

## 9. Load custom handlers from a separate DLL

### Composer

LEAN uses MEF/Composer for exported components. The logging startup path demonstrates type-name resolution:

```csharp
Composer.Instance.GetExportedValueByTypeName<ILogHandler>(...)
```

at:

- `Engine/Initializer.cs:48`

Interfaces such as `ILogHandler`, `IMessagingHandler`, `IObjectStore`, and brokerage factory interfaces use inherited exports or are consumed through Composer.

### DLL directory configuration

The exact command-line option is registered as:

- `Configuration/LeanArgumentParser.cs:67`

```text
composer-dll-directory
```

Use this option to point Composer at a directory containing the custom assembly.

Example command-line shape:

```text
--composer-dll-directory /path/to/custom/plugins
```

The exact launcher command-line syntax and whether the setting is represented in a particular environment JSON should be checked in the deployment configuration used by the host.

### Plugin requirements

A plugin DLL should:

1. Reference the same LEAN assemblies/version as the host.
2. Implement a discoverable interface.
3. Export the concrete class where required by Composer.
4. Have a public constructor compatible with Composer’s activation.
5. Avoid loading conflicting dependency versions.

For a log handler:

```csharp
[InheritedExport(typeof(ILogHandler))]
public sealed class DatabaseLogHandler : ILogHandler
{
    // ...
}
```

The interface itself is already marked with `InheritedExport` in `Logging/ILogHandler.cs:24`.

Then configure:

```json
{
  "log-handler": "MyCompany.DatabaseLogHandler"
}
```

with the plugin directory supplied through `composer-dll-directory`.

### Config environments

The repository contains launcher configuration under:

- `Launcher/config.json`

Environment-specific configuration files should be checked in the deployment directory. The verified default `log-handler` key is at `Launcher/config.json:35`.

Do not assume every plugin setting belongs in `config.json`; command-line options such as `composer-dll-directory` are defined by `LeanArgumentParser`.
