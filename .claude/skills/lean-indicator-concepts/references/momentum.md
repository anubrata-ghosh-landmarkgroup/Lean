# Momentum indicators and oscillators

**The question this family answers:** *How fast is price moving, and is that speed rising or fading?*

Momentum is the "speedometer" while trend is the "direction". Oscillators also answer *how stretched is price relative to its recent range?*, which is where the "overbought/oversold" language comes from.

One-line stories for every member are in the [catalog](./catalog.md#momentum--oscillators).

## Sub-families

| Sub-family | Members | What it measures | Scale |
|---|---|---|---|
| Raw change | MOM, ROC, ROCP, MOMP, ROCR, LOGR | Change over N bars | Price units (MOM), fraction (ROC), percent (ROCP/MOMP), ratio (ROCR) |
| Range position | STO, WILR, SRSI, IBS, FISH, PSO | Where the close sits within the recent high-low range | Bounded |
| Gain/loss balance | RSI, CMO, CRSI, DEM, ULTOSC, MFI (volume) | Share of recent movement that was up vs down | Bounded |
| Moving-average spread | MACD, APO, PPO, AO, TRIX, KST, CC, TSI, STC | Gap between fast and slow smoothings (momentum of trend) | Unbounded (PPO in %) |
| Deviation from mean | CCI, DPO, WTO | Distance from an average in deviation units | Unbounded, ±100 typical for CCI |
| Bar pressure | BOP, RVI, IBS | Who controlled each bar (close vs open/range) | Bounded |
| Regime | MOMERSION, SM (squeeze) | Momentum vs mean-reversion regime / volatility compression | Bounded / flag |

## The big comparisons

**RSI vs Stochastic vs Williams %R**
- RSI compares average gains to average losses (Wilder smoothing): smoother, fewer extreme readings, good for divergence.
- Stochastic and Williams %R compare the close to the high-low range: faster, hit extremes far more often (in the bundled lab run on SPY 2019-2020, %K was in its 80/20 zone 61% of the time vs 14% for RSI in 70/30). Williams %R is literally the Stochastic flipped onto -100..0.
- StochRSI applies the stochastic formula to RSI: the most sensitive of the three; useful for timing pullbacks inside a trend, noisy otherwise.

**MACD vs PPO vs APO vs TRIX**
- MACD = fast EMA - slow EMA, plus a signal line and histogram (momentum of momentum). In price units, so a $500 stock has bigger MACD values than a $50 one.
- PPO = MACD as a percent of the slow average: comparable across assets and time.
- APO = MACD line without the signal.
- TRIX = rate of change of a triple EMA: very smooth, very late, few false signals.

**ROC vs MOM vs log return**
- Use ROC (or log return) for cross-asset comparisons and ranking (e.g. 12-month momentum strategies); MOM is in price units.

**Overbought ≠ sell.** In strong trends oscillators stay pinned. Common practice: trade oscillator signals only *in the direction of* a higher-timeframe trend filter, or use divergences as warnings.

## Pros / cons / best use

| Indicator | Pros | Cons | Best use |
|---|---|---|---|
| RSI | Well understood, bounded, robust | Pinned in trends; 70/30 arbitrary | Divergences, pullback entries in trends, mean reversion on short periods (RSI(2)) |
| STO / WILR | Fast, intuitive range position | Very noisy; frequent extremes | Range-bound markets; timing with a trend filter |
| CRSI | Designed and tested for short-term mean reversion | Three parameters; equity-index bias | Short-horizon mean reversion |
| MACD | Combines trend and momentum; widely used | Price units; lags | Trend confirmation, momentum shifts via histogram |
| PPO | Comparable across assets | Same lag as MACD | Cross-sectional comparisons |
| CCI | Unbounded, shows strength of breakouts | Constant 0.015 is arbitrary; noisy | Breakout/trend-strength reads, ±100 thresholds |
| TSI | Smooth, low lag for its smoothness | Less familiar | Trend-direction momentum with signal crossovers |
| KST / Coppock | Long-cycle view | Very slow | Monthly/weekly regime shifts |
| ROC / LOGR | Simple, comparable | Noisy on short windows | Momentum ranking, features for models |

## LEAN notes (verified)
- `RSI` defaults to Wilder smoothing (`Algorithm/QCAlgorithm.Indicators.cs:1980`), matching the textbook; you may pass another `MovingAverageType`.
- `ROC` returns a **fraction** (`Indicators/RateOfChange.cs:71`): 0.05 means +5%. `ROCP` and `MOMP` return percent.
- `MACD(symbol, fast, slow, signal)` has **no 12/26/9 defaults** (`Algorithm/QCAlgorithm.Indicators.cs:1419`); its value is fast - slow (`Indicators/MovingAverageConvergenceDivergence.cs:102`), with `Signal` and `Histogram` properties. `APO`/`PPO` require you to pass the moving-average type (`Algorithm/QCAlgorithm.Indicators.cs:310`).
- `STO(symbol, period, kPeriod, dPeriod)` (`Algorithm/QCAlgorithm.Indicators.cs:2335`): the indicator's own value is the **fast** stochastic (`Indicators/Stochastic.cs:118`); use `.StochK` (slow %K) and `.StochD` for the classic slow stochastic lines.
- `CCI` uses Lambert's 0.015 constant (`Indicators/CommodityChannelIndex.cs:37`) and a simple moving average by default.
- `TSI` defaults to 25 / 13 / 7 (`Algorithm/QCAlgorithm.Indicators.cs:2508`).
- `SM` (SqueezeMomentum) returns only a **squeeze flag** (+1 squeeze on, -1 off, `Indicators/SqueezeMomentum.cs:103`); unlike TradingView's TTM Squeeze it has no momentum histogram. Pair it with MOM or a linear-regression slope yourself.

## Learn more
- RSI: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/relative-strength-index-rsi
- Stochastic: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/stochastic-oscillator-fast-slow-and-full
- MACD: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/macd-moving-average-convergence-divergence-oscillator
- CCI: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/commodity-channel-index-cci
- ConnorsRSI: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/connorsrsi
- TTM Squeeze (for comparison with LEAN's SM): https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/ttm-squeeze
