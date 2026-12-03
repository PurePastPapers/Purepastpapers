# PPP chat threads

Each thread is a Claude Code subagent in `.claude/agents/` with that area's files, docs and gotchas preloaded.

Start a dedicated session as one thread:

```bash
claude --agent ppp-ui
```

Or call one from any session by typing `@ppp-ui ...` or asking for it by name.

| Thread | Use it for |
| --- | --- |
| `ppp-ui` | Views, CSS, theming, responsive, accessibility |
| `ppp-database` | Supabase migrations, RLS, edge functions, DB tests |
| `ppp-question-bank` | Importing papers, tagging, data packs, examiner reports, handovers |
| `ppp-engine` | Filtering, test builder, marking, analytics, PDF export, feature flags |
| `ppp-accounts-sync` | Auth, progress sync, offline, privacy consent |
| `ppp-teacher-terminal` | Classes, homework, pupil data sharing (not launched) |
| `ppp-flashcards` | FSRS, catalogue, Anki/CSV import |
| `ppp-ai-marking` | ai-marking function, evidence, pilot, calibration |
| `ppp-release-qa` | Tests, CI, Cloudflare deploys, audits |
| `ppp-product` | Roadmap, idea triage, strategy, legal and safeguarding risk |

Boundaries are file-based, so cross-cutting work (e.g. homework touches UI, DB and teacher) should start in the thread that owns the riskiest part.
