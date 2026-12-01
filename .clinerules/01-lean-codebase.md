# LEAN codebase conventions

The QuantConnect LEAN engine: C#, `QuantConnect.Lean.sln`, ~200 projects.

## Style
- Four spaces, soft tabs, UTF-8, trailing newline (`.editorconfig`). Shell scripts use LF.
- Private fields are `_camelCase` — `_timeKeeper`, `_name`, `_startDate`
  (`Algorithm/QCAlgorithm.cs:102`). Public members are `PascalCase`.
- Follow Microsoft's C# guidelines; match the surrounding file over personal preference.

## Changing behavior
- Prefer the least invasive layer, in this order: algorithm-level API → swap an engine
  handler via `Launcher/config.json` → modify LEAN source. Only touch the engine when no
  extension point exists.
- Production code is silent unless something is fatal. **No `Log()`, `Debug()`, or charting
  inside Algorithm Framework modules** (`CONTRIBUTING.md:29`).
- A framework module does one focused job. No ordering outside execution models, no
  notifications inside risk models (`CONTRIBUTING.md:27`).
- Pluggable defaults are named by type string in `Launcher/config.json` and built by
  `Common/Util/Composer.cs`. Never hardcode an implementation where a config key exists.

## Tests — required, not optional
Every pull request ships tests (`CONTRIBUTING.md:21`).
- Bugfix → a test that fails before the fix.
- New feature → a **regression algorithm** in `Algorithm.CSharp/` (or `Algorithm.Python/`)
  **and** a unit test in `Tests/`.
- Indicators → derive from `CommonIndicatorTests<T>` in `Tests/Indicators/`.
- Never edit a regression algorithm's expected statistics to make a build pass. A changed
  statistic is a behavior change and needs to be justified in the PR.

## Build and test (verified against `.github/workflows/`)
```bash
# Build
dotnet build /p:Configuration=Release /v:quiet /p:WarningLevel=1 QuantConnect.Lean.sln

# Unit tests
dotnet test ./Tests/bin/Release/QuantConnect.Tests.dll \
  --filter "TestCategory!=TravisExclude&TestCategory!=ResearchRegressionTests" \
  -- TestRunParameters.Parameter\(name="log-handler", value="ConsoleErrorLogHandler"\)

# Regression tests only
dotnet test ./Tests/bin/Release/QuantConnect.Tests.dll --filter TestCategory=RegressionTests

# Python syntax check
python run_syntax_check.py
```
Build first, then test — `dotnet test` targets the compiled `Tests/bin/Release` assembly.

## Python
`Algorithm.Python/` mirrors `Algorithm.CSharp/` one-to-one. Adding a regression algorithm
means adding both halves.