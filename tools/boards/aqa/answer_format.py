"""Separate a format instruction from an instruction to use an earlier answer.

The AQA parser normally falls back to the previous part when it sees
"your answer to" or "your answer in" without a named reference. This is
sometimes the right link, e.g. a calculation using a graph just drawn.
Release only pairs checked against the matching prompt and marking row.
Each entry records the previous label, target marks, page and reason.
"""
import json
from pathlib import Path
import re

REVIEW = json.loads(Path(__file__).with_name('answer-format.json').read_text())
FORMAT = re.compile(r'\b(?:give|express|write) your answer (?:in|to)\b', re.I)


def apply(pid, question_sha, scheme_sha, units):
    review = REVIEW.get(pid)
    if not review or (question_sha, scheme_sha) != (review['qp'], review['ms']):
        return
    for unit in units:
        entry = review['units'].get(unit['label'])
        if not entry:
            continue
        previous, marks, page, _ = entry
        if unit['marks'] != marks or unit['page'] != page or not FORMAT.search(unit['text']):
            raise ValueError(f"{pid} {unit['label']}: changed formatting instruction")
        if unit['dependencies'] == [previous]:
            unit['dependencies'] = []
        elif unit['dependencies']:
            raise ValueError(f"{pid} {unit['label']}: earlier work changed")
