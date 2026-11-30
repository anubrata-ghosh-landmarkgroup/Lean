# Statistics, relationships, and risk indicators

**The question this family answers:** *How does this asset relate to others, how risky is it, and does its past behave like a trend or a mean-reverting series?*

These come from statistics and portfolio theory rather than chart reading. They are the most useful as *features* (for ranking, risk limits, regime detection) and the easiest to misuse when units are wrong.

One-line stories for every member are in the [catalog](./catalog.md#statistics-relationships--risk).

## Relationship measures

| Indicator | Question | Scale | Caveat |
|---|---|---|---|
| Correlation (C) | Do the two series move together? | -1..+1 | **LEAN correlates closing prices, not returns** (see notes) |
| Covariance (COV) | Co-movement in raw units | Unbounded | Hard to interpret alone |
| Beta (B) | How much does the target move per 1% move in the reference? | ~0-3 typical | Unstable over short windows |
| Alpha (A) | Return beyond what beta explains | Per-bar return | Check risk-free units (see notes) |
| LSMA with reference | Regression of target prices on reference prices | Price | A relative-value fit, not a time trend |

## Risk-adjusted performance and risk

| Indicator | Question | Pros | Cons |
|---|---|---|---|
| Sharpe ratio (SR) | Excess return per unit of total volatility | Universal benchmark | Penalizes upside volatility; window-dependent |
| Sortino ratio | Excess return per unit of downside deviation | Only downside counts | Needs enough losing bars |
| Target downside deviation (TDD) | Size of shortfalls below a target | Focus on losses | Sensitive to target choice |
| Value at Risk (VAR with confidence) | Loss not exceeded at a confidence level | Intuitive single number | Parametric normal assumption understates fat tails |

## Series behaviour and forecasting

| Indicator | Question | Read as |
|---|---|---|
| Hurst exponent (HE) | Does the series trend or mean-revert? | < 0.5 mean-reverting, ≈ 0.5 random walk, > 0.5 persistent |
| ARIMA | What does a fitted time-series model forecast next? | One-step forecast |
| TSF / LSMA | Where does the local linear trend point? | Regression endpoint/forecast |
| Log return (LOGR) | Additive return over N bars | Input for volatility and statistics |

## LEAN notes (verified; these change results)
- **Correlation uses prices.** `Correlation` builds both series from `Close` (`Indicators/Correlation.cs:90`). Two trending assets will look highly correlated even if their daily returns are not. For return correlation, compute returns first (e.g. feed `LogReturn` values into your own rolling computation).
- **Beta uses returns** (`Close / previous Close - 1`, `Indicators/Beta.cs:106`), which is the textbook definition.
- **Sharpe is per bar and not annualized**, and the risk-free rate is subtracted **as given**: `Numerator = SMA(ROC(1)) - RiskFreeRate` (`Indicators/SharpeRatio.cs:89`, `156`). When you omit `riskFreeRate`, `SR(...)` (`Algorithm/QCAlgorithm.Indicators.cs:2124`) uses the algorithm's interest-rate model (`Algorithm/QCAlgorithm.cs:219`), which returns an **annual** rate (FED primary credit rate converted from percent, `Common/Data/InterestRateProvider.cs:168`). On daily bars that mismatch makes the ratio strongly negative. Pass a per-bar rate (e.g. annual / 252) or `0`, and multiply by sqrt(252) yourself if you want an annualized daily Sharpe.
- **Alpha has the same units issue:** `alpha = targetMean - (rf + beta × (referenceMean - rf))` (`Indicators/Alpha.cs:326`); `A(...)` (`Algorithm/QCAlgorithm.Indicators.cs:145`) defaults to the annual model rate.
- **Sortino** uses `minimumAcceptableReturn` (default 0) as its target, which is already a per-bar value.
- **VaR is parametric normal** using the mean and standard deviation of returns (`Indicators/ValueAtRisk.cs:101`); it will understate tail risk in crashes.
- **Hurst** is estimated from the scaling of the standard deviation of lagged differences (`Indicators/HurstExponent.cs:139`); it needs long windows to be stable.

## Learn more
- Sharpe ratio: https://en.wikipedia.org/wiki/Sharpe_ratio
- Sortino ratio: https://en.wikipedia.org/wiki/Sortino_ratio
- Value at risk: https://en.wikipedia.org/wiki/Value_at_risk
- Beta: https://en.wikipedia.org/wiki/Beta_%28finance%29
- Alpha: https://en.wikipedia.org/wiki/Alpha_%28finance%29
- Correlation coefficient: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/correlation-coefficient
- Hurst exponent: https://en.wikipedia.org/wiki/Hurst_exponent
- ARIMA: https://en.wikipedia.org/wiki/Autoregressive_integrated_moving_average
