# AQA Trilogy Physics Paper 1 review

This deployment-excluded package contains both complete standard June 2025 forms `8464/P/1F` and `8464/P/1H`. Foundation has 37 parts and Higher has 28. Each has 70 marks and an official 75-minute duration. Each form keeps its own original IDs, prompts, schemes, report and separately catalogued June-only equation sheet. Exact source URLs, SHA-256 hashes and holds are in `june-2025-p1-release-scope.json`. [AQA Trilogy assessment resources](https://www.aqa.org.uk/subjects/science/gcse/science-8464/assessment-resources)

The prompts preserve the graph axes, checkbox and matching scaffolds, Higher nuclear-equation scaffold, and calculation answer fields. Foundation 01.5 uses the initial activity read in 01.4. The source shows both tasks and AQA's error-carried-forward provision in a single ordered practice group with two scored parts. Higher 04.4 uses the restored Figure 4 as context. Its activity comparison is independent of the half-life calculation in 04.3.

The earlier Higher pilot part `AQA_8464_2025_JUNE_P1H_Q01_1` keeps its IDs, mark cap, original question and mark-scheme crop digests, exact insert and official report anchor. The two Chemistry Paper 1 and two Chemistry Paper 2 controls were used only for the paired preview. The official credit register has no entry for either standard Trilogy Physics Paper 1 form. Modified formats and other Trilogy forms sit outside this package.

## Verify and preview

Run from this package directory:

```sh
sha256sum --check data/imports/aqatrilogy/p1-whole-artifact-sha256.txt
```

The ten native JSON documents keep their normal path layout beneath this directory. To preview the Physics pair, run `tools/boards/preview.py` from a runtime checkout with `--fragments /absolute/path/to/package/data/imports/aqatrilogy`. The worker module `tools.aqatrilogy.p1_whole` reproduces the pair from the verified cache and original Trilogy extraction tools. Its `--pilot` option checks the exact earlier Higher overlay, and `--chemistry-controls` takes the previously reviewed C1F, C1H and C2 overlay roots in that order. The paired browser fixture expects that preview on port 5488.

Independent audit #220 reconstructed all 65 prompts, contexts and schemes and decoded 167 crop assets with zero findings. Both paper reports have official page links for every part. Chromium verified both tiers in Individual Questions and Build a Test with saved self-marks, including Foundation's linked activity group. It also opened both timed papers and checked all 37 and 28 answer IDs in printed order. Read-only eligibility checks returned zero marking candidates.

The existing `/data/imports/*` rule in `.assetsignore` excludes the entire package from deployment. The package contains review evidence, scoped native JSON and crop assets.
