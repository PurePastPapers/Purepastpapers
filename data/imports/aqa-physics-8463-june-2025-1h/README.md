# AQA GCSE Physics June 2025 Higher Paper 1

This review snapshot completes the standard public 8463/1H form in the isolated Physics candidate. It builds on the #229 Higher pilot and #233 Foundation control and leaves the live catalogue untouched.

| Scope | Coverage |
| --- | --- |
| AQA GCSE Physics 8463/1H, June 2025 | 39 exact parts across questions 01–10, all 100 marks, 105 minutes |
| Examiner report | All 39 parts link to their printed headings in the 11-page official report |
| Source crops | 95 lossless assets, including every diagram, full answer scaffolds and both complete levels grids |
| AQA GCSE Physics 8463/1F, June 2025 | Existing 58 parts, 100 marks, 105 minutes. Pack, report and crop catalogue byte-identical. |
| 8463/2F and 8463/2H, June 2025 | Await source and part review |
| June 2026 assessment papers | AQA schedules public release for 9 July 2027 |

The Higher paper keeps the exact existing 03.2 and 03.3 records and all six pilot crop bytes. Earlier figures, experimental setups and shared equations directions are unscored context. Review found no part-specific earlier-answer or error-carried-forward requirement on this Higher form. The Foundation 03.2 → 03.3 dependency remains in place. Higher and Foundation common material retains both papers' printed references, source numbering, tier and official attribution.

The [official assessment catalogue](https://www.aqa.org.uk/subjects/physics/gcse/physics-8463/assessment-resources) identifies the standard form, scheme, report and component-specific equation sheet pinned in the [coverage record](data/imports/aqagcsephysics/coverage.json). The June 2025 official acknowledgements booklet has no reference for Physics or 8463. The source report remains page links and metadata. [AQA acknowledgements](https://www.aqa.org.uk/about-us/who-we-are/our-standards/copyright-and-intellectual-property-policy/copyright-acknowledgement-booklets), [publication calendar](https://www.aqa.org.uk/exams-administration/exams/whats-available-when)

## Reproduce the checks

In an isolated review checkout, apply the Physics pilot and then the Foundation overlay listed in [overlays.json](overlays.json). Verify each new replacement against the applied Foundation preimage recorded in that manifest. The complete overlay was tested at `e6943653959b8aff2077bed955353f78be5751ab`.

```sh
python3 -B tools/aqagcsephysics/build_foundation.py --component 1H --scratch /path/to/verified-physics-sources
node tools/aqagcsephysics/check-pilot.mjs --data-only
node tools/aqagcsephysics/check-pilot.mjs
```

The builder uses the original pilot's source scratch format and checks all printed tariffs, per-question totals, level-table maximums, exact report headings, and equation-sheet instructions against the pinned materials. The browser check runs on localhost with an isolated demo profile and supports `PLAYWRIGHT_MODULE` and `PPP_TEST_CHROMIUM` for an existing local toolchain.

The [independent source audit](independent-audit.json) returned zero findings across 97 scored parts, 237 assets and both report bundles. The [browser replay](browser-checks.txt) verified Individual Questions, tier-separated Build a Test and saved Review, and both complete 105-minute Paper 1 sittings reopening at 1/100.
