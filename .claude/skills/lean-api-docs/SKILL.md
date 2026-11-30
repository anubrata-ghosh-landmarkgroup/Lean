---
name: lean-api-docs
description: 'Find and cite the official QuantConnect documentation (local clone of github.com/QuantConnect/Documentation) and the LEAN API reference. Use whenever a question involves the LEAN API or how to use a feature in an algorithm: QCAlgorithm methods (AddEquity, History, SetWarmUp, indicators, orders, Schedule, ObjectStore, Log), event handlers, universes, consolidators, custom data, reality models (fills, fees, slippage, brokerage, buying power), Algorithm Framework models, live trading, data providers, data format, Lean CLI, or contributing indicators, datasets, or brokerages to LEAN. Also use to get class-reference links for a C# or Python type.'
argument-hint: 'Topic or type, e.g. "custom indicators" or "IDataQueueHandler"'
---

# Official LEAN documentation and API reference

The user cloned the official docs repo next to LEAN:

- **Local docs root:** the `Documentation` folder next to the LEAN repo (`$LEAN_DOCS_DIR` overrides it). `docs_lookup.py` prints it as `Docs root:`; use that absolute path as `<DOCS_ROOT>` in local links
- **Website:** `https://www.quantconnect.com/docs/v2/...`
- **API (class) reference:** `https://www.lean.io/docs/v2/lean-engine/class-reference/{cs|py}/...`

## When to use
Use this skill in any answer that touches the public LEAN API or user-facing behavior. Include a **Documentation** section in the answer even when the main focus is engine internals. Skip it only for pure engine-internal questions with no user-facing counterpart, and say that no docs page covers the topic.

## Procedure
1. **Find pages.** Check the [topic map](./references/docs-map.md) first. If the topic isn't there, run the lookup script from the LEAN repo root:
   - `python3 .claude/skills/lean-api-docs/scripts/docs_lookup.py search <words> [--lang python|csharp]` lists matching pages with local path, website URL, per-section anchors, and matching docs-repo skills.
   - `python3 .claude/skills/lean-api-docs/scripts/docs_lookup.py url "<docs path>"` converts a docs folder or file to its URL and lists the `Resources/` files it includes.
   - `python3 .claude/skills/lean-api-docs/scripts/docs_lookup.py type <TypeName> ...` gives verified C# and Python class-reference links, using the LEAN source to find the namespace.
2. **Read before citing.** Open the page's section files. Page content often lives in `Resources/` through PHP includes (`<? include(DOCS_RESOURCES."/x/y.php") ?>` → `Resources/x/y.php`), so use the `url` command to list them. Pages hold both C# and Python content; prefer the user's language.
3. **Use the docs repo's own skills for "how do I use X".** `skills/csharp/<topic>/SKILL.md` and `skills/python/<topic>/SKILL.md` are concise, maintained guides (indicators, history, orders, universes, importing-data/custom-data, logging, live-trading, scheduled-events, ...). Read the matching one and cite it.
4. **Reconcile docs with code.** Docs describe intended, user-facing behavior; the LEAN source is the ground truth for this checkout. If they disagree, say so and cite both.
5. **Cite in the answer** using the format below.

For indicators, `python3 .claude/skills/lean-indicator-concepts/scripts/indicator_info.py <name>` prints the exact *Supported Indicators* docs page (web + local) for any LEAN indicator or candlestick pattern.

## Citation format
```markdown
### Documentation
- **<Page title>**: [web](https://www.quantconnect.com/docs/v2/...#NN-Section) · [local](<DOCS_ROOT>/<numbered path>/<NN Section>.html)
- **API reference**: [`TypeName` C#](https://www.lean.io/...cs/...) · [Python](https://www.lean.io/...py/...)
- **Docs skill**: [skills/<lang>/<topic>/SKILL.md](<DOCS_ROOT>/skills/<lang>/<topic>/SKILL.md)
```
Folder paths contain spaces, so wrap local link targets in angle brackets: `[local](</Users/.../28 Indicators/07 Custom Indicators>)`.

## Rules for building links
- **Docs URL:** drop each folder's leading number, lowercase, spaces → hyphens, prefix `https://www.quantconnect.com/docs/v2/` (same rule as `url_check.py` in the docs repo). Section anchor = file name without extension, spaces → hyphens, case kept: `02 Define Indicators.html` → `#02-Define-Indicators`.
- **C# class reference:** `cs/{class|interface|struct}` + namespace and type joined with `_1_1` + `.html`, with generic parameters dropped (`WindowIndicator<T>` → `classQuantConnect_1_1Indicators_1_1WindowIndicator.html`). Enums are documented on `cs/namespace<Namespace>.html`.
- **Python class reference:** `py/<Namespace>/<Type>/`; enums are on `py/<Namespace>/`. Python method names are snake_case.
- Use `www.quantconnect.com` for every docs page, including `06 LEAN Engine` and `05 Lean CLI` (their `lean.io` mirrors can return errors).
- Don't cite `07 Meta`, `08 Drafts`, or the `9x ... Home` folders.
- The docs clone can lag behind or run ahead of the LEAN checkout. If an API in the docs doesn't exist in source, flag it.
