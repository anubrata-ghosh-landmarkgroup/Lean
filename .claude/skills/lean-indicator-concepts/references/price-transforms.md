# Price transforms, swing structure, and utility indicators

**The question this family answers:** *What does price structure look like once noise is removed?*

| Indicator | What it does | Pros | Cons |
|---|---|---|---|
| Heikin-Ashi | Rebuilds candles from averaged OHLC values | Trends show as long runs of same-coloured bars; easy regime read | Synthetic prices; never use HA prices for fills or stops |
| ZigZag (ZZ) | Connects swing highs/lows that differ by more than a % threshold | Shows market structure (higher highs/lows) | **Repaints:** the latest leg can change until confirmed; using it in backtests without care leaks future information |
| Pivot points high/low (PPHL) | Marks a bar as a swing high/low if it beats N bars on each side | Objective swing points | Confirmed only N bars later (built-in delay) |
| Maximum / Minimum | Highest/lowest value over N bars (+ bars since) | Breakout levels, Aroon-style logic | — |
| MidPoint / MidPrice | Centre of the recent range | Ichimoku/Donchian building blocks | — |
| Identity, Delay, WindowIdentity, FilteredIdentity | Pass-through, lag, readiness, filtering | Glue for composite indicators and features | Not signals by themselves |

## LEAN notes (verified)
- `HeikinAshi` (`Indicators/HeikinAshi.cs:29`) exposes the HA bar as `Open`, `High`, `Low`, `Close` (and `Volume`) sub-indicators; feed them to other indicators via `.Of(...)` if you want "HA-smoothed" signals.
- `ZigZag` (`Indicators/ZigZag.cs:27`), helper `ZZ(symbol, sensitivity = 0.05, minTrendLength = 1)` (`Algorithm/QCAlgorithm.Indicators.cs:3096`).
- `PivotPointsHighLow` (`Indicators/PivotPointsHighLow.cs:27`) raises `NewPivotPointFormed` (`Indicators/PivotPointsHighLow.cs:40`) when a pivot is confirmed, which is only after the right-hand look-back has passed.

## Learn more
- Heikin-Ashi: https://en.wikipedia.org/wiki/Heikin-Ashi_chart
- ZigZag: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/zigzag
- Pivot points: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/pivot-points
