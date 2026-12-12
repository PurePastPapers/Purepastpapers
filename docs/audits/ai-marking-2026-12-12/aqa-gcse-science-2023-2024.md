# AQA GCSE Chemistry and Trilogy source review

This audit admits independently scoreable written parts worth one to three marks. It covers the June 2023 and 2024 Foundation and Higher Chemistry papers, and the Trilogy biology and selected chemistry papers from those sessions. The scoring unit is a canonical indexed part with its own printed tariff.

| Shard | Indexed parts checked | Newly eligible | Held |
| --- | ---: | ---: | ---: |
| 8462 Chemistry 2023 | 214 | 44 | 170 |
| 8462 Chemistry 2024 | 212 | 28 | 184 |
| 8464 Trilogy 2023 | 268 | 54 | 214 |
| 8464 Trilogy 2024 | 243 | 35 | 208 |
| Total | 937 | 161 | 776 |

Each admitted part must match the official AQA question and scheme cover, pinned source digests, extracted part label, printed tariff and scheme row. The verifier re-renders the regions from the official documents and compares them with the published prompt, stem and scheme images. The runtime checks the exact approved IDs and crop digests, in addition to its normal evidence and authorization checks. No question or scheme media is added by this change.

Representative visual checks covered all eight Chemistry papers and Trilogy biology, chemistry and physics papers across both tiers and years. The samples included multi-step calculations, experimental context, scheme alternatives and prior-part references. Trilogy Physics remains outside this release. A 2023 calculation explicitly requires a separately issued equations sheet. The two Trilogy C2H papers remain held because their repeat source checks did not finish. Parts with linked evidence, graphical responses and option-based crops remain outside this release pending the relevant checks.

### Reproduce

Use the repository's GCSE science extraction dependencies (PyMuPDF and Pillow). The verifier accepts an offline directory of official PDF copies named by paper ID and checks their SHA-256 values. With a full checkout, it uses local published bundles. Use `--fetch --published-bundles` for a verifier run that uses the pinned public source URLs and published site bundles, discarding PDFs after each paper.

```sh
python3 tools/ai-marking-review-synergy.py /path/to/official-pdfs \
  --shard chemistry-2023 --shard chemistry-2024 \
  --shard trilogy-2023 --shard trilogy-2024 \
  > /tmp/ai-marking-gcse-science-review.js
cmp /tmp/ai-marking-gcse-science-review.js js/data/ai-marking-gcse-science-review.js
node tools/ai-marking-catalogue.mjs --audit
node --test tests/ai-marking-gcse-science.test.mjs tests/ai-marking-synergy.test.mjs
```

A failed source check leaves the affected paper held. Check the verifier's per-paper stderr counts before updating the manifest. The browser regression checks Individual Questions and Build a Test with a synthetic account and mocked model responses. Production grading still requires an authorized account.

### Rollout

Verify the commit and the Cloudflare build. Deploy the existing Edge Function with the matching catalogue and both science review modules alongside its shared evidence resolver. Retain the handler, model settings and JWT configuration. Verify the served files and guest response. If a release must be reverted, restore the preceding Edge bundle and revert this commit in the normal frontend workflow.
