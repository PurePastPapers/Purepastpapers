# ExamKI shadow question tooling

Data and the overview: `data/examki/README.md` (shadows are made up, not real exam questions).

- `gen/`: one generator per paper (`edx_<spec>_<year>_<series>_<paper>.py`) plus helpers
  (`common.py`, `common1821.py`, `ek9.py`) and `build.py`. `blindprep.py` / `merge_blind.py`
  prepare and merge a blind check (scratch in `/tmp/ek/`); `ek9_prep.py` builds text bundles.
- `approved-examples/`: the 19 pilot shadows William approved on 12 Dec 2026 as the model
  (`pilot-edexcel-shadows.json` is reused as S1 by some June 2025 A-level generators).
- `notes/`: the brief (`examki-shadow-question-brief.md`), `lessons.md`, the batch README,
  progress logs and human review samples, copied from the project files on 16 Dec 2026.
