---
name: lean-trace-feature
description: 'Step-by-step workflow to trace a QuantConnect LEAN feature end to end through the source code. Use when asked to trace, walk through, explain the code path of, or show how a LEAN feature works internally (e.g. order submission to fill, live data to OnData, scheduled events, universe selection, warm-up, splits and dividends, margin calls, history requests).'
argument-hint: 'Feature to trace, e.g. "MarketOrder from QCAlgorithm to fill in backtesting"'
---

# Trace a LEAN feature

Produce an evidence-based walkthrough of how one feature flows through the LEAN code.

## Procedure
1. **Scope it.** Restate the feature in one line, plus the mode (backtest, live, or both) and language (C# or Python). If the mode is ambiguous, cover backtest first and then note the live differences.
2. **Load context.** Read the matching sections of the `lean-architecture`, `lean-data-pipeline`, or `lean-extensibility` references to get your bearings. Don't stop there.
3. **Find the user-facing entry point.** Usually a `QCAlgorithm` method in `Algorithm/QCAlgorithm*.cs`, a config key in `Launcher/config.json`, or an `IAlgorithm` callback.
4. **Follow the calls.** Go from the entry point into `Common/` → `Engine/` → handlers, searching for the method names you find. At each hop, record the class, method, file path, line number, and the thread it runs on (algorithm thread vs. handler or provider thread) when relevant.
5. **Find the pluggable boundaries.** Note every interface crossed (e.g. `IFillModel`, `ITransactionHandler`, `IDataQueueHandler`), which implementation is used by default, and where that default is chosen (config key, setter, or constructor).
6. **Find the official docs.** Use the `lean-api-docs` skill (topic map or `docs_lookup.py search`) to find the user-facing docs page and its API-reference links. Read the page, and note any gap between what the docs say and what the code does.
7. **Find the proof.** Locate 1–2 regression algorithms in `Algorithm.CSharp/` (or `Algorithm.Python/`) and a unit test in `Tests/` that exercise the feature.
8. **Write the answer** in this format:

```markdown
## <Feature>: big picture
2–4 sentences: purpose, where it sits, backtest vs live.

## Code path
1. [Class.Method](path#Lnn): what happens, and why
2. ...

## Diagram
(mermaid sequenceDiagram or flowchart)

## Extension points on this path
| Interface | Default impl | Chosen at |

## Documentation
- <Page>: [web](https://www.quantconnect.com/docs/v2/...) · [local](<DOCS_ROOT/...>)
- API reference: [`Type` C#](https://www.lean.io/...) · [Python](https://www.lean.io/...)

## See it run
- Regression algorithm: [Name](path)
- Test: [Name](path)

## Next topics
- ...
```

## Rules
- Every step must cite a real file and line you opened during this task. Never cite from memory.
- Keep code excerpts to a few lines; link instead of pasting.
- If a hop can't be resolved (dynamic dispatch, reflection, Python wrapper), say so and list the candidate implementations.
