# LEAN extensibility: Fill/fee/slippage/buying-power/brokerage models and Algorithm Framework models

> Verified against the LEAN working tree (October 2026). Paths are repo-relative; line numbers may drift, so re-check before quoting.

## 4. Custom algorithm models

## 4.1 Fill model

### Interface and base class

- `Common/Orders/Fills/IFillModel.cs`
- `Common/Orders/Fills/FillModel.cs`

The interface is `IFillModel`; the standard implementation base is `FillModel`.

Existing implementations are under:

- `Common/Orders/Fills`

Copy `FillModel` or a specialized implementation in that directory. A fill model must calculate order fills from security data, order state, and exchange/market conditions.

### Wiring

Set it on a security:

```csharp
security.SetFillModel(new MyFillModel());
```

The exact `Security` API should be checked against the current `Common/Securities/Security.cs` and existing calls in `Algorithm/`.

### Pitfalls

- Respect order status and remaining quantity.
- Do not fill outside exchange hours unless the security/exchange permits it.
- Return consistent fill prices and quantities.
- Handle market, limit, stop, and stop-limit orders separately.
- Preserve brokerage and order-event semantics.

---

## 4.2 Fee model

### Interface and base class

- `Common/Orders/Fees/IFeeModel.cs`
- `Common/Orders/Fees/FeeModel.cs`

Existing fee implementations are under `Common/Orders/Fees`.

A minimal pattern follows the repository’s fee model signature:

```csharp
using QuantConnect.Orders;
using QuantConnect.Securities;

public sealed class FixedFeeModel : FeeModel
{
    public override OrderFee GetOrderFee(OrderFeeParameters parameters)
    {
        return new OrderFee(
            new CashAmount(1m, parameters.Security.QuoteCurrency.Symbol));
    }
}
```

Verify the exact `OrderFee`, `CashAmount`, and override signatures against `Common/Orders/Fees/FeeModel.cs` before compiling.

### Wiring

```csharp
security.SetFeeModel(new FixedFeeModel());
```

Brokerage models and security initializers may assign fee models automatically.

---

## 4.3 Slippage model

### Interface and base class

- `Common/Orders/Slippage/ISlippageModel.cs` (there is no `SlippageModel` base class; implement the interface directly)
- Implementations to copy: `Common/Orders/Slippage/ConstantSlippageModel.cs`, `Common/Orders/Slippage/VolumeShareSlippageModel.cs`, `Common/Orders/Slippage/MarketImpactSlippageModel.cs`, `Common/Orders/Slippage/NullSlippageModel.cs`

`ISlippageModel` is confirmed at `Common/Orders/Slippage/ISlippageModel.cs:23`.

Existing implementations are under `Common/Orders/Slippage`.

A slippage model generally implements the security/order-dependent slippage calculation defined by the interface. Copy the nearest existing model to preserve the current signature.

### Wiring

```csharp
security.SetSlippageModel(new MySlippageModel());
```

### Pitfalls

- Return a price adjustment, not an already-adjusted order quantity.
- Keep buy and sell direction correct.
- Avoid applying slippage twice if a fill model already incorporates it.

---

## 4.4 Buying power model

### Interface and base class

- `Common/Securities/IBuyingPowerModel.cs`
- implementations under `Common/Securities/`
- margin-related implementations under `Common/Securities/Positions/` where applicable

`IBuyingPowerModel` is confirmed at `Common/Securities/IBuyingPowerModel.cs:21`.

Copy an existing buying-power implementation rather than implementing only a single calculation. Buying power participates in order validation, position sizing, reserved buying power, and quantity limits.

### Wiring

```csharp
security.SetBuyingPowerModel(new MyBuyingPowerModel());
```

Exact method availability should be verified on `Security` and existing model setup code.

### Pitfalls

- Support both order sizing and margin checks.
- Handle quote currency conversion.
- Keep initial and maintenance margin semantics consistent.
- Test long, short, leveraged, and insufficient-cash cases.

---

## 4.5 Brokerage model

### Interface and implementation

- `Common/Brokerages/IBrokerageModel.cs:34`
- `Common/Brokerages/DefaultBrokerageModel.cs:39`

The standard model is `DefaultBrokerageModel : IBrokerageModel`.

A brokerage model determines security initialization, fee, fill, slippage, buying power, supported order types, and leverage behavior.

### Wiring

The algorithm API provides:

```csharp
SetBrokerageModel(BrokerageName brokerage,
                  AccountType accountType = AccountType.Margin);
```

and:

```csharp
SetBrokerageModel(IBrokerageModel model);
```

These are implemented in:

- `Algorithm/QCAlgorithm.cs:1385-1435`

Example:

```csharp
public override void Initialize()
{
    SetBrokerageModel(new MyBrokerageModel());
}
```

### Security initializer interaction

The algorithm exposes:

```csharp
SetSecurityInitializer(ISecurityInitializer securityInitializer)
SetSecurityInitializer(Action<Security> securityInitializer)
```

at:

- `Algorithm/QCAlgorithm.cs:996-1036`

`SetBrokerageModel` can establish or update security initialization. The source explicitly warns about ordering and user-supplied initializers (`Algorithm/QCAlgorithm.cs:1009-1010, 1400-1435`).

