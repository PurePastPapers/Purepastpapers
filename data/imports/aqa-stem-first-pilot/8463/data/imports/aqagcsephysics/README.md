# AQA GCSE Physics 8463 June 2025 pilot

This local integration candidate covers four authentic Paper 1 parts. Both official papers are 105 minutes and 100 marks. The interactive totals below are partial coverage.

| Official component | Interactive parts and caps | Question PDF pages | Scheme PDF pages | Report PDF page | Interactive marks |
| --- | --- | --- | --- | --- | --- |
| 8463/1F Foundation | 02.4 (1), 02.5 (3) | 9 | 9, 10 | 4 | 4 of 100 |
| 8463/1H Higher | 03.2 (1), 03.3 (4) | 8–9 | 12 | 5 | 5 of 100 |

Both selected pairs share a printed instruction and the exact component's equation insert. Each calculation can be answered from its given data and the official insert without an earlier scored response. The packs preserve the printed part order and both tier identities. The Higher graph question includes the preceding investigation and Figures 5–6, excluding the scored 03.1 sibling. Foundation 02.4 retains its answer rule, and the Higher 03.2 crop contains all four checkboxes. The scheme crops keep each printed reference, mark column, rubric and specification references.

[Assessment sources](assessment-sources.json) records the AQA public catalogue, eight original publisher filenames, source URLs, publisher SHA-1 values and verified SHA-256 values. The linked AQA June 2025 copyright acknowledgements booklet identifies no third-party material under Physics or 8463. The four report part links are anchored to their own public report pages and the report data contains page metadata only.

The rest of June 2025 and all other exam series remain outside the pilot. June 2026 papers, schemes and reports are scheduled for public release on 9 July 2027. [AQA publication calendar](https://www.aqa.org.uk/exams-administration/exams/whats-available-when)

## Reproduce and review

From the repository root, create a scratch directory outside the tracked checkout. Populate it with the eight public PDFs and acknowledgement booklet from the assessment inventory. Keep their original names, write the inventory's `records` array to `sources.json`, and name the acknowledgement booklet `acknowledgements.pdf`. The builder validates source lengths, both hashes, document identities and equation-sheet cover, full printed paper totals, each pilot tariff, and exact report headings before writing staged content.

```sh
python3 -B tools/aqagcsephysics/build_pilot.py --scratch /path/to/aqa8463-scratch
node tools/aqagcsephysics/check-pilot.mjs --data-only
node tools/aqagcsephysics/check-pilot.mjs
```

The last command uses the repository's optional Playwright dependency and a local Chromium installation. The script can take `PLAYWRIGHT_MODULE` and `PPP_TEST_CHROMIUM` paths for an existing toolchain. It adds the three staged registry fragments to local browser responses only and uses a disposable demo profile. It performs no marking API, school, or live site requests.

Two native packs, 11 checksum-verified lossless WebP crops, page-only report metadata, a three-point pilot specification tree and the course-specific base files are staged. Use the subject, pack-index and report-index fragments here for integrator-owned changes. Keep the `partial` coverage and the official 100-mark totals if previewing the packs in the app.
