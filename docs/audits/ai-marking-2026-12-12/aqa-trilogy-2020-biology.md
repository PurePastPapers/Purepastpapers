# AQA GCSE Trilogy Biology, November 2020

The four Biology papers contain 150 indexed scored parts. The official question and scheme files match all eight catalogue hashes. AQA's November collection uses June 2020 identifiers on the question paper covers and legacy W-MS-NOV20 URLs for the schemes. The [part ledger](aqa-trilogy-2020-biology-ledger.json) records source links, digests, part dispositions and the source pages for each individually checked part.

| Paper | Indexed scored parts | Verified | Inspected holds | Awaiting individual review |
| --- | ---: | ---: | ---: | ---: |
| Biology 1 Foundation | 43 | 9 | 2 | 32 |
| Biology 1 Higher | 33 | 9 | 2 | 22 |
| Biology 2 Foundation | 40 | 11 | 1 | 28 |
| Biology 2 Higher | 34 | 12 | 2 | 20 |
| Total | 150 | 41 | 7 | 102 |

The replay checks the exact label, printed tariff, question boundaries, source scheme row and published crop pixels. The 41 eligible sets were individually checked as prompt, necessary context and scheme. Twelve question records received source repairs. They restore the breathing and leaf results, the woodland fieldwork method, the tennis experiment and its results, the DNA stem or the isolated Biology 2 Higher 06.1 prompt. The 11 new assets use new names. Existing images, IDs and tariffs are retained for saved work and cached packs.

One repaired part stays self-marked because the conclusion shares the previous scored prompt's crop boundary. The other inspected holds need earlier villus or snail images, a graph and earlier result, or the earlier learner estimate used by the mark scheme. The remaining 102 have only a recorded screening outcome.

After publication, sitewide eligibility moves from 40,514 to 40,555 of 119,238 scored parts. Trilogy moves from 300 to 341 of 2,901. The existing account entitlements and evidence requirements apply.

## Reproduce

Use the eight pinned first-party PDFs from the ledger, named by canonical paper ID with `-question.pdf` or `-scheme.pdf` suffixes. The checker can also fetch the specified pinned URLs with `--fetch`.

```sh
python tools/ai-marking-review-synergy.py /path/to/official-pdfs \
  --shard trilogy-2020-biology --ledger /tmp/trilogy-2020-dispositions.json > /tmp/trilogy-2020-pins.js
node tools/ai-marking-catalogue.mjs --audit
node --test tests/ai-marking-gcse-science.test.mjs
node --test --test-name-pattern='2020 Trilogy' tests/ai-marking-browser.test.mjs
```

Deploy the frontend first and verify exact packs and evidence bytes before updating the archive review manifest and catalogue in the existing Edge Function. Keep JWT verification on. The preceding Edge package and frontend commit provide rollback. Signed-in live scoring requires an approved disposable account.
