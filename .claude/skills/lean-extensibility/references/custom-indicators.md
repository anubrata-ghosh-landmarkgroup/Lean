# LEAN extensibility: Custom technical indicators

> Verified against the LEAN working tree (October 2026). Paths are repo-relative; line numbers may drift, so re-check before quoting.

## 1. Custom technical indicators

### Purpose

Implement a reusable indicator that consumes LEAN data, maintains state, exposes readiness, supports reset, and can optionally be registered with an algorithm’s subscription pipeline.

The core indicator hierarchy is in:

- `Indicators/IndicatorBase.cs`
- `Indicators/Indicator.cs`
- `Indicators/BarIndicator.cs`
- `Indicators/TradeBarIndicator.cs`
- `Indicators/WindowIndicator.cs`

The non-generic `IndicatorBase` exposes `Name`, `Samples`, `Current`, `Previous`, `IsReady`, `Reset()`, `Update(IBaseData)`, and the `Updated` event (`Indicators/IndicatorBase.cs:18-130`).

### Choose the base class

| Input type | Recommended base |
|---|---|
| `IndicatorDataPoint` or another scalar data point | `IndicatorBase<IndicatorDataPoint>` or `Indicator` |
| `IBaseDataBar` | `BarIndicator` |
| `TradeBar` | `TradeBarIndicator` |
| A rolling window of inputs | `WindowIndicator<T>` |
| Indicator requiring a declared warm-up period | Also implement `IIndicatorWarmUpPeriodProvider` |

Existing examples include:

- Scalar input: `Indicators/RelativeMovingAverage.cs`
- Trade-bar input: `Indicators/AccumulationDistribution.cs`
- Bar input: `Indicators/InternalBarStrength.cs`
- Window input: `Indicators/ChandeMomentumOscillator.cs`
- Composite indicator: `Indicators/DerivativeOscillator.cs`

### Minimal scalar indicator

The exact generic `IndicatorBase<T>` update pipeline and abstract `ComputeNextValue` declaration are implemented in `Indicators/IndicatorBase.cs`. Existing scalar indicators override `ComputeNextValue(IndicatorDataPoint)`; see `Indicators/RelativeMovingAverage.cs:77`.

A minimal pattern is:

```csharp
using QuantConnect.Data;
using QuantConnect.Indicators;

public sealed class DoubleValue : IndicatorBase<IndicatorDataPoint>,
    IIndicatorWarmUpPeriodProvider
{
    public DoubleValue(string name)
        : base(name)
    {
    }

    public int WarmUpPeriod => 1;

    public override bool IsReady => Samples > 0;

    protected override decimal ComputeNextValue(IndicatorDataPoint input)
    {
        return 2m * input.Value;
    }

    public override void Reset()
    {
        base.Reset();
    }
}
```

`ComputeNextValue` is the state-transition hook used by concrete indicators. Existing implementations verify the pattern, including:

- `Indicators/RelativeMovingAverage.cs:77`
- `Indicators/McClellanOscillator.cs:91`
- `Indicators/AccumulationDistribution.cs:59`

Do not assume `Samples > 0` is sufficient for every indicator. Windowed and period-based indicators generally derive readiness from an internal rolling indicator or window.

### Minimal trade-bar indicator

`TradeBarIndicator` is the appropriate base when the input must be a `TradeBar`. Existing examples include `Indicators/AccumulationDistribution.cs` and `Indicators/MoneyFlowIndex.cs`.

```csharp
using QuantConnect.Data.Market;
using QuantConnect.Indicators;

public sealed class TypicalPriceIndicator : TradeBarIndicator,
    IIndicatorWarmUpPeriodProvider
{
    public TypicalPriceIndicator(string name)
        : base(name)
    {
    }

    public int WarmUpPeriod => 1;

    public override bool IsReady => Samples > 0;

    protected override decimal ComputeNextValue(TradeBar input)
    {
        return (input.High + input.Low + input.Close) / 3m;
    }

    public override void Reset()
    {
        base.Reset();
    }
}
```

Verify the exact constructor and override shape against the current `Indicators/TradeBarIndicator.cs` and a nearby implementation before compiling a new indicator.

### Window indicator

Use `WindowIndicator<T>` when the computation requires the latest N inputs. Existing code using a window-specific `ComputeNextValue` is in:

- `Indicators/ChandeMomentumOscillator.cs:66`
- `Indicators/IndicatorBase.cs`

The window overload receives an `IReadOnlyWindow<T>` and the new input. A representative shape is:

```csharp
public sealed class RangeSum : WindowIndicator<IndicatorDataPoint>
{
    public RangeSum(string name, int period)
        : base(name, period)
    {
    }

    public override bool IsReady => Window.IsReady;

    protected override decimal ComputeNextValue(
        IReadOnlyWindow<IndicatorDataPoint> window,
        IndicatorDataPoint input)
    {
        return window.Sum(x => x.Value);
    }

    public override void Reset()
    {
        base.Reset();
    }
}
```

The exact available `Window` members and constructor overloads must be checked against `Indicators/WindowIndicator.cs`; the existing `ChandeMomentumOscillator` implementation is the safest copy source.

### Warm-up period

