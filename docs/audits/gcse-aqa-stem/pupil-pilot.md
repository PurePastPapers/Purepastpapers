# GCSE AQA pupil replay and release inputs

The browser replay complements the independent [GCSE QA draft #220](https://github.com/PurePastPapers/Purepastpapers/pull/220). It tests a tiered multipart interaction using authored prompts, schemes, context and answer text. Its isolated tab intercepts the existing GCSE Physics control's pack and blocks all external requests. It uses the exact June 2025 8463/1F and 8463/1H standard source references in the [public inventory](official-resources.json). The fixture identifiers, prompts, marking text and scores are synthetic. Both tier replays passed on main `891daba`, including reopening the saved test review after a reload. The replay rejected a temporary wrong-scheme mutation and a removed-prerequisite mutation.

```sh
npm start
# In a second terminal with Playwright and Chromium installed:
node tools/browser-aqa-gcse-pupil-replay.cjs
```

## First real-pupil dry run

Start with AQA 8463/1H June 2025 standard edition. Pin the following independently in the reviewer intake. The page numbers are PDF positions.

| Role | Exact pilot input |
| --- | --- |
| Question and preceding context | [1H paper](https://www.aqa.org.uk/files/fHDU1dLPgDwvQhfFoL5UjX/c08bff2dd77ec7384f09d3a6db77a4bde9435176.pdf#page=8), 03.3 on PDF p.9, preceding stem and Figure 6 on p.8. Review 03.2 separately. |
| Scheme and tariff | [1H scheme](https://www.aqa.org.uk/files/2vT3LmcUzNO62qpl9ItP1z/964eb4c945ed6fdd78535806be65d1963b6396cf.pdf#page=12), 03.3 is four marks. Verify 03.2's separate printed cap and regions before grouping. |
| Equation insert | [June 2025 1H insert](https://www.aqa.org.uk/files/fHDU1dLPgDwvQhfFoL5D2R/1c3e60b181036bcbc2e37485aaaf446ba5f34d9f.pdf). |
| Examiner report | [1H report part anchor](https://www.aqa.org.uk/files/2vT3LmcUzNO62qpl9IttbD/cd42c0df21fbd75ace17ba1882e968a91582e4a5.pdf#page=5). |
| Foundation control | [1F paper](https://www.aqa.org.uk/files/cRIpdimsSKiybuSFvPsLlY/b71e7d990f82c61022434f38b0a663ba4d651af7.pdf), [1F scheme](https://www.aqa.org.uk/files/fHDU1dLPgDwvQhfFoL52R6/bcbcf930aed8d994ab5331c2819c84c4a9a224de.pdf), [1F insert](https://www.aqa.org.uk/files/fHDU1dLPgDwvQhfFoL527B/c7e8d591a3f590b70503a0d8fa65ace81c4d6b09.pdf), [1F report](https://www.aqa.org.uk/files/2vT3LmcUzNO62qpl9Isi2p/d660f7e86214d8ad429fe5b665547b17c63df9e0.pdf). Choose the control part after checking its own printed label, cap and source. |

Record the actual source-region and marking-region pages, publisher and local file digests, and any third-party hold before a learner build. The initial source review found that 03.2 and 03.3 share the sheet instruction and that 03.3 can be answered independently. Preserve that context without adding an answer dependency. Check the same distinction for 1F 02.4 and 02.5. The synthetic fixture tests a genuine dependency separately. In both Practice modes, independently inspect the prompt, graph, sheet and each scheme. Switch tiers and verify their exact IDs. Mark distinct responses, reopen saved review and reconcile the mark count once per scored part. Keep incomplete or uncleared papers explicitly held or partial with a reconciled available tariff. Use official report links with their verified scope.

AI marking has its own gate. Resolve the exact unit, cap, source and scheme digests, context and scoring evidence using the established narrow availability path. Baseline-test with synthetic answers before any enablement. Keep uncertain mark evidence in ordinary self-marking. Public-link availability and a passing synthetic replay cannot validate a real scoring release.

## Proposed additive course rows

The existing display labels and course keys below were calculated with `courseKey` against main `891daba`. The integrator owns the additive mapping and release order. These are candidate rows for review. Individual board choices stay with the school.

| Existing control | Existing course key | Proposed AQA subject ID |
| --- | --- | --- |
| EDX_GCSE_MATH_1MA1 | gcse-mathematics | AQA_GCSE_MATH_8300 |
| EDX_GCSE_COMBSCI_1SC0 | gcse-combined-science-double-award | AQA_GCSE_COMBSCI_8464 |
| EDX_GCSE_BIOL_1BI0 | gcse-biology-triple-separate-science | AQA_GCSE_BIOL_8461 |
| EDX_GCSE_CHEM_1CH0 | gcse-chemistry-triple-separate-science | AQA_GCSE_CHEM_8462 |
| EDX_GCSE_PHYS_1PH0 | gcse-physics-triple-separate-science | AQA_GCSE_PHYS_8463 |
| OCR_GCSE_CS_J277 | gcse-computer-science | AQA_GCSE_CS_8525 |

The [machine-readable candidate rows](proposed-course-map.json) use the same keys. Generate only the new rows after the final subject IDs and labels are confirmed. Verify the existing rows against main and leave the generated fragment for integration review.
