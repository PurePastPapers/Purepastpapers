# OCR Music: GCSE J536 and A-level H543 question banks

William (7 Dec 2026): "can you add ocr music exam qs onto the site, with the token saving strategies".
Two new site subjects: `OCR_GCSE_MUSIC_J536` (pack slug `ocrgcsemusic`) and `OCR_ALEVEL_MUSIC_H543`
(`ocralmusic`). Only the written Listening and appraising component (J536/05, H543/05) is examined;
performing and composing are NEA. AS H143 is not imported.

## Coverage (7 Dec 2026)

| Subject | Papers | Units | Practisable without the recording |
| --- | --- | ---: | ---: |
| GCSE J536/05 (80 marks, 1 h 30) | Nov 2021, Jun 2022-2025, specimen | 231 | 0 |
| A-level H543/05 (120 marks, 2 h 30) | Nov 2021, Jun 2022-2025, specimen | 139 | 67 |

- Every printed tariff is one unit; every paper reconciles. H543 Section C is a choice group
  (two of eight 25-mark essays, `choice_choose: [2]`, `tools/boards/ocr/music_choices.py`); the
  "two different Areas of Study" rule is in the printed rubric only.
- **Recordings:** OCR sends the music tracks to centres (Digital File Despatch); none are public.
  A unit that needs a track carries `context.required_stimulus_unavailable`, so it is listed on its
  paper but left out of practice and tests. Not flagged: H543 Section C essays and the knowledge
  parts listed with `"audio": false` in the config overrides (context questions such as Section B (b)).
  Every GCSE question is played from an extract, so none is practisable (William, 7 Dec: GCSE practice shows only the notice).
- H543 units link the official insert (scores, lead sheets). Full-page scores printed in the GCSE
  paper ("printed opposite") are a shared figure (`Qn_score.webp`), not part of each crop.
- Nov 2021 J536 has an OCR post-exam correction replacing the Q5 score page; it is linked on Q5.
- Two H543 covers (Nov 2021, Jun 2024) are scanned with no text: the spec's total and time stand in
  (`totals`, `minutes` in the config).
- Section B prescribed works change every year; past Section B questions are on earlier works
  (catalogue note says so).

## Tags

Spec trees: Areas of Study as topics, the spec's listed genres/styles as points (GCSE AoS2-5:
15 points; A-level AoS1-6: 37 points). Every question was tagged by hand from its text and the
scheme's track list (`overrides` in `tools/boards/ocr/gcse_quals.json`, keyed by paper and `Qn` or
part label). `reviewer_type` is model. No dependency links.

## Rebuild

```sh
python3 -m tools.boards.ocr.gcse_catalogue J536 H543 --sources RESEARCH/sources --pages RESEARCH/pages
python3 -m tools.boards.ocr.gcse_written_bank J536 H543 --sources RESEARCH/sources --write --fetch
python3 -m tools.boards.ocr.gcse_choices ocrgcsemusic ocralmusic
python3 -m tools.boards.ocr.music_choices
python3 tools/assets/compact.py --slug ocrgcsemusic && python3 tools/assets/compact.py --slug ocralmusic
node tools/public/build.mjs
node --test tests/ocr-music-bank.test.mjs && npm run validate && npm test
node tools/boards/qa/browser-bank.cjs OCR_ALEVEL_MUSIC_H543 ocralmusic   # with npm start
```

Pages are cached as `music-j536-from-2016.html` and `music-h143-h543-from-2016.html`. Importer
options added for Music (all opt-in, other subjects unchanged): `level`, `qual_path`,
`components`, `minutes`, `totals`, `strict_labels` (question margin from "N This question/Track/
Area of Study" rows, watermark letters, notes pages, true/false roman lists, tick-box options,
score pages), `question_topics`, `audio`/`audio_sections`/`audio_note`, `overrides`.
