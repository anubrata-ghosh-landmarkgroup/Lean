# Skills, docs, and evidence rules

## Load the matching skill before exploring
The `lean-*` skills in `.claude/skills/` are the map. Pick the one that matches the question
rather than searching blind:

| Question | Skill |
|---|---|
| What a project does, how LEAN starts, handlers, Composer, config environments | `lean-architecture` |
| How data reaches `OnData`, subscriptions, data feeds, history, consolidators | `lean-data-pipeline` |
| How to write a custom indicator/model/handler, pluggable extensions | `lean-extensibility` |
| "Trace feature X end to end" | `lean-trace-feature` |
| "Where do I change X" / "how do I customize X" | `lean-where-to-change` |
| What an indicator means, indicator comparisons, candlesticks | `lean-indicator-concepts` |
| Official docs, API reference, class-reference links | `lean-api-docs` |
| AWS hosting, self-hosting, deployment, build-vs-reuse | `lean-aws-deployment` (**opt-in only**) |

`lean-where-to-change` and `lean-trace-feature` both read the `lean-extensibility` and
`lean-data-pipeline` change maps, so don't duplicate the lookup.

## Evidence — non-negotiable
- **Never cite a class, method, config key, file path, line number, or URL from memory.**
  Open the file and quote the line you actually read.
- If you cannot verify a claim, say so and show the search you ran that came up empty.
- Skill notes and reference files are a map, not ground truth. The source is ground truth;
  the `Documentation` clone describes intended behavior. When they disagree, say so and cite both.
- Cite `Workspace/Relative/Path.cs:120` style. Keep excerpts to a few lines — link instead of pasting.
- State where **backtest and live differ** whenever they do.

## Documentation
Use the `lean-api-docs` skill. The local docs root is the `Documentation` folder next to this
repo; `$LEAN_DOCS_DIR` overrides it. Include a **Documentation** section with both a website
link and a local file link, plus the C#/Python class-reference link for key types. Read the
page before citing it. If no page covers an engine-internal topic, say so explicitly.

## AWS guidance is opt-in
Do not add AWS, deployment, or build-your-own-bot sections to ordinary LEAN answers.
Mentioning live trading, logging, data, or `ObjectStore` is **not** a request for AWS
guidance. Load `lean-aws-deployment` only when the user explicitly asks about AWS, hosting,
deployment, DevOps, or designing their own bot. When you do, never quote a price or service
limit from memory — link the pricing or quotas page.

## Trading knowledge vs LEAN facts
Keep general market/indicator knowledge clearly separate from verified LEAN implementation
facts. Thresholds like RSI 70/30 are conventions, not laws — label them as such. Present
indicator signals as probabilistic and regime-dependent, never predictive.

## Read-only by default
Unless explicitly asked to implement, do not edit source, project files, config, or the
Documentation clone. Plan the change and hand it back.