# Volume and money-flow indicators

**The question this family answers:** *Is there conviction (money) behind the price move?*

Volume indicators confirm or question price: a rally on rising volume/accumulation is "healthier" than one on fading volume. They need real traded volume, so they suit equities and futures; spot FX and CFDs usually have no meaningful volume.

One-line stories for every member are in the [catalog](./catalog.md#volume--money-flow).

## Sub-families compared

| Sub-family | Members | Idea | Pros | Cons |
|---|---|---|---|---|
| Cumulative lines | OBV, SOBV, AD, ASI | Running total of signed volume (or swing) | Shows accumulation/distribution trends; divergences | Level depends on the start date; compare slopes, not values |
| Bounded flow | CMF, MFI | Share of volume flowing in over N bars | Comparable over time; bounded | Thresholds are conventions |
| Flow momentum | ADOSC (Chaikin), KVO, FI, EMV | Rate of change / force of volume flow | Earlier signals | Noisy; several parameters |
| Price anchors | VWAP, VWMA | Volume-weighted price | Execution benchmark; institutional reference | VWAP resets daily |
| Distribution | VP (volume profile), TP (time profile) | Volume/time spent at each price | Shows accepted vs rejected prices (value area, point of control) | Needs fine-grained data |
| Participation | RDV | Today's volume vs usual for this time of day | Spots unusual activity early | Needs intraday data and history |

**How they differ**
- **OBV** counts the whole bar's volume as buying or selling based only on the close-to-close direction; crude but robust.
- **A/D line** and **CMF** weight volume by *where the close sits in the bar's range*: a close near the high counts as accumulation even on a down day. More nuanced, but blind to gaps.
- **MFI** is "RSI with volume": use it where you would use RSI but want volume confirmation.
- **Force Index** multiplies price change by volume: big move on big volume = strong force.

## LEAN notes (verified)
- Volume indicators derive from `TradeBarIndicator` (`Indicators/TradeBarIndicator.cs:25`) and need **TradeBar** data (`OnBalanceVolume` at `Indicators/OnBalanceVolume.cs:27` is one example).
- `OBV` and `AD` warm up after one bar, but their **level is arbitrary** (it depends on the first bar processed); compare changes or divergences, not absolute values.
- `ChaikinOscillator` is an alias of `AccumulationDistributionOscillator` (helpers `CO` and `ADOSC`).
- `VWAP(symbol)` → `IntradayVwap` resets at each new day (`Indicators/IntradayVwap.cs:41`); `VWAP(symbol, period)` is a rolling window (`Algorithm/QCAlgorithm.Indicators.cs:2693`).

## Learn more
- OBV: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/on-balance-volume-obv
- Accumulation/Distribution line: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/accumulation-distribution-line
- Chaikin Money Flow: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/chaikin-money-flow-cmf
- Money Flow Index: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/money-flow-index-mfi
- VWAP: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/volume-weighted-average-price-vwap
- Volume by price: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/volume-by-price
