# AQA GCSE Trilogy Biology, November 2021

The four indexed Biology papers contribute 146 scored parts. This release verifies 24 of them using the public AQA question and mark-scheme pairs. The November catalogue links and matching component identifiers establish the source. AQA used June 2021 cover identifiers for these November catalogue files.

| Paper | Indexed scored parts | Verified | Held |
| --- | ---: | ---: | ---: |
| Biology 1 Foundation | 42 | 6 | 36 |
| Biology 1 Higher | 30 | 3 | 27 |
| Biology 2 Foundation | 44 | 7 | 37 |
| Biology 2 Higher | 30 | 8 | 22 |
| Total | 146 | 24 | 122 |

The verification replays saved source crops from both official PDFs and matches their pinned digests, exact part labels, prompt tariffs and per-part scheme rows. It checks adjacent scoring boundaries and render pixels. Each eligible crop was then inspected as a prompt, context and scheme set. Biology 2 Foundation 01.5 now includes the printed allele definitions. Biology 2 Higher 05.3 and 05.4 share the complete printed results table. Their old images remain in the bundles for clients with cached packs.

The 122 holds include 30 shared-context scoring or support issues, 20 response-format, dependency or unavailable-evidence issues and 15 overlaps with another response area. The six photosynthesis parts depend on omitted apparatus and method. The fermentation part missing its flask setup also stays held. The [part ledger](aqa-trilogy-2021-biology-ledger.json) records one disposition per scored part. Where an automated check stops at a first issue, further review may find additional issues.

Sitewide eligibility moves from 40,490 to 40,514 of the same 119,238 scored parts after the matching Edge release. Trilogy moves from 276 to 300 of 2,901. Existing scoring caps, IDs and account entitlements apply.

## Reproduce

Place the official files from the ledger under their canonical paper IDs with `-question.pdf` and `-scheme.pdf` suffixes, or pass `--fetch` for the pinned public AQA links.

```sh
python tools/ai-marking-review-synergy.py /path/to/official-pdfs \
  --shard trilogy-2021-biology --ledger /tmp/trilogy-dispositions.json > /tmp/trilogy-pins.js
node tools/ai-marking-catalogue.mjs --audit
node --test tests/ai-marking-gcse-science.test.mjs
node --test --test-name-pattern='2021 Trilogy' tests/ai-marking-browser.test.mjs
```

Deploy the verified frontend before updating the archive review manifest and catalogue in the existing Edge Function. Keep JWT verification on. Use the preceding Edge package and the preceding frontend commit for rollback. Signed-in model verification requires an approved disposable account.
