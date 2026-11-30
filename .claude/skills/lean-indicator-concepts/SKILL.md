---
name: lean-indicator-concepts
description: 'Teach what technical indicators and candlestick patterns mean while exploring their LEAN implementation. Use whenever a question or answer involves a specific indicator (SMA, EMA, RSI, MACD, Bollinger Bands, ATR, ADX, Stochastic, OBV, VWAP, Ichimoku, KAMA, Sharpe ratio, Greeks, Doji, Engulfing, etc.), or asks what an indicator measures, what story it tells, its category (trend, momentum, volatility, volume, breadth, statistics, options, candlesticks), how it compares with similar indicators, pros and cons, when to use it, or how LEAN''s implementation differs from the textbook definition.'
argument-hint: 'Indicator or comparison, e.g. "RSI", "EMA vs HMA vs KAMA", "volatility indicators"'
---

# Technical indicator concepts (with LEAN implementation)

The user wants to understand **what each indicator measures and when to use it**, not only how LEAN codes it. Combine general trading knowledge with verified LEAN facts.

## When to use
- **Always (short primer):** any answer that involves a specific indicator or candlestick pattern, even if the question is about code. Add an **"What it tells you"** primer (template below), then offer the full lesson.
- **Full lesson:** questions like "what does X measure", "X vs Y", "which momentum indicator should I use", "pros and cons of X", "explain the volatility indicators".

## Procedure
1. **Get the facts.** Run `python3 .claude/skills/lean-indicator-concepts/scripts/indicator_info.py <helper|class|words>` from the LEAN repo root. It prints the category and story from the catalog, the class file, helper signatures with defaults, constructors, warm-up, the unit test and reference data, and the official docs page. Read the class source before making implementation claims.
2. **Find the concept.** Look the indicator up in the [catalog](./references/catalog.md) (story + peers + reference links for every LEAN indicator and pattern), then read its category guide:
   - [Foundations](./references/foundations.md): lag vs noise, bounded vs unbounded, regimes, redundancy, overfitting, how LEAN models indicators
   - [Trend](./references/trend.md) · [Momentum](./references/momentum.md) · [Volatility](./references/volatility.md) · [Volume](./references/volume.md) · [Breadth](./references/breadth.md) · [Statistics & risk](./references/statistics-risk.md) · [Options](./references/options.md) · [Price transforms](./references/price-transforms.md) · [Candlesticks](./references/candlesticks.md)
3. **Compare textbook vs LEAN.** Check defaults (smoothing type, periods), scaling (fraction vs percent), inputs (prices vs returns, close vs OHLC vs volume), warm-up, and what `Current.Value` actually holds. Cite file and line. The guides list known differences (e.g. `ATR` helper defaults to simple smoothing; `Correlation` uses prices; `SharpeRatio` subtracts an annual default risk-free rate from per-bar returns; `STO` value is the fast stochastic; `SM` is only a squeeze flag).
4. **Suggest an experiment** from [experiments.md](./references/experiments.md): the unit test and reference CSV, the offline [Indicator Lab](./assets/IndicatorLabAlgorithm.cs) backtest (adapt it to the indicators in question), or the QuantBook snippet.
5. **Cite sources:** the official docs page (via `indicator_info.py` / `lean-api-docs`) plus one or two reputable references from the catalog (StockCharts ChartSchool, the indicator's author, TA-Lib, Wikipedia for statistics). Do not cite sites you have not linked from the catalog or guides without checking them.

## Short primer template (use inside other answers)
```markdown
### What it tells you: <Indicator> (<category>)
- **Story:** <one or two sentences: what it measures, in plain words>
- **Read it as:** <scale and typical thresholds/signals>
- **Compared with peers:** <how it differs from 1-3 similar indicators>
- **Good for / weak at:** <best use case> / <main failure mode>
- **In LEAN:** `<Helper>(...)` defaults <...>; <any textbook difference> ([file](path#Lnn))
- Learn more: [ChartSchool or author](url) · [LEAN docs](url)
```

## Full lesson template
1. **Big picture:** the question this indicator answers and its family.
2. **Intuition and formula:** plain-language explanation, then the formula.
3. **How to read it:** scale, thresholds, signals (crossovers, divergences, zones), regime it works in.
4. **Compare:** a table against its closest peers (lag, noise, bounded, inputs, best use).
5. **Pros, cons, best use cases, common mistakes.**
6. **In LEAN:** class and base class, helper and defaults, warm-up, outputs/sub-indicators, textbook differences, docs page, unit test and reference data.
7. **Try it:** an experiment.
8. **Learn more** and 1-3 related indicators to study next.

## Rules
- Separate **general knowledge** (what traders believe the indicator shows) from **verified LEAN facts** (cited to code). Thresholds like 70/30 are conventions, not laws; say so.
- Be balanced: mention that indicator signals are probabilistic and regime-dependent; don't present any indicator as a reliable predictor.
- When saving new findings, add or update the indicator's row in the catalog or a "LEAN notes" bullet in the matching guide (only when the user asks to save).
