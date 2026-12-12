# AQA A-level Further Mathematics core marking evidence

The first 7367 marking cohort covers 218 scored items across seven June core papers. The verifier accepted 56 independent whole questions after matching the source documents and their printed tariffs, re-extracting the official rubric for each question, and checking both published images against the rendered crops. The remaining 162 retain their previous availability.

| Disposition | Items |
| --- | ---: |
| Verified independent prompt and scheme | 56 |
| Multipart context and scheme review pending | 132 |
| Requires a learner’s previous answer | 24 |
| Raster stimulus needs separate verification | 3 |
| Published bitmap exceeds the replay tolerances | 2 |
| Explicit reference to a formula booklet | 1 |

The 2024 Paper 2 question 8 prompt uses the expanded official region that includes all three entries of both vectors. Its crop was refreshed from that exact region. The four-mark scheme, scoring identity, and published region coordinates are preserved. The 2024 Paper 2 question 18 remains held because it explicitly refers to the formula booklet.

Run the replay with the official PDF pairs named `<paper ID>-question.pdf` and `<paper ID>-scheme.pdf`. The verifier checks both document hashes against the published packs, reads the paper and scheme identities, and stores exact part-level outcomes in the ledger.

```sh
python3 tools/ai-marking-review-aqa-further-maths.py /path/to/verified-official-pdfs \
  --paper AQA_7367_2022_JUNE_01 \
  --paper AQA_7367_2023_JUNE_01 --paper AQA_7367_2023_JUNE_02 \
  --paper AQA_7367_2024_JUNE_01 --paper AQA_7367_2024_JUNE_02 \
  --paper AQA_7367_2025_JUNE_01 --paper AQA_7367_2025_JUNE_02 \
  --ledger /tmp/aqa-7367-core-dispositions.json
node tools/ai-marking-catalogue.mjs --audit
```
