#!/usr/bin/env python3
"""Register the built OCR A-level humanities banks: papers, subject records and pack index.

python -m tools.ocrhum.integrate_humanities  (after humanities_config, sources and build_humanities)
"""
import json
import subprocess
import sys

from tools.boards.common.packs import ROOT, write_json
from tools.ocrhum.humanities_config import QUALS
from tools.ocrhum.sources import read_json


def main():
    banks = []
    for code, (_, sid, slug, *_rest) in QUALS.items():
        bank = ROOT / "data/imports" / slug
        archive = read_json(bank / "archive-fragment.json")
        write_json(ROOT / "data/papers" / f"{sid}.json", archive)
        subject = read_json(bank / "subject.json")
        coverage = read_json(bank / "practice-coverage.json")
        subject["catalogue_note"] = (
            f'{coverage["papers_built"]} of {coverage["papers_listed"]} official OCR papers have interactive '
            "questions with their mark schemes; the rest open as official PDFs.")
        write_json(bank / "subject-registry-fragment.json", subject)
        banks.append(str(bank))
    subprocess.run([sys.executable, str(ROOT / "tools/boards/apply_fragments.py"), *banks], check=True)


if __name__ == "__main__":
    main()
