---
name: lean-where-to-change
description: 'Workflow to find exactly which QuantConnect LEAN files, interfaces, and config keys to change to customize or amend default behavior. Use when asked where to change, how to customize, tweak, override, replace, or extend LEAN behavior (e.g. log to a database, add a custom indicator, change fills or fees, add a live data vendor, change the data folder, add a brokerage, persist results elsewhere).'
argument-hint: 'What you want to change, e.g. "persist all logs to PostgreSQL instead of files"'
---

# Where to change it in LEAN

Turn a customization goal into a concrete, minimal change plan. Don't implement it unless the user asks.

## Procedure
1. **Clarify the goal.** Identify the behavior to change, the mode (backtest, live, or both), whether changing LEAN's source is acceptable, and the language (C# or Python).
2. **Look it up.** Check the change maps first:
   - `lean-extensibility` → [change map](../lean-extensibility/references/change-map.md)
   - `lean-data-pipeline` → [change map](../lean-data-pipeline/references/change-map.md)
   - Only when the user explicitly asks about AWS hosting or reusing LEAN in their own bot: `lean-aws-deployment` → [build vs reuse LEAN](../lean-aws-deployment/references/build-vs-reuse-lean.md)
3. **Check the official docs.** Use the `lean-api-docs` skill to find the docs page for the extension point. Pages under `03 Writing Algorithms/24 Reality Modeling` and `06 LEAN Engine/02 Contributions` often contain the intended recipe and examples.
4. **Check against the code.** Open the interface and the default implementation, and confirm the members and the config key or setter that selects it.
5. **Pick the least invasive option.** In order of preference:
   1. Algorithm-level API (setters, models, indicators, custom data)
   2. Config swap of an engine handler, implemented in your own assembly and loaded with `composer-dll-directory`
   3. Subclassing an existing implementation and overriding virtual members
   4. Editing LEAN's source (last resort; say why it's needed)
6. **Write the answer** in this format:

```markdown
## Goal
One line, plus the mode.

## Recommended approach (option N of 4)
Why this option.

## Files
| Action | File | Notes |
|---|---|---|
| Implement | Common/Interfaces/IXxx.cs | members to implement |
| Copy from | path/ExistingImpl.cs | closest existing implementation |
| Wire in | Launcher/config.json key "xxx" / QCAlgorithm.SetXxx | exact key or API |
| Test | Tests/... | test pattern to mirror |

## Skeleton
Minimal code using the real signatures you verified.

## Documentation
- <Page>: [web](https://www.quantconnect.com/docs/v2/...) · [local](<DOCS_ROOT/...>)
- API reference: [`IXxx` C#](https://www.lean.io/...) · [Python](https://www.lean.io/...)

## Pitfalls
Threading, warm-up, live vs backtest, performance, Python interop.

## Alternatives considered
Short list, with why each was rejected.
```

## Rules
- Only name files, interfaces, and config keys you've verified exist in this checkout.
- Say whether the change survives `git pull` from upstream (options 1–2 do; editing LEAN's source may conflict).
- Offer the "Implement this change" handoff (Local harness) or tell the user to switch agents to implement it.
