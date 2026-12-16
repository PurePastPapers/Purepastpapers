"""Check the integrity and internal consistency of this separate benchmark.

No structural check can establish whether a reviewer really inspected a page.
The original 11,400 IDs must have a separate ledger when recovered.
"""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


BASE = Path(__file__).resolve().parent
DIMENSIONS = {'visuals', 'structure', 'scheme', 'report', 'metadata', 'delivery'}
STAGES = {'individual', 'scheme', 'report', 'builder', 'test', 'marking', 'review'}


def read(filename):
    return json.loads((BASE / filename).read_bytes())


def rows(filename):
    return [json.loads(line) for line in (BASE / filename).read_bytes().splitlines()]


def unique(items, key):
    result = {}
    for item in items:
        name = key(item)
        if name in result:
            raise ValueError(f'Duplicate entry {name}')
        result[name] = item
    return result


def verify():
    state = read('checkpoint.json')
    for filename, digest in state['files'].items():
        if hashlib.sha256((BASE / filename).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Unexpected file contents in {filename}')
    sample = state['original']
    assert sample['complete'] == sample['partial'] == sample['acceptedReviews'] == 0
    assert sample['untouched'] == sample['size'] == 11400 and sample['manifestSha256'] is None
    assigned = unique(rows('benchmark-assignments.jsonl'), lambda r: r['question_id'])
    pairs = unique(rows('benchmark-reviews.jsonl'), lambda r: (r['question_id'], r['reviewer']))
    decisions = read('adjudications.json')
    findings = unique(rows('findings.jsonl'), lambda r: r['question_id'])
    sources = read('sources.json')
    assert len(assigned) == state['benchmark']['ids']
    assert len(pairs) == 2 * len(assigned) == state['benchmark']['reviews']
    assert set(assigned) == {k for k, item in findings.items() if item['scope'] == 'targeted benchmark'}
    evidence = set()
    for key, assignment in assigned.items():
        a, b = assignment['A'], assignment['B']
        assert a != b, key
        assert set(sources['baselineScreenshotSHA256'][key]) == STAGES, key
        assert set(sources['pdf'][assignment['paper_id']]) >= {'question_paper', 'mark_scheme', 'examiner_report'}
        records = [pairs[key, name] for name in (a, b)]
        for record in records:
            assert record['baseline'] == sources['baseline'] == state['baseline']
            assert set(record['dimensions']) == DIMENSIONS
            for result in record['dimensions'].values():
                assert result['status'] in {'pass', 'defect', 'unverified'}
                assert result['evidence'].strip() and result['evidence'] not in evidence, key
                evidence.add(result['evidence'])
                assert result['severity']
                if result['status'] == 'defect':
                    assert result['fix'].strip() and result['severity'] != 'none'
        for dimension in DIMENSIONS:
            if len({r['dimensions'][dimension]['status'] for r in records}) > 1:
                referee = findings[key]['adjudicator']
                assert referee in decisions and referee not in (a, b), (key, dimension)
        if not findings[key]['issues']:
            assert all(v['status'] == 'pass' for r in records for v in r['dimensions'].values()), key
    for field, totals in read('benchmark-counts.json').items():
        assert Counter(str(row[field]) for row in assigned.values()) == totals, field
    retests = unique(rows('retests.jsonl'), lambda r: (r['question_id'], r['reviewer']))
    passed = defaultdict(set)
    for (key, reviewer), record in retests.items():
        assert record['evidence'] and key in findings
        if record['verdict'] == 'pass':
            passed[key].add(reviewer)
        else:
            assert record['verdict'] == 'pass_with_alt_text_caveat' and 'report_alt_text' in findings[key]['issues']
    impacted = {key for key, item in findings.items() if item['issues']}
    assert set(passed) == impacted
    for group, values in [('combined', list(findings.values())),
                          ('benchmark', [r for k, r in findings.items() if k in assigned]),
                          ('additional', [r for k, r in findings.items() if k not in assigned])]:
        changed = [r for r in values if r['issues']]
        counts = state[group]
        assert len(values) == counts['ids'] and len(changed) == counts['affected']
        assert len({r['parent_id'] for r in changed}) == counts['affectedPrintedQuestions']
        assert sum(len(r['issues']) for r in changed) == counts['instances']
        assert Counter(s for r in changed for s in r['severity'].values()) == counts['severity']
    for key in impacted:
        item = findings[key]
        assert set(item['issues']) == set(item['severity'])
        if 'report_alt_text' in item['issues']:
            assert 'altretest' in passed[key]
        if item['scope'] == 'targeted benchmark':
            assert passed[key] - {'reportmapping', 'a2retest', 'altretest'}, key
    captures = unique(rows('browser-checks.jsonl'), lambda r: (r['id'], r['width']))
    for (key, width), screen in captures.items():
        assert key in findings and width in (820, 1366)
        assert (key, 820 if width == 1366 else 1366) in captures
        assert STAGES - {'report'} <= set(screen['stages'])
        assert set(screen['stages']) == set(screen['captureSha256'])
        assert all(len(digest) == 64 for digest in screen['captureSha256'].values())
        assert not (screen['errors'] or screen['documentOverflow'] or screen['missingImageDimensions'])
    assert set(assigned) <= {key for key, width in captures}
    with (BASE / 'bank-coverage.csv').open(encoding='utf-8') as table:
        banks = unique(csv.DictReader(table), lambda r: r['subject_id'])
    assert sum(int(r['benchmark_ids']) for r in banks.values()) == len(assigned)
    assert sum(int(r['benchmark_independently_retested_repairs']) + int(r['additional_retested'])
               for r in banks.values()) == len(impacted)
    assert all(r['original_sample_ids'] == 'unknown' and r['original_dual_reviewed'] == '0' for r in banks.values())
    print(f'Verified {len(pairs)} benchmark verdicts on {len(assigned)} IDs and retest records for {len(impacted)} IDs.')
    print('Original sample still unrecovered. No sample reviews credited.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with Python assertions enabled.')
    verify()
