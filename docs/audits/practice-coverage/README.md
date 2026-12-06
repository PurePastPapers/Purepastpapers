# Practice coverage

Every paper a student can see on the site should also be answerable in Practice.

    python3 tools/reports/practice_coverage.py            # table, written to coverage.md here
    python3 tools/reports/practice_coverage.py --papers   # plus the uncovered paper ids

The script mirrors `loadBundle` in `js/data/content-repository.js`: it merges each subject's catalogue
papers with its packs, hides the placeholders the site hides, and counts a paper as covered when at least
one practice question carries its `paper_id`. Speaking and NEA components are not counted.
`owners.json` records which piece of work is building each uncovered spec, so nothing is built twice.

OCR written papers are chopped with `python3 -m tools.boards.ocr.written_bank CODE --sources DIR --fetch --write`
(configs in `tools/boards/ocr/written_quals.json`); `ocr-written-report.json` lists each paper's result.
