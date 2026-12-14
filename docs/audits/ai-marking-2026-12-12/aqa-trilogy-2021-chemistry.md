# AQA GCSE Trilogy Chemistry, November 2021

All eight official AQA question papers and mark schemes match their catalogue digests. The November URLs and matching June 2021 cover identifiers establish each source pair. The [part ledger](aqa-trilogy-2021-chemistry-ledger.json) records stable IDs, tariffs, dispositions and the original source pages for individually reviewed parts.

| Paper | Indexed scored parts | Verified | Inspected holds | Awaiting individual review |
| --- | ---: | ---: | ---: | ---: |
| Chemistry 1 Foundation | 40 | 5 | 3 | 32 |
| Chemistry 1 Higher | 29 | 7 | 4 | 18 |
| Chemistry 2 Foundation | 37 | 10 | 2 | 25 |
| Chemistry 2 Higher | 29 | 16 | 1 | 12 |
| Total | 135 | 38 | 10 | 87 |

The first source screen shortlisted 25 parts. Source repairs brought 13 more through the exact label, tariff, source region and image checks. Each of the 38 prompt, context and scheme sets was then individually checked, including the full Foundation emissions and Mars tables and the Higher ammonia equation. Eighteen display records received corrected context or narrowly recropped prompts. The ten added asset names preserve every earlier image and saved question reference. The inspected holds involve diagrams, experiments, a graph, a drawn response or a matching response. The 87 other held items have screening diagnostics and still need individual evidence review.

After both the frontend and Edge release, eligibility moves from 40,555 to 40,593 of 119,238 scored parts sitewide and from 341 to 379 of 2,901 in Trilogy.

## Prioritize the next papers

The catalogue can rank complete papers by number of matching source declarations. The result after this release contains 25,049 candidate parts across 1,531 papers, including 2,242 parts across 73 Trilogy papers. That metadata ranks work. Source availability, permission, rubric boundaries and required context still need verification.

```sh
node tools/ai-marking-catalogue.mjs --rank-matched-sources > /tmp/matched-source-review.json
python tools/ai-marking-review-synergy.py /path/to/official-pdfs \
  --shard trilogy-2021-chemistry --screen > /tmp/trilogy-chemistry-priorities.json
python tools/ai-marking-review-synergy.py /path/to/official-pdfs \
  --shard trilogy-2021-chemistry --ledger /tmp/trilogy-chemistry-dispositions.json > /tmp/trilogy-chemistry-pins.js
```

Use the pinned sources from the ledger under the canonical paper IDs with `-question.pdf` and `-scheme.pdf` suffixes. The `--screen` report orders papers by the number of parts that pass automated source, scope, tariff and image checks. It emits JSON for source review. The manifest invocation also requires exact individually reviewed labels. The production resolver checks official bindings and hashes independently.

## Release

Verify the frontend bytes before applying the archive manifest and catalogue to the existing JWT-protected Edge Function. The previous Edge package and a scoped revert provide rollback while preserving unrelated releases. Browser and Edge grading fixtures use synthetic answers with mock model responses.
