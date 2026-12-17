# Antigravity setup (adapted from the Opus-lead Claude Code config)

This is the Google Antigravity version of the repo's Claude Code setup (`.claude/settings.json`, `.claude/agents/implementer.md`, `.claude/agents/verifier.md`, `CLAUDE.md`, merged in PR #654). Give this file to Antigravity, or follow it yourself. Checked against the official Antigravity docs (antigravity.google/docs: Rules, Custom subagents, Choose a model, Settings) on 17 Dec 2026.

## 1. What is already in the repo

Antigravity finds these on its own when the repo is opened as a project. Nothing to install.

| File | What it does | Claude Code original |
| --- | --- | --- |
| `.agents/rules/delegation.md` | `always_on` rule: points to `PROJECT_NOTES.md` and sets the Execution & Delegation Policy | `CLAUDE.md` |
| `.agents/agents/implementer.md` | Custom subagent for bounded, well-specified code changes; model tier `flash` | `.claude/agents/implementer.md` (Sonnet) |
| `.agents/agents/verifier.md` | Custom subagent that runs tests and returns a short pass/fail; model tier `flash`; only `read_file`, `run_command`, `send_message` (cannot edit files) | `.claude/agents/verifier.md` (Haiku, no Edit/Write) |

`.agents` is already listed in `.assetsignore`, so none of this ships to the live site.

Differences from the Claude version, and why:

- Claude's built-in `Explore` subagent is Antigravity's built-in `research` subagent, so the rule names `research`.
- Claude Opus 5.5 / Sonnet 5.5 / Haiku become Gemini models (see section 2). Antigravity subagents can only pick a Gemini model tier: `inherit`, `flash` or `pro`. Both helpers use `flash`, the cheap fast tier, which matches the intent of `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` and the Haiku verifier. Change a file to `pro` or `inherit` if the work needs more depth.
- `maxTurns`, `effort` and `omitClaudeMd` have no Antigravity equivalent, so they are left out.
- The rule adds one line: do not start `/swarm`, `/boost` or `/teamwork` unless asked, because they use much more quota.
- Only the two helper agents are ported. The ten `ppp-*` area agents in `.claude/agents/` are not ported yet.

## 2. Settings to change in the Antigravity app (cannot be set from the repo)

This setup uses **Gemini models only**. The lead model lives in the app's settings, not in a repo file. The Gemini version of "Opus leads, Sonnet does the work" is "Gemini 4 Neon leads, Gemini 4 Hydrogen does the work":

1. Open **Settings > Models > Orchestrator Settings**.
2. **Orchestrator Model (planner):** Gemini 4 Neon, thinking level **Medium** (stands in for Claude Opus 5.5 at medium effort).
3. **Executor Model:** Gemini 4 Hydrogen, thinking level **Medium** (stands in for Claude Sonnet 5.5 at medium effort).
4. In a conversation, pick **Orchestrator** in the model selector under the prompt box.
5. Do not pick the Claude models in the model selector for this repo.

Orchestrator makes the planner explore, plan and review, and hands file edits, builds and tests to the executor, which is the same split as the Claude setup.

Plan needed: Orchestrator and Gemini 4 Neon need Google AI Ultra or a paid Google AI Pro plan (or a trial on an eligible premium device). Gemini 4 Carbon (Medium) can be the planner instead of Neon. On Free or Google AI Plus, Orchestrator is not offered: pick Gemini 4 Hydrogen on its own.

No equivalent found:

- `autoCompactWindow: 200000`: the Antigravity docs show no setting for when to compact. Turn on **Settings > Appearance > Advanced Settings > Chat Layout > Context and quota indicator** to watch context use instead.

## 3. Things to know

- Rules from `AGENTS.md`, `GEMINI.md` and `.agents/rules/*.md` all load together. Codex's `AGENTS.md` (branch `claude/project-thread-rilgkj`, not on `main`) would also load in Antigravity if it is merged; it names Codex's `explorer` subagent and `.codex/config.toml`, which Antigravity should ignore.
- Every file in `.agents/rules/` must start with frontmatter and a valid `trigger` (`always_on`, `model_decision`, `glob`, `manual`), or Antigravity drops it silently.
- Always-on rules share a 20,000-token budget, and each rule file is cut at 24 KB. `PROJECT_NOTES.md` is about 25 KB, so the rule only points to it (`@PROJECT_NOTES.md`) and does not inline it.
- A misspelled tool name in a subagent's `tools` list can make it hang. The verifier uses only tool names shown in the official docs.
- Check what loaded under **Customizations > Installed > Skills & Rules** and **Custom Agents**.

## 4. Prompt to paste into Antigravity

> Read `docs/ANTIGRAVITY-SETUP.md`, `.agents/rules/delegation.md`, `.agents/agents/implementer.md`, `.agents/agents/verifier.md` and `PROJECT_NOTES.md`. Confirm that the delegation rule and both custom subagents are loaded (Customizations > Installed). Use Gemini models only. Then work as the lead agent described there: plan and review yourself, use `research` for broad discovery, hand bounded multi-file work to `implementer` with a clear brief, and send test runs (`npm test`, `npm run validate`) to `verifier`. Do not change `.claude/`, `.codex/`, `CLAUDE.md` or `AGENTS.md`.
