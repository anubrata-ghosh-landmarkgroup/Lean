# Volatility indicators, ranges, and bands

**The question this family answers:** *How big are the moves, and is price unusually far from normal?*

Volatility says nothing about direction. It tells you how much room to give a trade (stops, position size), whether a breakout is meaningful, and whether the market is compressing before a move.

One-line stories for every member are in the [catalog](./catalog.md#volatility--ranges).

## Measures of move size

| Indicator | Measures | Units | Pros | Cons |
|---|---|---|---|---|
| TR / ATR | Bar range including gaps, averaged | Price | Industry standard for stops and sizing; handles gaps | Not comparable across assets (use NATR) |
| NATR | ATR as % of price | Percent | Comparable across assets/eras | Still backward-looking |
| AR | Plain high-low average | Price | Simple | Ignores overnight gaps |
| STD of returns | Dispersion of returns | Return units | The statistical definition of volatility; annualizable (× sqrt(252) for daily) | Assumes symmetric moves; must be fed returns |
| RSV (Rogers-Satchell) | OHLC-based volatility robust to drift | Return units | Uses intrabar information; unbiased in trends | Less familiar |
| MAD | Mean absolute deviation | Input units | Robust to outliers | Not directly comparable to STD |
| APS | Today's move in standard deviations | z-score | Flags outsized moves | Short look-back by default |
| MASS | Range expansion ("reversal bulge") | Index | Spots range expansions before reversals | Rare signals; direction-neutral |

## Bands and channels compared

| Bands | Width driven by | Behaviour | Best for |
|---|---|---|---|
| Bollinger (BB) | k × standard deviation of price | Expands/contracts quickly; ~95% of closes inside for k=2 on normal data | Mean reversion to the middle band, %B and BandWidth "squeeze" |
| Keltner (KCH) | k × ATR | Smoother, steadier width | Trend-following: closes outside = strength |
| Donchian (DCH) | Highest high / lowest low | Steps; no smoothing | Breakout systems (Turtle rules) |
| Acceleration Bands | Bar range relative to price | Widen with range | Momentum breakouts |
| Regression channel (RC) | Std dev around a regression line | Follows the trend's slope | Deviation from a linear trend |

**Squeeze idea:** when Bollinger Bands contract inside Keltner Channels, volatility is unusually low; low volatility tends to be followed by high volatility (direction unknown).

## LEAN notes (verified)
- **ATR helper vs textbook:** Wilder defined ATR with Wilder smoothing, and the `AverageTrueRange` constructor defaults to it (`Indicators/AverageTrueRange.cs:72`), but the **`ATR(symbol, period)` helper defaults to Simple** smoothing (`Algorithm/QCAlgorithm.Indicators.cs:363`). Pass `MovingAverageType.Wilders` to match charting platforms. (In the lab run on SPY 2019-2020 the two differed by about 0.2% of price on average.)
- **Keltner:** LEAN uses the same period for the middle MA and the ATR, the ATR is simple-smoothed (`Indicators/KeltnerChannels.cs:71`), and the middle band defaults to an SMA (`Algorithm/QCAlgorithm.Indicators.cs:1272`). The modern StockCharts version is EMA(20) ± 2 × ATR(10).
- **Bollinger:** standard deviation is the **population** version (divides by n, `Indicators/Variance.cs:67`), as Bollinger specifies. `BB` exposes `MiddleBand`, `UpperBand`, `LowerBand`, `BandWidth` (`Indicators/BollingerBands.cs:53`) and `PercentB` (`Indicators/BollingerBands.cs:59`). Helper: `BB(symbol, period, k)` (`Algorithm/QCAlgorithm.Indicators.cs:402`).
- **`STD` on prices is not volatility.** `StandardDeviation` (`Indicators/StandardDeviation.cs:27`) measures dispersion of whatever you feed it. For volatility use `new StandardDeviation(20).Of(new RateOfChange(1))` or `.Of(new LogReturn(1))`.

## Pros / cons / best use
- **Stops and sizing:** ATR/NATR (e.g. stop at 2-3 × ATR; size = risk budget / ATR).
- **Mean reversion:** Bollinger %B extremes in ranging markets (confirm with ADX/Choppiness).
- **Breakouts:** Donchian (simple, robust) or Keltner closes (filters noise).
- **Risk models / features:** standard deviation of log returns, Rogers-Satchell.

## Learn more
- ATR: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/average-true-range-atr
- Bollinger Bands (by John Bollinger): https://www.bollingerbands.com/bollinger-bands
- Bollinger Bands: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/bollinger-bands
- Keltner Channels: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/keltner-channels
- Donchian / price channels: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/price-channels
- Volatility (statistics): https://en.wikipedia.org/wiki/Volatility_%28finance%29
