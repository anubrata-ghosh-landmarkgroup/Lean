# Options indicators: implied volatility and the Greeks

**The question this family answers:** *What is the options market pricing in, and how will this option's value react to changes in price, volatility, time, and rates?*

These are not chart indicators; they come from an option-pricing model applied to the option's price and its underlying.

| Indicator | Measures | Intuition | Typical use |
|---|---|---|---|
| IV | Volatility implied by the option's market price | The market's forecast of future volatility | Compare to realized volatility (STD of returns): rich vs cheap options |
| Delta (D) | Δ option price per $1 in the underlying | Hedge ratio; rough probability of expiring in the money | Delta hedging, directional exposure |
| Gamma (G) | Δ delta per $1 in the underlying | How fast the hedge goes stale | Risk of short options near expiry |
| Vega (V) | Δ option price per 1 point of IV | Volatility exposure | Volatility trading |
| Theta (T) | Value lost per day | Time decay | Premium-selling strategies |
| Rho (R) | Δ option price per 1 point of interest rate | Rate exposure | Long-dated options |

**Realized vs implied:** realized volatility (from past returns) describes what happened; implied volatility describes what the market expects. The gap (volatility risk premium) is a common trading signal.

## LEAN notes (verified)
- `IV(symbol, mirrorOption, riskFreeRate, dividendYield, optionModel)` (`Algorithm/QCAlgorithm.Indicators.cs:1197`) needs the option and its underlying data; the Greeks helpers take the same arguments, e.g. `D(symbol, mirrorOption, riskFreeRate, dividendYield, ...)` (`Algorithm/QCAlgorithm.Indicators.cs:715`).
- When no model is given, European options use Black-Scholes and American options a forward tree (`Indicators/OptionIndicatorBase.cs:212`).
- The official docs have full examples for each Greek under *Writing Algorithms › Indicators › Supported Indicators* (use `lean-api-docs`).

## Learn more
- Greeks: https://en.wikipedia.org/wiki/Greeks_%28finance%29
- Implied volatility: https://en.wikipedia.org/wiki/Implied_volatility
