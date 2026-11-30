# Trend indicators: moving averages, trend strength, and trailing stops

**The question this family answers:** *Which way is the market going, and is it really going anywhere?*

Trend tools come in three flavours:
1. **Moving averages:** estimate the "fair" recent price level and its slope.
2. **Direction/strength gauges:** say whether a trend exists (ADX, Aroon, Vortex, Choppiness, Efficiency Ratio).
3. **Trend-following stops:** turn the trend into an exit level (Parabolic SAR, SuperTrend, Chande-Kroll).

One-line stories for every member are in the [catalog](./catalog.md#trend-moving-averages).

## Moving averages compared

| Family | Members | Lag | Noise / whipsaw | Best for | Weak spot |
|---|---|---|---|---|---|
| Plain | SMA, LWMA, TRIMA | High (SMA ≈ N/2 bars; TRIMA higher) | Low | Long-term trend definition, support/resistance (50/200-day) | Late at turns; SMA "drop-off" jumps when an old bar leaves the window |
| Exponential | EMA, WWMA (Wilder) | Medium (WWMA slower: ≈ EMA of 2N-1) | Medium | Crossover systems, inputs to MACD/RSI/ATR | Still lags; EMA of N ≠ SMA of N in speed |
| Lag-reduced | DEMA, TEMA, ZLEMA, HMA, T3, ALMA, LSMA | Low | High (overshoot at reversals) | Short-term timing, faster exits | Many false crossovers in ranges |
| Adaptive | KAMA, FRAMA, MAMA/FAMA, VIDYA, MGD | Varies with market | Low in chop, responsive in trends | Markets that alternate trend/range | Extra parameters; behaviour harder to reason about |
| Volume-weighted | VWMA, VWAP | Medium | Medium | "Where did volume trade?"; intraday execution benchmark | Needs real volume; VWAP is session-anchored |

**Teaching points**
- A moving average is a *filter*: you choose how much past to remember and how to weight it. Weighting recent data more (EMA, LWMA) cuts lag; extrapolating (DEMA, TEMA, HMA, ZLEMA) cuts it further but overshoots.
- Crossover systems (fast MA crossing slow MA) are trend-following: they lose small amounts often in ranges and win big occasionally in trends.
- Price above a rising 200-day MA is the most common long-term trend filter.
- Slope matters more than level: a flat MA means no trend, whatever the crossover says.

**LEAN notes**
- `EMA` seeds itself with the SMA of the first N values (`Indicators/ExponentialMovingAverage.cs:60`), as most references do, so the first ready value equals the SMA.
- `MovingAverageType` (`Indicators/MovingAverageType.cs:21`) lets you swap the smoother inside many indicators (BB, KCH, MACD, RSI, ATR...).
- **LEAN's `RMA` is not TradingView's `rma`.** In LEAN, `RelativeMovingAverage` = SMA(3N) - SMA(2N) + SMA(N) (`Indicators/RelativeMovingAverage.cs:23`). For Wilder smoothing use `WWMA` / `MovingAverageType.Wilders`.
- `VWAP(symbol)` returns `IntradayVwap`, which resets each day (`Indicators/IntradayVwap.cs:41`); `VWAP(symbol, period)` is a rolling N-bar VWAP (`Algorithm/QCAlgorithm.Indicators.cs:2709`, `2693`).

## Trend strength and direction compared

| Indicator | Answers | Scale | Pros | Cons |
|---|---|---|---|---|
| ADX (+DI/-DI) | How strong is the trend? (+DI vs -DI gives direction) | 0-100 | The standard regime filter; direction-neutral | Very slow (double Wilder smoothing); peaks late |
| ADXR | Smoothed ADX | 0-100 | Even steadier | Even slower |
| Aroon oscillator | How recently were new highs vs new lows made? | -100..+100 | Simple; catches trend starts early | Jumpy; depends on a single extreme bar |
| Vortex (VI+/VI-) | Is upward or downward movement dominating? | ~0.5-1.5 lines | Clear crossover signals | Whipsaws in ranges |
| Choppiness | Is the market trending or ranging? | 0-100 | Pure regime gauge | No direction at all |
| Efficiency Ratio (KER) | How much of the path was net progress? | 0-1 | Intuitive; drives KAMA | Noisy on short windows |

**LEAN notes:** ADX exposes `PositiveDirectionalIndex` and `NegativeDirectionalIndex` (`Indicators/AverageDirectionalIndex.cs:53`) and needs `2 x period` bars to warm up.

## Trend-following stops compared

| Indicator | How it trails | Pros | Cons |
|---|---|---|---|
| Parabolic SAR | Accelerates toward price as the trend extends; flips on touch | Classic, self-tightening exit | Always in the market; terrible in ranges |
| SuperTrend | Mid-price ± multiplier × ATR, only ratchets in trend direction | Volatility-aware, simple visual | Two parameters to tune; lags at V-turns |
| Chande-Kroll stop | ATR-padded highest high / lowest low | Separate long/short stops | Less known; parameters matter |
| Ichimoku | Several midpoint lines plus a forward-shifted cloud | Trend, momentum, support all at once | Many lines; designed for daily charts |

**LEAN notes:** `PSAR` defaults to Wilder's 0.02 / 0.02 / 0.2 (`Algorithm/QCAlgorithm.Indicators.cs:1866`). The `ICHIMOKU` helper has **no default periods** (`Algorithm/QCAlgorithm.Indicators.cs:1124`), while the `IchimokuKinkoHyo` constructor defaults to the classic 9, 26, 26, 52, 26, 26 (`Indicators/IchimokuKinkoHyo.cs:114`); the official docs' example uses 9, 26, 17, 52, 26, 26. `STR` requires period and multiplier (commonly 10 and 3) and uses Wilder smoothing by default (`Algorithm/QCAlgorithm.Indicators.cs:2102`).

## Choosing in practice
- Long-term trend filter → SMA(200) or EMA(200) slope and position.
- Faster entries/exits → EMA, HMA, or KAMA (if the market alternates trend/range).
- "Is there a trend at all?" → ADX > 20-25, or Choppiness < 38.2.
- Exits → ATR-based trailing (SuperTrend, Chandelier-style) rather than fixed percentages.

## Learn more
- Moving averages: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/moving-averages-simple-and-exponential
- KAMA: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/kaufmans-adaptive-moving-average-kama
- ADX: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/average-directional-index-adx
- Parabolic SAR: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/parabolic-sar
- Ichimoku: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/ichimoku-cloud
- Ehlers' MAMA paper: https://www.mesasoftware.com/papers/MAMA.pdf