Recommended order:

```csharp
SetBrokerageModel(new MyBrokerageModel());

SetSecurityInitializer(security =>
{
    security.SetFeeModel(new MyFeeModel());
});
```

If a custom initializer is set before the brokerage model, verify the warning and overwrite behavior in `QCAlgorithm.cs`.

---

## 5. Algorithm Framework models

The public algorithm setters are in:

- `Algorithm/QCAlgorithm.Framework.cs:271-365`

They include:

```csharp
SetUniverseSelection(IUniverseSelectionModel universeSelection)
SetAlpha(IAlphaModel alpha)
SetPortfolioConstruction(IPortfolioConstructionModel portfolioConstruction)
SetExecution(IExecutionModel execution)
SetRiskManagement(IRiskManagementModel riskManagement)
```

The interfaces are:

- `Algorithm/Alphas/IAlphaModel.cs`
- `Algorithm/Portfolio/IPortfolioConstructionModel.cs`
- `Algorithm/Execution/IExecutionModel.cs`
- `Algorithm/Risk/IRiskManagementModel.cs`
- `Algorithm/Selection/IUniverseSelectionModel.cs`

## 5.1 Alpha model

Copy:

- `Algorithm/Alphas/AlphaModel.cs`
- an existing model under `Algorithm.Framework/Alphas/`

Implement the interface methods shown in `Algorithm/Alphas/IAlphaModel.cs`, including security-change notification and `Update`.

Conceptual skeleton:

```csharp
public sealed class MyAlphaModel : AlphaModel
{
    public override IEnumerable<Insight> Update(
        QCAlgorithm algorithm,
        Slice data)
    {
        // Return new Insight instances.
        return Enumerable.Empty<Insight>();
    }
}
```

Wire:

```csharp
SetAlpha(new MyAlphaModel());
```

Verify the exact abstract methods against the current `AlphaModel` base class before compiling.

## 5.2 Portfolio construction model

Copy:

- `Algorithm/Portfolio/PortfolioConstructionModel.cs`
- `Algorithm.Framework/Portfolio/EqualWeightingPortfolioConstructionModel.cs`

Implement portfolio targets from active insights.

Wire:

```csharp
SetPortfolioConstruction(
    new EqualWeightingPortfolioConstructionModel());
```

or:

```csharp
SetPortfolioConstruction(new MyPortfolioConstructionModel());
```

## 5.3 Execution model

Interface/base:

- `Algorithm/Execution/IExecutionModel.cs`
- `Algorithm/Execution/ExecutionModel.cs`

Existing examples:

- `Algorithm/Execution/ImmediateExecutionModel.cs`
- `Algorithm/Execution/ImmediateExecutionModel.py`

Skeleton:

```csharp
public sealed class MyExecutionModel : ExecutionModel
{
    public override void Execute(
        QCAlgorithm algorithm,
        IPortfolioTarget[] targets)
    {
        // Submit or update orders for targets.
    }
}
```

Wire:

```csharp
SetExecution(new MyExecutionModel());
```

The exact method signature should be copied from `Algorithm/Execution/ExecutionModel.cs`.

## 5.4 Risk management model

Interface/base:

- `Algorithm/Risk/IRiskManagementModel.cs`
- `Algorithm/Risk/RiskManagementModel.cs`

Existing implementations:

- `Algorithm.Framework/Risk/MaximumDrawdownPercentPerSecurity.cs`
- `Algorithm.Framework/Risk/MaximumUnrealizedProfitPercentPerSecurity.cs`
- `Algorithm.Framework/Risk/TrailingStopRiskManagementModel.cs`

Wire:

```csharp
SetRiskManagement(new MyRiskManagementModel());
```

Risk models generally return adjusted or liquidating portfolio targets. Use an existing model to preserve insight and target semantics.

## 5.5 Universe selection model

Interface/base:

- `Algorithm/Selection/IUniverseSelectionModel.cs`
- `Algorithm/Selection/UniverseSelectionModel.cs`

Existing implementation:

- `Algorithm/Selection/ManualUniverseSelectionModel.cs`
- `Algorithm.Framework/Selection/` implementations

Wire:

```csharp
SetUniverseSelection(new MyUniverseSelectionModel());
```

The universe model must correctly create/remove universes and handle asynchronous/security-change behavior as required by its interface.

### Framework pitfalls

- Setting a model through both `SetAlpha` and direct framework construction can replace the previous model.
- Execution receives targets, not insights.
- Portfolio construction must account for insight direction, magnitude, confidence, and existing holdings according to its policy.
- Risk models should not silently bypass portfolio construction.
- Universe selection affects security changes; models implementing `INotifiedSecurityChanges` must handle additions/removals.

### Framework tests

Existing framework tests can be found under:

- `Tests/Algorithm/Framework/`
- `Tests/Algorithm/Alphas/`
- `Tests/Algorithm/Execution/`
- `Tests/Algorithm/Portfolio/`
- `Tests/Algorithm/Risk/`
- `Tests/Algorithm/Selection/`

Copy the nearest test for the model category and test security changes, empty data, repeated updates, and disposal/removal behavior.
