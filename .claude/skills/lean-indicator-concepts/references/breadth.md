# Market breadth indicators

**The question this family answers:** *Is the whole market participating, or are a few stocks carrying the index?*

Breadth looks across many symbols at once. An index rising while most of its members fall ("narrow breadth") is a classic warning sign; broad participation confirms a move.

One-line stories for every member are in the [catalog](./catalog.md#market-breadth).

## Members compared

| Indicator | Measures | Horizon | Notes |
|---|---|---|---|
| ADDIFF | Advancers - decliners | Daily snapshot | Cumulate it yourself to get the classic A/D line |
| ADR | Advancers / decliners | Daily | Ratio exaggerates on days with few decliners |
| ADVR | Advancing volume / declining volume | Daily | Where the money traded |
| TRIN (Arms) | ADR / ADVR | Intraday/daily | < 1 bullish volume tilt, > 1 bearish; very noisy; read smoothed |
| MOSC (McClellan Oscillator) | EMA19 - EMA39 of advances - declines | Short/intermediate | Breadth momentum; zero-line crosses |
| MSI (Summation Index) | Running total of MOSC | Intermediate/long | Breadth trend |
| NHNL / NHNLV | New highs vs new lows (count / volume) | Intermediate | Internal strength; expanding new lows in a rising index is a warning |

**Pros:** independent information compared with the index price itself; good for regime filters. **Cons:** needs a well-defined basket and synchronized data; sensitive to basket composition (survivorship).

## LEAN notes (verified)
- Breadth helpers take a **list of symbols**, e.g. `TRIN(IEnumerable<Symbol> symbols)` (`Algorithm/QCAlgorithm.Indicators.cs:2865`); `MOSC` and `MSI` default to 19/39.
- `AdvanceDeclineIndicator` becomes ready once it has a previous period for at least one symbol (`Indicators/AdvanceDeclineIndicator.cs:88`). Make sure all basket members are subscribed at the same resolution so each period is complete.

## Learn more
- Market indicators overview: https://chartschool.stockcharts.com/table-of-contents/market-indicators
- Advance-decline line: https://chartschool.stockcharts.com/table-of-contents/market-indicators/advance-decline-line
- Arms Index (TRIN): https://chartschool.stockcharts.com/table-of-contents/market-indicators/arms-index-trin
- McClellan Oscillator: https://chartschool.stockcharts.com/table-of-contents/market-indicators/mcclellan-oscillator
- McClellan Summation Index: https://chartschool.stockcharts.com/table-of-contents/market-indicators/mcclellan-summation-index
- Market breadth (concept): https://en.wikipedia.org/wiki/Market_breadth
