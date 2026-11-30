# Candlestick patterns

**The question this family answers:** *What did the battle between buyers and sellers look like over the last 1-5 bars?*

Each candle encodes open, high, low, close: the **body** (open→close) shows who won the bar; the **shadows** (wicks) show prices that were tried and rejected. Patterns are named shapes of 1-5 candles.

The full list with stories and LEAN output values is in the [catalog](./catalog.md#candlestick-patterns).

## Pattern families

| Family | What it suggests | Examples |
|---|---|---|
| Indecision | Balance; a possible pause or turn **if** it appears after a strong move | Doji, Spinning Top, High-Wave, Long-Legged Doji, Rickshaw Man |
| Single-bar reversal | Rejection of one side at an extreme | Hammer, Hanging Man, Inverted Hammer, Shooting Star, Dragonfly/Gravestone Doji, Takuri, Belt Hold |
| Two-bar reversal | Control flips from one bar to the next | Engulfing, Harami (+ Cross), Piercing, Dark Cloud Cover, Kicking, Counterattack, Matching Low, Homing Pigeon |
| Three+ bar reversal | A turn confirmed over several bars | Morning/Evening Star (+ Doji), Three White Soldiers, Three Black Crows, Three Inside/Outside, Abandoned Baby, Tristar |
| Continuation | The trend pauses then resumes | Rising/Falling Three Methods, Mat Hold, Tasuki Gap, Separating Lines, Side-by-Side White, In-Neck/On-Neck/Thrusting |
| Exhaustion warning | Trend still going but tiring | Advance Block, Stalled Pattern |
| Traps | False breakouts that reverse | Hikkake, Modified Hikkake |

## How to think about them
- **Context is everything.** A hammer means little in the middle of a range; it matters at support after a decline. Most textbook definitions *assume* a prior trend.
- **Confirmation.** Many traders wait for the next bar to confirm (e.g. close above the hammer's high).
- **Reliability is modest and varies by market and timeframe.** Treat patterns as features or filters combined with trend/volatility context, not as standalone systems. Thomas Bulkowski's statistics (link below) are a good reality check.
- **Timeframe:** patterns were defined on daily bars; on intraday bars, gaps (which many patterns require) are rare.

## LEAN notes (verified)
- Access via the `CandlestickPatterns` property (`Algorithm/QCAlgorithm.cs:447`), e.g. `CandlestickPatterns.Engulfing(symbol)` (`Algorithm/CandlestickPatterns.cs:338`). They need OHLC bars.
- The implementations follow TA-Lib. Output: **+1 bullish, -1 bearish, 0 none**. Colour-based patterns return the candle colour (`White = 1`, `Black = -1`, `Indicators/CandlestickPatterns/CandleEnums.cs:111`). Doji-type patterns (Doji, Dragonfly, Gravestone, Long-Legged, Rickshaw Man) return **1 = shape present**, not "bullish". Hikkake returns ±1 on setup and ±2 on confirmation.
- Shape thresholds ("long body", "doji body", "near"...) are **relative to an average of the previous 5-10 candles**, set in a shared static table (`Indicators/CandlestickPatterns/CandleSettings.cs:28`). Changing a setting affects every pattern in the process.
- Patterns check candle geometry (and sometimes position relative to the previous candle), **not** the broader trend. Add your own trend filter (e.g. price vs SMA(50)).

## Learn more
- Introduction to candlesticks: https://chartschool.stockcharts.com/table-of-contents/chart-analysis/candlestick-charts/introduction-to-candlesticks
- Pattern dictionary: https://chartschool.stockcharts.com/table-of-contents/chart-analysis/candlestick-charts/candlestick-pattern-dictionary
- Bullish / bearish reversal patterns: https://chartschool.stockcharts.com/table-of-contents/chart-analysis/candlestick-charts/candlestick-bullish-reversal-patterns · https://chartschool.stockcharts.com/table-of-contents/chart-analysis/candlestick-charts/candlestick-bearish-reversal-patterns
- Bulkowski's pattern statistics: https://thepatternsite.com/CandleEntry.html
- TA-Lib pattern functions: https://ta-lib.org/functions/
