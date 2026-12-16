# AGENTS.md

Project handover notes for AI tools live in `PROJECT_NOTES.md` at the repo root.

## Execution & Delegation Policy

- Remain the sole decision-maker for architecture, interfaces, security boundaries, and root-cause analysis.
- Delegate broad codebase discovery to the built-in `explorer` subagent rather than reading large directory trees into the main context.
- For multi-file boilerplate, mechanical refactors, or unit test suites with a clear spec, write a crisp brief (target files, interfaces, acceptance criteria) and delegate execution to the `implementer` subagent, then review the resulting diff yourself.
- Delegate verbose build, lint, and test runs to the `verifier` subagent so raw logs stay out of the main conversation.
- Handle small, tightly coupled edits (1–2 files) directly rather than paying subagent startup overhead.

## Optional usage settings (ask first)

This repo's `.codex/config.toml` uses the defaults: `gpt-6.3-astra` at `medium`, compaction at 200000 tokens, subagents on `gpt-6.2-sol` at `medium`. The options below are switched off. Never apply any of them on your own: if one seems useful, ask the user which ones (if any) they want, and change `.codex/config.toml` only for the ones they pick.

- B: compact at 150000 tokens instead of 200000 (`model_auto_compact_token_limit = 150000`)
- C: ad-hoc subagents on `gpt-6-luna` instead of Sol (`[agents] default_subagent_model = "gpt-6-luna"`)
- D: `plan_mode_reasoning_effort = "high"`
- E: `model_reasoning_effort = "high"` for this repo (Astra on a Plus plan may only offer Light and Medium)
