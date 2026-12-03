# OCR H567 official specimen Practice

Apply `data/imports/ocrpsychology/reviewed-practice-specimen-fragment.json` after the live-paper fragments from PRs #204 and #207. The three papers retain the H567 qualification and the application’s official sample assessment label. The publisher’s combined specimen PDFs provide direct paper and scheme links. The specimen inventory supplies no examiner-report entries.

| Official H567 specimen | Scored parts offered | Marks per sitting |
| --- | ---: | ---: |
| 01 Research methods | 40 | 90 |
| 02 Core studies | 21 | 105 |
| 03 Applied psychology | 18 | 105 |
| Total | 79 | |

- Research methods Q25 shows all four required design features and the practical-work instruction. Q32(a) and Q32(b) show the original experiment context with their own tariffs and marking guidance. The Q28(b) scheme remains faithful to OCR’s original and displays a separate note about the two teapot conditions and the published 5:6 answer.
- Core studies retains the officially published scenario and its attribution. The Q13 answers link to the candidate’s earlier choices where the paper requires them. Q12(d) and Q13(b)–(d) include their actual scheme continuation pages and zero-mark rows. The longer answer spaces are shortened where they reduced the on-screen prompt size, with printed tariffs still visible.
- Applied psychology has all four optional modules and complete question-specific rows and appendices. Its interactive sitting requires two options. The validator checks each of the six possible pairs.

The source audit compared all 79 question and scheme images with the publisher PDF and rechecked each repaired crop. Local Chromium exercised Individual Questions, the shared Q32 experiment context, the Q28(b) note, linked answers, Build a Test self-marking and review, and the three full timed specimen sittings. The H567 validator verifies assets, marks, identity and all option combinations. The 12 live parts with publisher-redacted articles remain outside scored Practice.

Rebuild using `python -m tools.ocrhum.inspect_h567 CACHE/sources --output AUDIT.json --private-review-packets PACKETS` and `python -m tools.ocrhum.build_h567 CACHE/sources PACKETS --specimens --output STAGE`. Rerun Chromium with `OCR_SPECIMENS=1 AUDIT_URL=http://localhost:5173 node tools/ocrhum/browser.cjs H567` against the local server.