Indicators that provide a deterministic warm-up period implement `IIndicatorWarmUpPeriodProvider`. Search examples with:

```text
Indicators/IndicatorBase.cs
Common/Indicators/IIndicatorWarmUpPeriodProvider.cs
```

A warm-up provider should return the number of samples needed before the indicator is expected to be ready. Do not return the period merely because it is a constructor parameter unless the indicator’s actual state requires exactly that many observations.

### Reset behavior

`IndicatorBase.Reset()` is abstract at the non-generic level (`Indicators/IndicatorBase.cs:70-78`). Concrete indicators must reset all child indicators, windows, counters, and cached values.

For example, composite indicators should reset every component. The repository has a reset contract suite:

- `Tests/Indicators/IndicatorResetContractTests.cs`
- `Tests/Indicators/PythonIndicatorResetTests.cs`

### Composite indicators

A composite indicator is normally implemented by composing existing indicators and forwarding updates through indicator extensions or consolidators.

Existing examples:

- `Indicators/DerivativeOscillator.cs`
- `Indicators/IndicatorExtensions.cs`
- `Indicators/MovingAverageConvergenceDivergence.cs`

A composite must:

1. Keep child indicators as fields.
2. Define readiness from the relevant child indicators.
3. Ensure updates reach all children in the correct order.
4. Reset every child.
5. Avoid updating the same child twice through multiple registration paths.

### Add an algorithm helper

The built-in helper methods are in:

- `Algorithm/QCAlgorithm.Indicators.cs`

Existing helpers construct an indicator and call:

```csharp
InitializeIndicator(indicator, resolution, selector, symbol);
```

The file contains many verified examples, including:

- `Algorithm/QCAlgorithm.Indicators.cs:91`
- `Algorithm/QCAlgorithm.Indicators.cs:174`
- `Algorithm/QCAlgorithm.Indicators.cs:233`
- `Algorithm/QCAlgorithm.Indicators.cs:1651-1656`

The helper pattern is generally:

```csharp
public TypicalPriceIndicator TYP(
    Symbol symbol,
    Resolution? resolution = null,
    Func<IBaseData, decimal> selector = null)
{
    var indicator = new TypicalPriceIndicator($"TYP({symbol})");
    InitializeIndicator(indicator, resolution, selector, symbol);
    return indicator;
}
```

Use the exact overload conventions of the nearest existing helper. Some helpers use a `TradeBar` selector, multiple symbols, or special consolidator logic. `RegisterIndicator` is used in this file and by algorithm APIs; search `Algorithm/QCAlgorithm.Indicators.cs` for the current overload before adding a helper.

### Register directly from an algorithm

A custom indicator can be instantiated and registered without adding a LEAN helper:

```csharp
private TypicalPriceIndicator _typical;

public override void Initialize()
{
    var symbol = AddEquity("SPY", Resolution.Minute).Symbol;

    _typical = new TypicalPriceIndicator("SPY Typical Price");
    RegisterIndicator(symbol, _typical, Resolution.Minute);
}
```

The exact `RegisterIndicator` overloads are defined on `QCAlgorithm` and used throughout `Algorithm/QCAlgorithm.Indicators.cs`.

For indicators consuming non-default data, provide an explicit selector or consolidator matching the indicator input type.

### Python use

Python algorithms can use built-in indicator helpers exposed by the Python algorithm wrapper. The wrapper is implemented in:

- `Algorithm/QCAlgorithm.Python.cs`

For a custom C# indicator in a Python algorithm, the assembly must be available to the Python runtime and the class must be instantiated through the supported Python/.NET interop path. The repository verifies Python wrappers for algorithm APIs, but this checkout does not contain a general recipe exposing an arbitrary third-party indicator class directly to Python. Do not assume a custom C# indicator is automatically importable as a Python module.

Python-native custom indicators should follow the Python indicator wrapper and tests in:

- `Indicators/PythonIndicator.cs`
- `Tests/Indicators/PythonIndicatorResetTests.cs`

### Tests

Copy the structure of:

- `Tests/Indicators/TrueStrengthIndexTests.cs`
- `Tests/Indicators/LinearWeightedMovingAverageTests.cs`
- `Tests/Indicators/VariableIndexDynamicAverageTests.cs`

The common test base is `CommonIndicatorTests<T>`. Existing tests commonly specify a reference CSV:

```csharp
protected override string TestFileName => "spy_tsi.csv";
```

Reference files are under:

- `Tests/TestData`

CSV generation conventions are demonstrated by:

- `Tests/TestData/generate_reference_data_from_talib.py`
- `Tests/TestData/generate_reference_data_from_tulip.py`

Test at least:

- initial readiness;
- expected values against reference data;
- reset;
- insufficient input;
- zero, negative, and missing/invalid input behavior where applicable;
- warm-up period;
- composite-child reset.

### Pitfalls

- Forgetting `Reset()` on child indicators.
- Registering an indicator twice.
- Using a `TradeBar` indicator with a scalar selector.
- Declaring `IsReady` based only on `Samples` when the algorithm needs a full period.
- Returning a wrong `WarmUpPeriod`.
- Assuming an indicator helper exists in `QCAlgorithm.Indicators.cs` when only direct registration is available.
- Adding a helper without matching the existing `InitializeIndicator` overload.
