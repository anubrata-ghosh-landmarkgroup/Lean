# Indicator foundations: how to read any indicator

Use this page to teach the *why* behind any indicator before getting into its code.

## The five questions every indicator answers differently

| Question | What to look for | Example |
|---|---|---|
| **1. Which story does it tell?** | Direction (trend), speed (momentum), size of moves (volatility), conviction (volume), participation (breadth), relationship (statistics), or bar shape (candles) | RSI tells a *momentum* story; ATR a *volatility* story |
| **2. What does it read?** | One value per bar (usually close), a full OHLC bar, OHLCV (needs volume), or several symbols | `SMA` reads closes; `ATR` needs high/low/close; `OBV` needs volume; `TRIN` needs a basket |
| **3. How does it smooth?** | No smoothing, SMA, EMA, Wilder, adaptive... Smoothing trades **lag** for **noise reduction** | EMA reacts faster than SMA but whipsaws more |
| **4. What is its scale?** | Bounded (0-100, -1..+1), centred on zero, or in price units (not comparable across assets) | RSI is 0-100; MACD is in price units; PPO is in percent |
| **5. When is it "ready"?** | Warm-up length; cumulative indicators also depend on the start date | `RSI(14)` needs 15 bars; `OBV` level depends on where you started |

## Core ideas to teach repeatedly

- **The lag-vs-noise trade-off.** Every smoother sits somewhere on this line. Faster lines track price but generate more false signals; slower lines are cleaner but late. Adaptive averages (KAMA, FRAMA, MAMA, VIDYA) try to move along the line automatically. In the bundled lab run on SPY 2019-2020 (see [experiments.md](./experiments.md)), a 20-bar HMA stayed 1.20% from price on average but crossed it 108 times, while a 20-bar SMA stayed 2.57% away and crossed only 31 times.
- **Leading vs lagging is mostly marketing.** All indicators are computed from past data. "Leading" oscillators simply react sooner and are wrong more often.
- **Regime matters more than the indicator.** Trend tools make money in trends and bleed in ranges; oscillators do the opposite. Regime filters (ADX, Choppiness, Efficiency Ratio, Hurst) decide which family to trust.
- **Bounded oscillators can stay "overbought".** In a strong trend RSI can sit above 70 for weeks; "overbought" means *strong*, not *about to fall*. In the lab run, the Stochastic spent 61% of bars in its 80/20 zones versus 14% for RSI(14) in its 70/30 zones: same idea, very different sensitivity.
- **Divergence.** Price makes a new high but the oscillator doesn't: momentum is fading. A warning, not a trigger.
- **Avoid redundancy.** RSI, Stochastic, Williams %R, and CCI all measure roughly the same thing. Combine indicators from *different* families (e.g. trend filter + momentum trigger + volatility-based stop), not three oscillators.
- **Normalize to compare.** Use percent-based versions (PPO not MACD, NATR not ATR, ROC not MOM) when comparing assets or long periods.
- **Overfitting.** Tuning periods on one history finds noise. Prefer common defaults, test on out-of-sample data, and be suspicious of very specific parameters.
- **Data quality.** Volume indicators need real traded volume (FX/CFD quote data has none); options indicators need option and underlying data; breadth needs a whole basket updated together.

## How LEAN models any indicator (applies to every page)

- Base classes: `IndicatorBase<T>` → `Indicator` (single value), `BarIndicator` (OHLC), `TradeBarIndicator` (OHLCV, `Indicators/TradeBarIndicator.cs:25`), `WindowIndicator<T>` (rolling window). The base class tells you what data an indicator needs.
- **Automatic** (helper method such as `RSI(symbol, 14)`, auto-updated from the subscription) vs **manual** (`new RelativeStrengthIndex(14)` and `Update`/`RegisterIndicator`). Do not do both.
- Many indicators accept a `MovingAverageType` (`Indicators/MovingAverageType.cs:21`: Simple, Exponential, Wilders, LinearWeightedMovingAverage, DoubleExponential, TripleExponential, Triangular, T3, Kama, Hull, Alma, Zlema, MGD), turned into an indicator by `AsIndicator` (`Indicators/MovingAverageTypeExtensions.cs:32`). **Helper defaults are not always the textbook smoothing**; always check (e.g. `ATR` helper defaults to Simple).
- Composition: `.Of()` feeds one indicator into another (`Indicators/IndicatorExtensions.cs:50`), plus `.Plus/.Minus/.Times/.Over/.SMA/.EMA`. Example: volatility = `new StandardDeviation(20).Of(new RateOfChange(1))`.
- Warm-up: `WarmUpPeriod` property, `SetWarmUp(...)`, or `WarmUpIndicator(...)` (`Algorithm/QCAlgorithm.Indicators.cs:3407`). Inspect values over history with `IndicatorHistory(...)` (`Algorithm/QCAlgorithm.Indicators.cs:3948`).

## Reputable general references

- StockCharts ChartSchool, technical indicators and overlays: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays
- StockCharts ChartSchool, market (breadth) indicators: https://chartschool.stockcharts.com/table-of-contents/market-indicators
- TA-Lib function list (the reference many LEAN implementations follow): https://ta-lib.org/functions/
- John Ehlers' papers (adaptive averages, Fisher transform, digital filters): https://www.mesasoftware.com/TechnicalArticles.htm
- Wikipedia, technical analysis overview and critique: https://en.wikipedia.org/wiki/Technical_analysis
