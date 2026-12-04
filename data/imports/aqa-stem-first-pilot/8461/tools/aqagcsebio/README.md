# AQA GCSE Biology 8461 · June 2025 pilot

The local pilot covers Paper 1 Foundation Question 01, all eight marked parts and 12 marks. Its native booklet keeps the original 100-mark total and advertises 12 available practice marks. Paper 1 Higher and both Paper 2 tiers have official PDF links and resource-only entries in this checkpoint. Global subject, pack and report indexes are supplied by the preview overlay. This checkpoint is pending independent packaging and release review.

## Rebuild and check

```sh
python -m tools.aqagcsebio.build --cache ../aqa-8461-pilot-work/sources
node tools/aqagcsebio/check-pilot.mjs
python tools/boards/preview.py --fragments data/imports/aqagcsebio --port 5192
```

In another terminal, run `node tools/aqagcsebio/browser-pilot.cjs` with the repository’s development Playwright. Set `CHROME_PATH` if Chromium is supplied separately. The site preview needs the ordinary tracked `data/reports/index.json` from main, which a sparse checkout may omit. The pilot test uses a disposable demo profile and loopback requests. It exercises Individual Questions, source and mark-scheme pixels, the exact examiner-report page, 320/390/768/1440-pixel widths, Build a Test, self-marking and saved review.

## Source coverage and holds

The 12 public June 2025 question paper, mark scheme and examiner-report files are pinned to publisher SHA-1 and locally checked SHA-256. Each of the four papers has 100 verified raw marks and a duration of 105 minutes. All 199 printed parts reconcile to their matching official scheme rows. The review preserves the level boundaries and indicative content for ten schemes with mark ranges. The remaining allowed groups need their question and context pixels reviewed before inclusion. [AQA assessment resources](https://www.aqa.org.uk/subjects/biology/gcse/biology-8461/assessment-resources)

| Component | Question groups held for credited third-party figures | Marks held |
| --- | --- | ---: |
| 8461/1F | Q05, Figure 8 | 16 |
| 8461/1H | Q06, Figure 8 | 9 |
| 8461/2F | Q01, Q03, Q08, Q09, Figures 1, 6, 13 and 14 | 38 |
| 8461/2H | Q01, Q02, Q06, Q08, Figures 1, 2, 6 and 8 | 48 |

The staged questions preserve source figures, a matching diagram, choice boxes and a ruled table. All eight report parts open page 4 or 5 of the matching official PDF. The metadata has no report excerpts or images. No source PDFs are part of the checkpoint. The original question and scheme links remain available. [AQA copyright acknowledgements, June 2025 page 33](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF#page=33)

The two app modes were checked with self-marking. Publishing this pack would require independent review of the AI marking catalogue and any automatic eligibility it derives from public indexes.
