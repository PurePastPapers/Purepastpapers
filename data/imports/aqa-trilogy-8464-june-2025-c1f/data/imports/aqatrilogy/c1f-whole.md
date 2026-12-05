# June 2025 Trilogy Chemistry Paper 1 Foundation

This staging overlay contains one standard form, AQA 8464/C/1F, with all 46 printed parts in order and 70 of 70 marks available. The native timed paper offers 75 minutes. The subject retains the existing Combined Science (Double Award) course grouping and identifies the 8464 Trilogy specification in the AQA notes and paper title. The scope list names the official documents, checksums, eligible question IDs and format holds. [AQA Trilogy assessment resources](https://www.aqa.org.uk/subjects/science/gcse/science-8464/assessment-resources)

The point-of-use prompts preserve the original diagrams, matching boxes, choices, tables, graph grid and units. The shared context uses the original apparatus and data. The full-question view retains the printed parent pages. Each part has its own AQA mark-scheme crop and an official report page link. The Chemistry periodic table is the insert for the exact form. The original Q06.3 question names Table 5, while the mark scheme's extra information says Table 1. The learner context supplies the original Table 5 and the scheme crop preserves AQA's wording.

Each specification tag matches a code printed in the official marking row and is explained in the part-review ledger. The 46 parts can be scored independently. Q01.5 contains its own isotope data and rounding instruction. The audit found no third-party credit for this standard form in AQA's June booklet. Its four listed modified format documents await variant comparison. Earlier series and the other June 2025 forms are outside this overlay. [AQA acknowledgements](https://www.aqa.org.uk/filestore/content/copyright/AQA-COPYRIGHT-ACKNOWLEDGEMENTS-JUN-25.PDF)

## Rebuild and check the staging files

Start from this staging branch with the original Trilogy candidate pack and the verified source cache. The broad candidate preparation is documented in [README.md](README.md). The whole-form builder uses the exact question, scheme, report, periodic table and rights-register inventory and places the seven staging JSON files in the cache's `whole-c1f-reviewed` directory, outside the served worktree. It leaves the prior four-part overlay and the shared registries intact.

```sh
python -B -m tools.aqatrilogy.c1f_whole
# Run from the printed whole-c1f-reviewed directory.
sha256sum --check /path/to/worker/data/imports/aqatrilogy/c1f-whole-artifact-sha256.txt
# Run from the worker root.
python -B -m tools.aqatrilogy.preview --fragments /path/to/whole-c1f-reviewed/data/imports/aqatrilogy --port 5485
node tools/aqatrilogy/c1f-browser-qa.cjs
```

The browser fixture uses a disposable, loopback-only demo account. It checks Individual Questions at mobile and desktop widths with the exact question image, expanded context, official periodic table, scheme crop and report page. Build a Test applies the Foundation, Chemistry, exact paper and two specification-point filters, then saves three distinct answers and self-marks for review. The full paper opens from its own native route and supplies every printed answer ID once in order. The client marking gate and the offline server resolver return zero AI candidates.

The independent #220 check reconstructed all 46 prompts, contexts and schemes from the matching official PDFs, decoded the 113 assets, and returned zero findings on the exact seven-file overlay. The `c1f-whole-artifact-sha256.txt` manifest identifies that overlay. Use the manifest and the staged registry fragments for deterministic handoff. Route any merge, deployment or replacement of the partial preview through the integrator.
