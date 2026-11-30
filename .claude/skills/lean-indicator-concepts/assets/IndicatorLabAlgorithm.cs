/*
 * Indicator Lab (Lean Guide teaching template; not part of LEAN).
 *
 * Runs offline on the SPY daily data bundled in Data/equity/usa/daily/spy.zip (1998-2021).
 * Compares indicators side by side and prints a scoreboard at the end:
 *   - moving averages: lag (avg % distance from price) vs noise (how often price crosses the line)
 *   - ATR: LEAN helper default (simple smoothing) vs Wilder's textbook smoothing
 *   - RSI / Stochastic / Williams %R: how often each sits in its "overbought/oversold" zone
 *
 * How to run (from the LEAN repo root):
 *   cp .claude/skills/lean-indicator-concepts/assets/IndicatorLabAlgorithm.cs Algorithm.CSharp/
 *   dotnet build Launcher/QuantConnect.Lean.Launcher.csproj
 *   cd Launcher/bin/Debug && dotnet QuantConnect.Lean.Launcher.dll --algorithm-type-name IndicatorLabAlgorithm --close-automatically true
 *   (delete Algorithm.CSharp/IndicatorLabAlgorithm.cs afterwards to keep the clone clean)
 *
 * Experiment ideas: change the periods, swap in other moving averages (DEMA, TEMA, ALMA, ZLEMA, FRAMA),
 * or change the dates to a choppy year (e.g. 2015) vs a trending year (e.g. 2017) and compare the scoreboard.
 */

using System;
using System.Collections.Generic;
using System.Linq;
using QuantConnect.Data;
using QuantConnect.Indicators;

namespace QuantConnect.Algorithm.CSharp
{
    public class IndicatorLabAlgorithm : QCAlgorithm
    {
        private Symbol _spy;
        private readonly Dictionary<string, IndicatorBase<IndicatorDataPoint>> _movingAverages = new();
        private readonly Dictionary<string, (decimal SumDistance, int Crossings, int? LastSide)> _maStats = new();
        private AverageTrueRange _atrHelperDefault;
        private AverageTrueRange _atrWilder;
        private RelativeStrengthIndex _rsi;
        private Stochastic _stochastic;
        private WilliamsPercentR _williams;
        private int _samples;
        private int _rsiExtreme;
        private int _stochasticExtreme;
        private int _williamsExtreme;
        private decimal _atrGapSum;

        public override void Initialize()
        {
            SetStartDate(2019, 1, 1);
            SetEndDate(2020, 12, 31);
            SetCash(100000);
            _spy = AddEquity("SPY", Resolution.Daily).Symbol;

            const int period = 20;
            _movingAverages["SMA"] = SMA(_spy, period);
            _movingAverages["EMA"] = EMA(_spy, period);
            _movingAverages["LWMA"] = LWMA(_spy, period);
            _movingAverages["HMA"] = HMA(_spy, period);
            _movingAverages["KAMA"] = KAMA(_spy, period);
            foreach (var name in _movingAverages.Keys)
            {
                _maStats[name] = (0m, 0, null);
            }

            _atrHelperDefault = ATR(_spy, 14);
            _atrWilder = ATR(_spy, 14, MovingAverageType.Wilders);
            _rsi = RSI(_spy, 14);
            _stochastic = STO(_spy, 14, 3, 3);
            _williams = WILR(_spy, 14);

            SetWarmUp(TimeSpan.FromDays(60), Resolution.Daily);

            PlotIndicator("Moving averages", _movingAverages.Values.ToArray());
            PlotIndicator("ATR: helper default vs Wilder", _atrHelperDefault, _atrWilder);
            PlotIndicator("Oscillators", _rsi, _stochastic.StochK, _williams);
        }

        public override void OnData(Slice slice)
        {
            if (IsWarmingUp || !slice.Bars.TryGetValue(_spy, out var bar) || !_movingAverages.Values.All(x => x.IsReady))
            {
                return;
            }

            _samples++;
            var close = bar.Close;
            foreach (var (name, ma) in _movingAverages)
            {
                var value = ma.Current.Value;
                var side = close >= value ? 1 : -1;
                var (sumDistance, crossings, lastSide) = _maStats[name];
                _maStats[name] = (
                    sumDistance + Math.Abs(close - value) / close,
                    crossings + (lastSide.HasValue && lastSide.Value != side ? 1 : 0),
                    side);
            }

            if (_rsi.Current.Value > 70 || _rsi.Current.Value < 30) _rsiExtreme++;
            if (_stochastic.StochK.Current.Value > 80 || _stochastic.StochK.Current.Value < 20) _stochasticExtreme++;
            if (_williams.Current.Value > -20 || _williams.Current.Value < -80) _williamsExtreme++;
            _atrGapSum += Math.Abs(_atrHelperDefault.Current.Value - _atrWilder.Current.Value) / close;
        }

        public override void OnEndOfAlgorithm()
        {
            if (_samples == 0)
            {
                Log("IndicatorLab: no samples collected");
                return;
            }

            Log($"IndicatorLab: {_samples} daily bars of SPY after warm-up");
            Log("IndicatorLab: moving average | avg distance from price (lag) | price crossings (noise)");
            foreach (var (name, stats) in _maStats.OrderBy(x => x.Value.SumDistance))
            {
                Log($"IndicatorLab:   {name,-5} | {stats.SumDistance / _samples:P2} | {stats.Crossings}");
            }
            Log($"IndicatorLab: share of bars in overbought/oversold zone: RSI(14) {(decimal)_rsiExtreme / _samples:P1}, " +
                $"Stochastic %K {(decimal)_stochasticExtreme / _samples:P1}, Williams %R {(decimal)_williamsExtreme / _samples:P1}");
            Log($"IndicatorLab: ATR(14) simple vs Wilder: average gap {_atrGapSum / _samples:P3} of price; " +
                $"final values {_atrHelperDefault.Current.Value:F2} vs {_atrWilder.Current.Value:F2}");
        }
    }
}
