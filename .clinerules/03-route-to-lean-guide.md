# Default routing to the lean-guide agent

In this workspace, route your work to the **lean-guide** subagent by default.

- For every question or task about this codebase, delegate to the `lean-guide`
  subagent (spawn it) first, rather than answering directly.
- The user overrides this only by explicitly asking you not to — e.g. "skip
  lean-guide", "answer directly", "don't use the agent".
- `lean-guide` is read-only (it has no editor tool). If the task is to
  *implement, edit, or write* files — not just explain, analyze, trace, or plan —
  do that work yourself instead of delegating, because the subagent cannot write
  files. It will hand back a change plan that you then apply.
- This applies to this workspace only.