# AQA GCSE science archive source review

This batch covers June 2022–2024 Biology and Synergy plus June 2022 Chemistry. Each eligible record is a separately scoreable, written one- to three-mark part linked to its printed scheme row.

| Shard | Papers checked | Eligible | Held | Source unverified |
| --- | ---: | ---: | ---: | ---: |
| Biology 2022 | 4 | 18 | 176 | 0 |
| Biology 2023 | 4 | 38 | 184 | 0 |
| Biology 2024 | 2 | 16 | 88 | 0 |
| Chemistry 2022 | 4 | 21 | 195 | 0 |
| Synergy 2022 | 8 | 1 | 398 | 0 |
| Synergy 2023 | 6 | 3 | 284 | 0 |
| Synergy 2024 | 8 | 25 | 378 | 0 |
| Total | 36 | 122 | 1703 | 0 |

22 papers have at least one eligible part. The source audit matches the exact official question and scheme cover, the indexed PDF digests, the printed tariff and rubric row, and independently rendered crop regions. When a 2022 booklet omits its printed date, the exact first-page series, qualification and component identifier is required alongside the qualification label and the separately dated mark scheme. The verifier checks adjacent scoring regions and ruled answer areas. Visual checks identified clipped sentence prompts and prior response content, which were held. Trilogy C2H and Trilogy Physics are outside this batch.

| First reason recorded for a held part | Parts |
| --- | ---: |
| Additional or preceding evidence not verified | 1 |
| Crop overlaps the response area of another scoring unit | 96 |
| Independent tariff or scheme unresolved | 166 |
| Official source or regions differ from pack | 89 |
| Option-based crop awaits boundary and option-completeness review | 85 |
| Practical microbiology investigation outside the written archive review | 9 |
| Printed tariff missing from the question crop | 6 |
| Published crop bytes fail source comparison | 4 |
| Question crop omits the sentence to complete | 1 |
| Question or context crop crosses a scored-unit boundary | 1 |
| Response format, dependency or unavailable evidence | 417 |
| Scheme has a different or additional part label | 2 |
| Scope or record type | 2 |
| Sentence-completion prompt requires a verified full blank and surrounding text | 55 |
| Shared context includes text before the official parent heading | 277 |
| Shared context includes unsupported or scored material | 475 |
| Stem crop shows ruled response space from before the parent question | 15 |
| Stem includes an adjacent answer field | 1 |
| Stem includes the preceding part’s incomplete equation | 1 |

### Reproduce

The verifier uses PyMuPDF and Pillow. Supply the official PDFs under their canonical paper IDs or use `--fetch --published-bundles` to check the documented versions and discard each temporary pair. Check each per-paper source error before refreshing the manifest.

```sh
python3 tools/ai-marking-review-synergy.py /path/to/official-pdfs \
  --shard biology-2022 --shard biology-2023 --shard biology-2024 \
  --shard chemistry-2022 --shard synergy-2022 --shard synergy-2023 --shard synergy-2024 \
  > /tmp/ai-marking-gcse-science-archive-review.js
git show 13f96394d41a4e03bcbe57a3bc66717204c0170f:js/data/ai-marking-gcse-science-archive-review.js > /tmp/archive-original.js
cmp /tmp/ai-marking-gcse-science-archive-review.js /tmp/archive-original.js
node tools/ai-marking-catalogue.mjs --audit
node --test tests/ai-marking-gcse-science.test.mjs tests/ai-marking-synergy.test.mjs
```

The browser regression uses synthetic responses and a mocked marker. Deploy the reviewed frontend and matching Edge catalogue, evidence resolver, and archive manifest. Preserve the existing JWT configuration. The preceding Edge bundle and frontend commit are the rollback points.
