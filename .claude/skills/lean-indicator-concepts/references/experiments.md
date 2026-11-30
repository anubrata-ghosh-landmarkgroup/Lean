# Hands-on experiments

Pick the lightest option that answers the question.

## 1. Read the reference data in a unit test (no backtest)

Most indicators have a test that compares LEAN's output to an external reference (usually TA-Lib or a spreadsheet). The test data CSV is a ready-made table of "correct" values to inspect.

```bash
python3 .claude/skills/lean-indicator-concepts/scripts/indicator_info.py RSI    # shows the test, data file, and run command
dotnet test Tests/QuantConnect.Tests.csproj --filter "FullyQualifiedName~QuantConnect.Tests.Indicators.RelativeStrengthIndexTests"
```

Open the CSV under `Tests/TestData/` (e.g. `spy_with_indicators.txt`, column `RSI 14 Wilder`) to see how the indicator moves bar by bar. The first build of the test project takes a few minutes.

## 2. Indicator lab backtest (offline, C#)

[IndicatorLabAlgorithm.cs](../assets/IndicatorLabAlgorithm.cs) runs on the SPY daily data bundled with LEAN (1998-2021) and prints a comparison scoreboard. It was verified on this checkout (build ~15 s, backtest < 1 s):

```bash
cp .claude/skills/lean-indicator-concepts/assets/IndicatorLabAlgorithm.cs Algorithm.CSharp/
dotnet build Launcher/QuantConnect.Lean.Launcher.csproj
cd Launcher/bin/Debug && dotnet QuantConnect.Lean.Launcher.dll --algorithm-type-name IndicatorLabAlgorithm --close-automatically true
# then: rm ../../../Algorithm.CSharp/IndicatorLabAlgorithm.cs   (keeps the clone clean)
```

Sample output (SPY, 2019-2020, 20-bar averages):

```text
IndicatorLab: 505 daily bars of SPY after warm-up
IndicatorLab: moving average | avg distance from price (lag) | price crossings (noise)
IndicatorLab:   HMA   | 1.20% | 108
IndicatorLab:   LWMA  | 1.89% | 49
IndicatorLab:   EMA   | 2.18% | 41
IndicatorLab:   SMA   | 2.57% | 31
IndicatorLab:   KAMA  | 2.57% | 35
IndicatorLab: share of bars in overbought/oversold zone: RSI(14) 14.3%, Stochastic %K 61.0%, Williams %R 62.4%
IndicatorLab: ATR(14) simple vs Wilder: average gap 0.206% of price; final values 4.04 vs 4.01
```

What it teaches: the lag-vs-noise trade-off of moving averages, how differently "overbought/oversold" oscillators behave, and the LEAN `ATR` helper default (simple) vs Wilder's smoothing. Charts and the full log are written to `Launcher/bin/Debug/` (`IndicatorLabAlgorithm.json`, `IndicatorLabAlgorithm-log.txt`).

To adapt it for a lesson: swap indicators in `Initialize`, add scoreboard lines in `OnEndOfAlgorithm`, or change the dates (choppy 2015 vs trending 2017). Look up helper signatures with `indicator_info.py`.

## 3. Research notebook (Python, QuantBook)

If you use the research environment (`lean research` with the Lean CLI, or QuantConnect cloud), `indicator_history` returns a DataFrame you can plot. API as shown in the official docs (*Research Environment › Indicators*):

```python
qb = QuantBook()
symbol = qb.add_equity("SPY").symbol
bb = BollingerBands(20, 2)
df = qb.indicator_history(bb, symbol, 252, Resolution.DAILY).data_frame
df[["price", "upperband", "middleband", "lowerband"]].plot()
```

This snippet follows the documented API but was not executed here (it needs the research environment).

## 4. Read the docs page's visualization

Every supported indicator's docs page includes a plot (*Writing Algorithms › Indicators › Supported Indicators › <name> › Visualization*); `indicator_info.py` prints its URL and local path.
