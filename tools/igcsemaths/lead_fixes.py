#!/usr/bin/env python3
"""Lead-check corrections to 4MA1 review sheets (2026-12-08), re-runnable.

The lead's 10% sample of the tagger's units (219 of 2194, 214 correct) found two
systematic errors, checked against the 4MA1 Issue 2 statements:

1. Index laws applied to letters (simplify (3k^2)^4, y^5 x y^9) tagged 1.4 only.
   1.4 Higher C is "index laws to simplify and evaluate numerical expressions";
   algebraic index notation and laws are 2.1 (Foundation C/D, Higher A). Such units
   become "2.1 1.4". Numerical powers (powers of 7, 2^-3 x 2^9) and surds stay 1.4.
2. Pure rounding tagged 1.1; rounding is 1.8 (Foundation A/B).
3. Picking a square or cube number tagged 1.1; that is 1.4 Foundation A (second sample).

A unit is algebraic when its question text, from its own part label to the next,
has a letter raised to a power or a letter with a zero/negative index.

    python3 tools/igcsemaths/lead_fixes.py RESEARCH_DIR [--dry-run]
"""
import argparse
import json
import pathlib
import re

LETTER_POWER = re.compile(r'(?<![A-Za-z])[a-z] ?(?:\^?[-–]?\d|[⁰¹²³⁴⁵⁶⁷⁸⁹])')
SURD_OR_NUMERIC = re.compile(r'surd|rationalis|prime|standard form|powers? of \d+|\d+\^', re.I)
# Lead decisions where garbled extraction hides the base: (paper, question, parts).
# INCLUDE: the base is a letter (h^15 / h^3, k^n x k^4). EXCLUDE: numeric base (2^n, 5^0).
INCLUDE = {('2019_JUNE_1HR', '9', 'c'), ('2020_JANUARY_2FR', '18', 'c'), ('2020_NOVEMBER_2H', '1', 'c'),
           ('2022_JUNE_1H', '9', 'b'), ('2023_JUNE_1FR', '22', 'b'), ('2023_NOVEMBER_2F', '20', 'b'),
           ('2024_JUNE_1H', '10', 'b'), ('2024_JUNE_2FR', '22', 'b'), ('2024_JUNE_2FR', '22', 'c'),
           ('2025_JUNE_1F', '21', 'b')}
EXCLUDE = {('2020_NOVEMBER_2H', '12', '-'), ('2022_JUNE_2HR', '7', '-'), ('2023_JUNE_1H', '15', 'a'),
           ('2024_JUNE_2FR', '23', '-'), ('2025_JUNE_2FR', '22', 'a'), ('2025_JUNE_2HR', '6', 'a')}
ROUNDING = re.compile(r'^(round|write .* correct to|.*to the nearest (ten|hundred|thousand|10|100|1000)\b)', re.I)


def part_text(text, parts):
    first = parts.split('+')[0]
    if first == '-':
        return text
    letter = first[0]
    start = text.find('(' + letter + ')')
    if start < 0:
        return text
    nxt = re.search(r'\((?!' + letter + r'\))[a-h]\)', text[start + 3:])
    return text[start: start + 3 + nxt.start()] if nxt else text[start:]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('research', type=pathlib.Path)
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    changed = 0
    for sheet in sorted((args.research / 'review-src').glob('*.txt')):
        payload = json.loads((args.research / 'payloads' / f'{sheet.stem}.json').read_text()) \
            if (args.research / 'payloads' / f'{sheet.stem}.json').exists() else None
        texts = {q['q']: q['text'] for q in payload['questions']} if payload else {}
        out = []
        for line in sheet.read_text().splitlines():
            fields = [f.strip() for f in line.split('|')] if not line.startswith('#') else None
            if fields and len(fields) >= 6:
                topics = fields[2]
                main_codes = topics.split(';')[0].split()
                summary = fields[4]
                new = None
                if main_codes and main_codes[0] == '1.4' and '2.1' not in main_codes \
                        and not SURD_OR_NUMERIC.search(summary):
                    own = part_text(texts.get(fields[0], ''), fields[1])
                    algebra = re.search(r'simplif|expression|index law|power|divide|zero', summary, re.I) and (
                        LETTER_POWER.search(own) or re.search(r'[a-z]\^|\bof (?!a\b)[a-z]\b|letters|variables|algebraic', summary))
                    key = (sheet.stem.replace('EDX_4MA1_', ''), fields[0], fields[1])
                    algebra = (algebra or key in INCLUDE) and key not in EXCLUDE
                    if algebra:
                        rest = topics.split(';', 1)
                        codes = ['2.1'] + main_codes
                        new = ' '.join(codes[:3]) + (';' + rest[1] if len(rest) > 1 else '')
                elif main_codes and main_codes[0] == '1.1' and ROUNDING.search(summary):
                    new = ' '.join(['1.8'] + main_codes[1:])
                elif main_codes and main_codes[0] == '1.1' and re.search(r'\b(square|cube) numbers?\b', summary, re.I):
                    new = ' '.join(['1.4'] + [c for c in main_codes[1:] if c != '1.4'])
                if new and new != topics:
                    print(f'{sheet.stem} Q{fields[0]} {fields[1]}: {topics} -> {new} | {summary}')
                    fields[2] = new
                    line = ' | '.join(fields)
                    changed += 1
            out.append(line)
        if not args.dry_run:
            sheet.write_text('\n'.join(out) + '\n')
    print(changed, 'units retagged' + (' (dry run)' if args.dry_run else ''))


if __name__ == '__main__':
    main()
