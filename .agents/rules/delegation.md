---
trigger: always_on
description: "PurePastPapers lead-agent and delegation policy: plan and review yourself, hand bounded work to the implementer and verifier subagents."
---

# PurePastPapers: lead agent and delegation policy

Project handover notes for AI tools live in @PROJECT_NOTES.md at the repo root. Read it before any non-trivial change.

## Execution & Delegation Policy

- Remain the sole decision-maker for architecture, interfaces, security boundaries, and root-cause analysis.
- Delegate broad codebase discovery to the built-in `research` subagent rather than reading large directory trees into the main context.
- For multi-file boilerplate, mechanical refactors, or unit test suites with a clear spec, write a crisp brief (target files, interfaces, acceptance criteria) and delegate execution to the `implementer` subagent, then review the resulting diff yourself.
- Delegate verbose build, lint, and test runs to the `verifier` subagent so raw logs stay out of the main conversation.
- Handle small, tightly coupled edits (1–2 files) directly rather than paying subagent startup overhead.
- Do not start `/swarm`, `/boost` or `/teamwork` unless the user asks for one: they use far more quota than a single subagent.
