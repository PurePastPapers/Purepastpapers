#!/usr/bin/env python3
"""Lead-check rules for 4BS1 review sheets (applied after tagging, idempotent).

Calculation units (the part's printed wording says "Calculate", or a multiple-choice item whose
four options are all numbers) are tagged with Appendix 3 quantitative skill Q.1. Q.1 is the main
tag unless the tagger's first point itself names the calculation (ratios and margins 3.5.1,
revenue/costs/profit 3.3.1, break-even 3.3.2, cash flow 3.2.2, exchange rates 1.5.3,
productivity 5.2.1) and the wording is not a percentage change, discount or growth projection:
the taggers had to force those onto points such as 2.5.3 or 1.1.1 (lead check, December 2026).

    python3 tools/igcsebus/lead_fixes.py RESEARCH_DIR [--dry]

Rewrites RESEARCH_DIR/review-src/<PAPER>.txt in place; prints every change.
"""
import argparse, json, re
from pathlib import Path

DEDICATED = {'3.5.1', '3.3.1', '3.3.2', '3.2.2', '1.5.3', '5.2.1'}
QUANTITY = re.compile(r'total|percentage|how much|value|price|cost|revenue|profit|ratio|margin|cash|balance|'
                      r'break-even|exchange|average|productivity|wage|pay|number of .* sold|would be the', re.I)
# Tagger fixes from the lead check (paper, question, parts) -> tags.
RETAGS = {
    ('EDX_4BS1_2021_NOVEMBER_01', '3', 'e'): '3.1.3 3.1.2',  # crowdfunding vs retained profit: both assessed
}
PERCENT = re.compile(r'percentage (increase|decrease|change|fall|rise|reduction)|discount|predicted|'
                     r'(increase|rise|fall|decrease|grow)s? (by|of) [\d.]+ ?%', re.I)


def segments(question):
    """Each printed part's wording: from its label to the next part's label."""
    text, pos, starts = question['text'], 0, []
    for part in question['parts']:
        i = pos
        for token in re.findall(r'\([a-z]+\)', part['part_label']):
            j = text.find(token, i)
            if j >= 0:
                i = j + len(token)
        starts.append((part['part_label'], i))
        pos = i
    return {label: text[s:(starts[k + 1][1] if k + 1 < len(starts) else len(text))]
            for k, (label, s) in enumerate(starts)}


def is_calculation(segment):
    if re.search(r'\bCalculate\b', segment):
        return True
    segment = ' '.join(segment.split())
    if 'Select one answer' in segment:
        # Options "A €15 000 B €16 800 C €25 200 D €57 000"; the last runs into the next label.
        options = re.findall(r'(?:^| )([A-D]) (.{1,30}?)(?= [A-D] | \(| [A-Z][a-z]|$)', segment.split('Select one answer', 1)[1])
        options = {letter: text for letter, text in options}
        stem = segment.split('Select one answer', 1)[0]
        # The last option can run into the next part's lead-in ("D €2312.50 Many manufacturers"),
        # so options need only start with a number; the stem must ask for a quantity, which
        # keeps "the minimum number of owners in a partnership? A 1 B 2 C 20 D 50" out.
        return len(options) == 4 and all(re.match(r'[^\w]*\d', t.strip()) for t in options.values()) \
            and bool(QUANTITY.search(stem))
    return False


def label_of(cell):
    return ''.join(f'({x})' for x in re.findall(r'[a-h]|[ivx]+', cell.replace('(', ' ').replace(')', ' ')))


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('research', type=Path)
    cli.add_argument('--dry', action='store_true')
    args = cli.parse_args()
    changed = 0
    for sheet in sorted((args.research / 'review-src').glob('*.txt')):
        candidate = json.loads((args.research / 'candidates' / f'{sheet.stem}.json').read_text())
        words = {q['number']: segments(q) for q in candidate['questions']}
        out = []
        for line in sheet.read_text().splitlines():
            cells = [c.strip() for c in line.split('|')]
            if line.startswith('#') or len(cells) < 6:
                out.append(line)
                continue
            q, parts, tags = cells[0], cells[1].split('@')[0], cells[2]
            fixed = RETAGS.get((sheet.stem, q, parts))
            if fixed and tags != fixed:
                print(f'{sheet.stem} Q{q} {parts}: {tags} -> {fixed}')
                tags = cells[2] = fixed
                line = ' | '.join(cells)
                changed += 1
            segment = ' '.join(words[q].get(label_of(p), '') for p in parts.split('+'))
            main_tags, _, pre = tags.partition(';')
            codes = main_tags.split()
            if is_calculation(segment) and 'Q.1' not in codes:
                if codes[0] in DEDICATED and not PERCENT.search(segment):
                    codes = codes[:1] + ['Q.1'] + codes[1:]
                else:
                    codes = ['Q.1'] + codes
                new = ' '.join(codes[:3]) + (f' ; {pre.strip()}' if pre.strip() else '')
                print(f'{sheet.stem} Q{q} {parts}: {tags} -> {new}')
                cells[2] = new
                line = ' | '.join(cells)
                changed += 1
            out.append(line)
        if not args.dry:
            sheet.write_text('\n'.join(out) + '\n')
    print(changed, 'units changed')


if __name__ == '__main__':
    main()
